import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, mkdtempSync, cpSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {cases,fixture,audit,limits,performance,evaluate,upperBound} from './tools.mjs';
const trace=id=>readFileSync(new URL('evidence/'+id+'.jsonl',import.meta.url),'utf8').trim().split('\n').map(JSON.parse);
const run=(id,from,to,amount)=>evaluate(fixture(id),cases[id],{from,to,amount});
test('source figures and preserved baseline',()=>{
  const p=performance(fixture('S1'));
  assert.equal(p.portfolio.planned,6700000);
  assert.equal(p.portfolio.spend,1940000);
  assert.equal(p.campaigns[0].cpa,866.67);
  assert.equal(p.campaigns[1].roas,3.3);
  assert.equal(p.campaigns[0].contribution,-359250);
  const r=run('S1','S2','H2',200000);
  assert.equal(r.outcomes[0].deltaRevenue,220550);
  assert.equal(r.outcomes[0].deltaContribution,121302.5);
  assert.ok(Object.values(r.checks).every(Boolean));
});
test('simulation preserves original source state',()=>{
  const s=fixture('S1'),before=structuredClone(s);
  evaluate(s,cases.S1,{from:'C2',to:'H2',amount:200000});
  assert.deepEqual(s,before);
});
test('underperformance comparison favors creator shift on modeled economics',()=>{
  assert.ok(run('S1','C2','H2',200000).outcomes[0].deltaContribution>run('S1','S2','H2',200000).outcomes[0].deltaContribution);
});
test('insufficient budget and partial relaxation rejected',()=>{
  assert.equal(run('S2','S0','H0',200000).status,'invalid');
  assert.equal(limits(fixture('S2'),cases.S2).lines.find(l=>l.id==='S0').maxAvailable,120000);
  assert.equal(run('S2','S0','H0',120000).checks.exactAmount,false);
});
test('missing revenue fails closed',()=>{
  assert.deepEqual(audit(fixture('S3')).missing,['H0.revenue']);
  assert.equal(performance(fixture('S3')).status,'blocked');
  assert.equal(run('S3','S2','H2',200000).status,'blocked');
});
test('hard conflict: target and funding floor cannot both be achieved',()=>{
  assert.equal(run('S4','S2','H2',200000).checks.minimumFunding,false);
  assert.equal(run('S4','S2','H2',100000).checks.revenueTarget,false);
  assert.equal(upperBound(fixture('S4'),cases.S4,{from:'S2',to:'H2'}).targetImpossible,true);
});
test('invalid route, unfunded task, negative amount; revised route feasible',()=>{
  assert.match(run('S5','H2','S2',1000000).reason,/tasks unfunded/);
  assert.match(run('S5','H2','S0',200000).reason,/same month/);
  assert.equal(run('S5','S2','H2',-100).status,'invalid');
  assert.equal(run('S5','S2','H2',200000).status,'feasible');
});
for(const id of Object.keys(cases)) test(id+' trace replay verifies deterministic outputs and final gate',()=>{
  const entries=trace(id);
  for (const [i,e] of entries.entries()){
    assert.equal(e.step,i+1);
    assert.ok(e.selectionReason);
    let expected;
    switch(e.tool){
      case 'audit':expected=audit(fixture(id));break;
      case 'limits':expected=limits(fixture(id),cases[id]);break;
      case 'performance':expected=performance(fixture(id));break;
      case 'evaluate':expected=evaluate(fixture(id),cases[id],e.args);break;
      case 'bound':expected=upperBound(fixture(id),cases[id],e.args);break;
    }
    if(expected)assert.deepEqual(e.result,expected);
  }
  const last=entries.at(-1);
  assert.equal(last.tool,'escalate');
  assert.equal(last.result.approvalGranted,false);
  assert.equal(last.result.liveWrite,false);
  assert.equal(last.result.status,['S1','S5'].includes(id)?'PENDING_HUMAN_APPROVAL':'HOLD_FOR_HUMAN_REVIEW');
  if(last.result.proposal){
    const e=entries.find(x=>x.step===last.result.evidenceStep);
    assert.equal(e.result.status,'feasible');
    assert.deepEqual(last.result.proposal,e.result.proposal);
  }
});
test('CLI gate rejects infeasible or absent evidence; accepts only feasible recorded candidate',()=>{
  const temp=mkdtempSync(path.join(tmpdir(),'advisor-test-'));
  try {
    for(const item of ['tools.mjs','cases.json','upstream'])cpSync(new URL(item,import.meta.url),path.join(temp,item),{recursive:true});
    const cli=(...args)=>spawnSync(process.execPath,[path.join(temp,'tools.mjs'),...args],{encoding:'utf8'});
    assert.notEqual(cli('S1','escalate',JSON.stringify({decision:'recommend',evidenceStep:42,recommendation:'test'})).status,0);
    assert.equal(cli('S2','evaluate',JSON.stringify({from:'S0',to:'H0',amount:200000})).status,0);
    assert.notEqual(cli('S2','escalate',JSON.stringify({decision:'recommend',evidenceStep:1,recommendation:'test'})).status,0);
    assert.equal(cli('S1','evaluate',JSON.stringify({from:'S2',to:'H2',amount:200000})).status,0);
    const ok=cli('S1','escalate',JSON.stringify({decision:'recommend',evidenceStep:1,recommendation:'test'}));
    assert.equal(ok.status,0);
    assert.equal(JSON.parse(ok.stdout).result.approvalGranted,false);
  }finally{rmSync(temp,{recursive:true,force:true});}
});
