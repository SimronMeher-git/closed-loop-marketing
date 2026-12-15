// V3: deliberately limited, fail-closed objective contract. Arbitrary natural
// language is a draft, never an authorization to recommend a money transfer.
import {createHash} from 'node:crypto';
import {cases} from './engine/tools.mjs';
const IDS=['S0','S1','S2','H0','H1','H2','C0','C1','C2'];
const NUMS=['maxTransfer','exactTransfer','minRevenueUplift'];
const MONTHS=['2027-01','2027-02','2027-03'];
const positive=(n,min=1)=>Number.isSafeInteger(n)&&n>=min&&n<=7500000;
const clean=(val,max)=>typeof val==='string'&&val.length<=max?val.trim():'';
const stable=o=>JSON.stringify(o,Object.keys(o).sort()); // only flat normalized fields used below
const flat=c=>({month:c.month,maxTransfer:c.maxTransfer??null,exactTransfer:c.exactTransfer??null,minRevenueUplift:c.minRevenueUplift??null,requiredFrom:c.requiredFrom??null,requiredTo:c.requiredTo??null,minRemaining:JSON.stringify(Object.entries(c.minRemaining||{}).sort()),missing:!!c.missing});
const signature=c=>stable(flat(c));
export function normalize(input){
 if(!input||typeof input!=='object'||Array.isArray(input))throw Error('Invalid objective input');
 const allowed=['objective','month','maxTransfer','exactTransfer','minRevenueUplift','requiredFrom','requiredTo','minRemaining','injectMissing','runtime','id','missing'];
 if(Object.keys(input).some(k=>!allowed.includes(k)))throw Error('Clarify unsupported structured objective fields; no transfer authorization.');
 if(input.injectMissing!==undefined&&typeof input.injectMissing!=='boolean')throw Error('Clarify missing-data test flag.');
 if(input.missing!==undefined&&(!input.injectMissing||input.missing?.line!=='H0'||input.missing?.field!=='revenue'||Object.keys(input.missing).some(k=>!['line','field'].includes(k))))throw Error('Clarify unsupported missing-data fixture.');
 const objective=clean(input.objective,1800);
 if(!objective)throw Error('Enter a commercial objective of at most 1800 characters.');
 const c={objective,month:input.month};
 if(!MONTHS.includes(c.month))throw Error('Choose a valid month.');
 for(const k of NUMS)if(input[k]!==undefined&&input[k]!==null&&input[k]!==''){
  if(!positive(input[k]))throw Error(k+' must be a positive whole INR amount up to the portfolio ceiling.');
  c[k]=input[k];
 }
 for(const k of ['requiredFrom','requiredTo'])if(input[k]!==undefined&&input[k]!==null&&input[k]!==''){
  if(!IDS.includes(input[k]))throw Error('Invalid route ID');c[k]=input[k];
 }
 if(input.minRemaining!==undefined&&input.minRemaining!==null){
  if(typeof input.minRemaining!=='object'||Array.isArray(input.minRemaining))throw Error('Invalid funding floor');
  const floors={};
  for(const [id,v] of Object.entries(input.minRemaining)){
   if(!IDS.includes(id)||!positive(v,0))throw Error('Invalid funding floor');floors[id]=v;
  }
  if(Object.keys(floors).length)c.minRemaining=floors;
 }
 if(input.injectMissing===true)c.missing={line:'H0',field:'revenue'};
 return c;
}
export function canonicalObjective(c){
 const parts=['Evaluate a single same-month transfer for positive Base modeled contribution, with unchanged total approved spend and actuals','month '+c.month];
 parts.push('maximum transfer INR '+(c.maxTransfer??'not specified'),'exact transfer INR '+(c.exactTransfer??'not specified'),'required source '+(c.requiredFrom??'any eligible line'),'required destination '+(c.requiredTo??'any eligible line'),'minimum Base modeled revenue uplift INR '+(c.minRevenueUplift??'not specified'),'funding floors '+(Object.entries(c.minRemaining||{}).sort().map(([id,n])=>id+' INR '+n).join(', ')||'none'),'missing-data test '+(c.missing?'enabled':'disabled'));
 return parts.join('; ')+'.';
}
export function objectiveContract(c){
 const canonical=canonicalObjective(c);
 const exactPreset=Object.entries(cases).find(([,p])=>p.objective===c.objective&&signature(p)===signature(c));
 const samePresetText=Object.values(cases).some(p=>p.objective===c.objective);
 const errors=[];
 if(c.maxTransfer&&c.exactTransfer&&c.exactTransfer>c.maxTransfer)errors.push('Exact transfer exceeds the maximum transfer.');
 if(c.requiredFrom&&c.requiredTo&&c.requiredFrom===c.requiredTo)errors.push('Source and destination must differ.');
 for(const k of ['requiredFrom','requiredTo'])if(c[k]&&MONTHS[Number(c[k].slice(1))]!==c.month)errors.push(k+' must belong to the specified month.');
 if(!exactPreset&&!c.maxTransfer&&!c.exactTransfer)errors.push('Custom transfer objectives require a positive maximum or exact transfer amount.');
 if(!exactPreset&&c.objective!==canonical)errors.push(samePresetText?'Preset objective conflicts with edited structured constraints.':'Free-text objective is not a validated transfer authorization. Clarify or explicitly formulate a new structured objective.');
 return {status:errors.length?'CLARIFICATION_REQUIRED':'AWAITING_OBJECTIVE_CONFIRMATION',canonical,errors,preset:exactPreset?.[0]??null,
 purpose:'SINGLE_SAME_MONTH_TRANSFER_POSITIVE_BASE_CONTRIBUTION',dataSource:'ORIGINAL_SYNTHETIC_SEED_NOT_MUTABLE_BROWSER_STATE'};
}
export function tokenFor(id,c){return createHash('sha256').update(JSON.stringify({id,c,canonical:canonicalObjective(c)})).digest('hex');}
export function confirmed(s){
 const fresh=objectiveContract(s.constraints);
 return s.contract.status==='AWAITING_OBJECTIVE_CONFIRMATION'&&fresh.status==='AWAITING_OBJECTIVE_CONFIRMATION'&&s.contract.canonical===fresh.canonical&&s.confirmation?.contractToken===tokenFor(s.id,s.constraints)&&s.confirmation.transferAuthorized===true&&s.confirmation.objective===s.constraints.objective&&s.confirmation.canonical===fresh.canonical;
}
export function confirmObjective(s,input){
 if(s.state!=='AWAITING_OBJECTIVE_CONFIRMATION'||s.confirmation||objectiveContract(s.constraints).status!=='AWAITING_OBJECTIVE_CONFIRMATION')throw Error('Objective requires clarification or is already confirmed; no transfer recommendation permitted.');
 if(!input||typeof input!=='object'||Array.isArray(input)||Object.keys(input).some(k=>!['contractToken','confirm','transferAuthorized'].includes(k))||input.confirm!==true||input.transferAuthorized!==true||input.contractToken!==tokenFor(s.id,s.constraints))throw Error('Explicit confirmation of the exact objective, transfer permission and constraints is required.');
 s.confirmation={contractToken:input.contractToken,transferAuthorized:true,confirmedAt:new Date().toISOString(),objective:s.constraints.objective,canonical:s.contract.canonical,source:'human-confirmation endpoint (simulated local role)'};
 s.state='WAITING_FOR_AGENT'; return s.confirmation;
}
