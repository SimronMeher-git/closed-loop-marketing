export const fmt=(x,d=0)=>x==null||!Number.isFinite(Number(x))?'—':Number(x).toLocaleString('en-IN',{maximumFractionDigits:d,minimumFractionDigits:d});
export const money=x=>x==null||!Number.isFinite(Number(x))?'—':(x<0?'−':'')+'₹'+(Math.abs(x)>=1e7?fmt(Math.abs(x)/1e7,2)+' Cr':Math.abs(x)>=1e5?fmt(Math.abs(x)/1e5,2)+' L':fmt(Math.abs(x)));
export const ru=x=>x==null||!Number.isFinite(Number(x))?'—':'₹'+fmt(x);
export const pct=x=>x==null||!Number.isFinite(Number(x))?'—':fmt(x*100,1)+'%';
export const ratio=x=>x==null||!Number.isFinite(Number(x))?'—':fmt(x,2)+'x';
export const short=x=>String(x).replace(/ \(fictional\)$/,'');
export const esc=x=>String(x??'—').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const labels={ads_spend_inr:'Media spend',total_business_net_revenue_inr:'Business net revenue',new_customers:'New customers'};
export const formatGoal=(k,x)=>k==='new_customers'?fmt(x):money(x);
export const getAccount=(d,id)=>d.qbr.accounts.find(a=>a.account_id===id);
export const getGrowth=(d,id)=>d.account_growth.accounts.find(a=>a.account_id===id);
export const getMetric=(d,id)=>d.metrics.find(m=>m.entity===id);
export const getMeasurement=(d,id)=>d.measurement.accounts.find(m=>m.account_id===id);
export const getOptimizer=(d,id,cap,gate)=>d.optimizer_presets[cap]?.find(o=>o.account_id===id&&o.mode===gate);
export function checkSnapshot(d){
 if(d.schema_version!==1||!d.simulation||d.qbr.accounts.length!==4||d.qbr.proposed_spend_authorized||d.experiments.actual_experiments_executed!==0)throw Error('Invalid snapshot provenance');
 for(const c of ['0.8','0.9','1.0']) {
   const rows=d.optimizer_presets[c];if(rows.length!==12)throw Error('Incomplete optimiser presets');
   for(const r of rows)if(r.spend_authorized||r.gates.some(g=>g.actual_status!=='UNVERIFIED'||g.spend_authorized))throw Error('Unauthorized state');
 }
 return d;
}
export function selectPlan(r,kind){
 if(kind==='strict')return r.strict;
 if(kind==='alternative')return r.alternative??{status:'NOT_REQUIRED',budget:r.strict.budget,solver_message:'Strict target already feasible; alternative not required.'};
 if(kind==='sensitivity')return r.attributed_only_sensitivity.strict.status==='OPTIMAL_GRID'?r.attributed_only_sensitivity.strict:(r.attributed_only_sensitivity.alternative??r.attributed_only_sensitivity.strict);
 throw Error('Invalid plan type');
}
export const formatPerformance=(k,x)=>['ctr','cvr','impression_share','lost_budget_share','lost_rank_share','tracking_gap','new_share'].includes(k)?pct(x):['net_roas','gross_roas'].includes(k)?ratio(x):['spend','net_revenue','contribution_after_ads','reported_value','gross_value'].includes(k)?money(x):['cpc','cpm','cpa','cac'].includes(k)?ru(x):fmt(x);
export function filterFindings(d,id,rule,campaign,period='recent'){
 return d.row_findings.filter(f=>f.account_id===id&&(rule==='all'||f.rule===rule)&&(campaign==='all'||f.campaign_id===campaign)&&(period==='all'||f.week>=10)).sort((a,b)=>b.week-a.week||a.campaign_id.localeCompare(b.campaign_id));
}
export function qbrMarkdown(a){
 const sections=['# '+a.name+' — Quarterly business review','Independent synthetic advertiser case; no live ads, client outcomes or approved spend.','Historical: '+a.historical_period.start+' to '+a.historical_period.end+' | '+a.forecast_period,'## Executive summary',a.objective,'Decision: '+a.decision+'; health '+a.health.score+'/100; retention risk '+a.health.retention_risk+'.','## Performance and outlook','| KPI | Historical | Target | Base forecast | Gap |','|---|---:|---:|---:|---:|'];
 for(const [k,v] of Object.entries(a.objective_scorecard))sections.push('| '+[v.label,...['historical','target','forecast','gap'].map(x=>formatGoal(k,v[x]))].join(' | ')+' |');
 sections.push('## Historical campaign efficiency','Net ROAS '+ratio(a.historical_metrics.net_roas)+'; CPA '+ru(a.historical_metrics.cpa)+'; CAC '+ru(a.historical_metrics.cac)+'; CTR '+pct(a.historical_metrics.ctr)+'; CVR '+pct(a.historical_metrics.cvr)+'.','## Budget scenarios (unverified)','| Scenario | Media | Attributed net revenue | Business net revenue | New customers | Hypothetical incremental contribution |','|---|---:|---:|---:|---:|---:|');
 for(const [k,s] of Object.entries(a.scenarios))sections.push('| '+[k,money(s.spend),money(s.attributed_net_revenue),money(s.total_business_net_revenue),fmt(s.new_customers),money(s.hypothetical_incremental_contribution)].join(' | ')+' |');
 sections.push('Budget ceiling '+money(a.budget_ceiling)+'. Incremental media requested ₹0. No authorization. Causal lift unknown.','## Proposed actions');
 for(const r of [...a.repairs,...a.products])sections.push('- **'+r.title+'** — '+r.action+'; success: '+r.expected_outcome.criterion+'; owner: '+r.owner);
 sections.push('## Proposed experiments (not executed)');
 for(const e of a.experiments)sections.push('- '+e.title+': '+e.control+' vs '+e.treatment+'. Primary: '+e.primary+'. Guardrails: '+e.guardrails);
 sections.push('## 90-day roadmap');
 for(const r of a.roadmap)sections.push('- '+r.window+': '+r.owner+' — '+r.deliverable+'. Success: '+r.success+'. Gate: '+r.gate);
 sections.push('## Stakeholder cadence');
 for(const s of a.stakeholders.cadence)sections.push('- '+s.meeting+': '+s.role+'; '+s.ask);
 return sections.join('\n\n')+'\n';
}
