// Genuine local model only. Never substitutes a test double.
// Run on a reviewer machine with installed Ollama and model.
import {mkdir,writeFile} from 'node:fs/promises';
import {createSession,confirmObjective,runAutonomous,view,presets} from './agent.mjs';
import {canonicalObjective,normalize} from './objective.mjs';
const model=process.env.OLLAMA_MODEL||'qwen2.5:7b';
let available=false;
try{
 const r=await fetch('http://127.0.0.1:11434/api/tags',{signal:AbortSignal.timeout(3000)});
 if(r.ok)available=(await r.json()).models.some(x=>x.name===model||x.model===model);
}catch{}
if(!available){console.error('NOT TESTED: genuine local Ollama model unavailable:',model);process.exitCode=2;}
else{
 const dir='evidence/local-ollama-'+Date.now();await mkdir(dir,{recursive:true});
 const novel={objective:'draft',month:'2027-03',maxTransfer:50000,minRevenueUplift:64000,requiredFrom:'C2',requiredTo:'H2'};
 novel.objective=canonicalObjective(normalize(novel));
 const configurations=[...presets.map(p=>({name:p.id,input:p,expect:['S1','S5'].includes(p.id)?'PENDING_HUMAN_APPROVAL':'HOLD_FOR_HUMAN_REVIEW'})),{name:'novel',input:novel,expect:'PENDING_HUMAN_APPROVAL'}];
 const summary=[];
 for(const {name,input,expect} of configurations){
  const s=createSession(input,'ollama');
  // Explicit reviewer-authorized synthetic QA fixture confirmation, not a real approval.
  confirmObjective(s,{contractToken:s.contractToken,confirm:true,transferAuthorized:true});
  const started=Date.now();
  const save=()=>writeFile(dir+'/'+name+'.json',JSON.stringify(view(s),null,2));
  await save();await runAutonomous(s,undefined,model,save);await save();
  const passed=Boolean(s.modelTag)&&s.state===expect;
  const result={scenario:name,configuredModel:model,actualModelTag:s.modelTag,state:s.state,expected:expect,steps:s.trace.length,elapsedMs:Date.now()-started,passed,error:s.error??null};
  console.log(JSON.stringify(result));summary.push(result);
 }
 await writeFile(dir+'/summary.json',JSON.stringify(summary,null,2));
 if(summary.some(r=>!r.passed))process.exitCode=1;
}
