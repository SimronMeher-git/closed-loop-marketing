import {seed, scenarios} from './upstream/src/seed.js';
import {apply, rows, kpis, budget, margin, sum} from './upstream/src/model.js';
import {readFileSync, appendFileSync, mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const dir = path.dirname(fileURLToPath(import.meta.url));
export const cases = JSON.parse(readFileSync(path.join(dir,'cases.json'),'utf8'));
const actualFields=['spend','impressions','clicks','conversions','revenue'];
export function fixture(id) {
  const c=cases[id]; if(!c) throw Error('Unknown case');
  const s=seed();
  if(c.missing) delete s.actuals[c.missing.line][c.missing.field];
  return s;
}
const round=n=>n===null?null:Math.round(n*100)/100;
export function audit(s) {
  const missing=[];
  for(const l of s.lines.filter(l=>l.status==='Approved')) {
    const a=s.actuals[l.id];
    // This synthetic snapshot expects January actuals; February/March are future plans.
    if(l.month==='2027-01'||a) for(const f of actualFields)
      if(!Number.isFinite(a?.[f]) || a[f]<0) missing.push(l.id+'.'+f);
  }
  return {complete:missing.length===0,missing,actualPeriod:'2027-01',futurePeriods:['2027-02','2027-03'],margin,assumptions:scenarios};
}
export function limits(s,c) {
  return {ceiling:s.ceiling,allocated:budget(s),unallocated:s.ceiling-budget(s),caseConstraints:Object.fromEntries(Object.entries(c).filter(([k])=>!['objective','missing'].includes(k))),lines:s.lines.filter(l=>l.status==='Approved').map(l=>{
    const campaign=s.campaigns.find(x=>x.id===l.campaign);
    const spend=s.actuals[l.id]?.spend??0;
    const hasTasks=s.tasks.some(t=>t.campaign===l.campaign&&t.due.startsWith(l.month));
    const minimum=Math.max(spend,hasTasks?1:0,c.minRemaining?.[l.id]??0);
    return {id:l.id,campaign:campaign.name,month:l.month,allocation:l.amount,spend,taskFundingRequired:hasTasks,minRemaining:minimum,maxAvailable:l.amount-minimum};
  })};
}
export function performance(s) {
  const check=audit(s);
  if(!check.complete) return {status:'blocked',missing:check.missing};
  return {status:'ok',portfolio:kpis(rows(s)),campaigns:s.campaigns.map(c=>{
    const r=rows(s).filter(x=>x.campaign===c.id && x.month==='2027-01');
    const m=kpis(r);
    return {campaign:c.name,id:c.id,month:'2027-01',targetCPA:c.cpa,...m,cpa:round(m.cpa),roas:round(m.roas),cpaGapPct:m.cpa===null?null:round((m.cpa/c.cpa-1)*100),contribution:round(m.revenue*margin-m.spend)};
  })};
}
const forecast=(s,scenario)=>{
  const r=rows(s,scenario); const revenue=sum(r,'forecastRevenue'); const spend=budget(s);
  return {revenue,orders:sum(r,'forecastConversions'),contribution:round(revenue*margin-spend),allocated:spend,actualSpend:kpis(r).spend};
};
export function evaluate(s,c,a) {
  // Reject missing evidence before upstream rows() could default a missing record to zero.
  const q=audit(s); if(!q.complete) return {status:'blocked',missing:q.missing};
  let revised;
  try {
    if(!Number.isSafeInteger(a.amount)||a.amount<=0) throw Error('Amount must be a positive whole INR integer');
    const pending=apply(s,{type:'proposeTransfer',from:a.from,to:a.to,amount:a.amount,reason:'Read-only advisor simulation'});
    revised=apply(pending,{type:'decideTransfer',id:pending.transfers.at(-1).id,decision:'Approved'});
  } catch(e){return {status:'invalid',proposal:a,reason:e.message};}
  const from=s.lines.find(l=>l.id===a.from), to=s.lines.find(l=>l.id===a.to);
  const revisedFrom=revised.lines.find(l=>l.id===a.from);
  const checks={
    totalUnchanged:budget(revised)===budget(s),
    withinCeiling:budget(revised)<=s.ceiling,
    actualsUnchanged:JSON.stringify(s.actuals)===JSON.stringify(revised.actuals),
    baselineUnchanged:s.lines.every((l,i)=>l.baseline===revised.lines[i].baseline),
    requestedMonth:from.month===c.month,
    requiredRoute:(!c.requiredFrom||a.from===c.requiredFrom)&&(!c.requiredTo||a.to===c.requiredTo),
    amountCap:!c.maxTransfer||a.amount<=c.maxTransfer,
    exactAmount:!c.exactTransfer||a.amount===c.exactTransfer,
    minimumFunding:revisedFrom.amount>=(c.minRemaining?.[a.from]??0)
  };
  const outcomes=Object.keys(scenarios).map(scenario=>{
    const before=forecast(s,scenario),after=forecast(revised,scenario);
    return {scenario,before,after,deltaRevenue:after.revenue-before.revenue,deltaOrders:after.orders-before.orders,deltaContribution:round(after.contribution-before.contribution)};
  });
  checks.revenueTarget=!c.minRevenueUplift||outcomes[0].deltaRevenue>=c.minRevenueUplift;
  return {status:Object.values(checks).every(Boolean)?'feasible':'constraint_failed',proposal:a,checks,from:{id:from.id,before:from.amount,after:revisedFrom.amount},to:{id:to.id,before:to.amount,after:revised.lines.find(l=>l.id===a.to).amount},outcomes};
}
// Conservative mathematical bound for a single fixed-route Base transfer.
export function upperBound(s,c,a) {
  if(!audit(s).complete) return {status:'blocked',missing:audit(s).missing};
  const l=limits(s,c).lines.find(x=>x.id===a.from);
  const from=s.lines.find(x=>x.id===a.from),to=s.lines.find(x=>x.id===a.to);
  if(!from||!to||from.month!==to.month||from.id===to.id) throw Error('Invalid route');
  const f=s.campaigns.find(x=>x.id===from.campaign),t=s.campaigns.find(x=>x.id===to.campaign);
  const maximum=Math.max(0,Math.min(l.maxAvailable,c.maxTransfer??Infinity));
  // floor(x+delta)-floor(x) differs from delta by <1 order per line.
  const deltaPerRupee=t.aov/t.cpa-f.aov/f.cpa;
  const maximumRevenueUpperBound=Math.ceil(maximum*Math.max(0,deltaPerRupee)+f.aov+t.aov);
  return {maximumTransfer:maximum,maximumRevenueUpperBound,target:c.minRevenueUplift??null,targetImpossible:c.minRevenueUplift!==undefined&&maximumRevenueUpperBound<c.minRevenueUplift,scope:'Single Base scenario transfer for specified route; conservative floor-rounding allowance'};
}
function main(){
  const [id,tool,payload='{}',why='']=process.argv.slice(2);
  const c=cases[id];const s=fixture(id);const a=JSON.parse(payload);
  const tracePath=path.join(dir,'evidence',id+'.jsonl');mkdirSync(path.dirname(tracePath),{recursive:true});
  let previous=[];try{previous=readFileSync(tracePath,'utf8').trim().split('\n').filter(Boolean).map(JSON.parse)}catch(e){if(e.code!=='ENOENT')throw e;}
  let result;
  switch(tool){
    case 'objective':result={objective:c.objective,interpretation:a};break;
    case 'audit':result=audit(s);break;
    case 'performance':result=performance(s);break;
    case 'limits':result=limits(s,c);break;
    case 'evaluate':result=evaluate(s,c,a);break;
    case 'bound':result=upperBound(s,c,a);break;
    case 'escalate': {
      if(!['recommend','hold'].includes(a.decision))throw Error('Invalid decision');
      const referenced=previous.find(x=>x.step===a.evidenceStep && x.tool==='evaluate');
      if(a.decision==='recommend' && (!referenced||referenced.result.status!=='feasible'||!audit(s).complete))throw Error('No feasible verified candidate');
      result={status:a.decision==='recommend'?'PENDING_HUMAN_APPROVAL':'HOLD_FOR_HUMAN_REVIEW',recommendation:a.recommendation,requestedApprover:'Finance + Brand/Growth',evidenceStep:a.evidenceStep??null,proposal:a.decision==='recommend'?referenced.result.proposal:null,approvalGranted:false,liveWrite:false};break;
    }
    default:throw Error('Unknown tool');
  }
  const entry={step:previous.length+1,case:id,tool,selectionReason:why,args:a,result};
  appendFileSync(tracePath,JSON.stringify(entry)+'\n');console.log(JSON.stringify(entry,null,2));
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main();
