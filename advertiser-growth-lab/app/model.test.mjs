import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fmt,money,pct,ratio,esc,getAccount,getGrowth,getMetric,getMeasurement,getOptimizer,checkSnapshot,selectPlan,filterFindings,qbrMarkdown} from './model.js';
const d=JSON.parse(readFileSync(new URL('data.json',import.meta.url)));
test('snapshot validated and unsafe provenance rejected',()=>{assert.equal(checkSnapshot(d),d);assert.throws(()=>checkSnapshot({...d,simulation:false}));});
test('money and missing value formatting',()=>{assert.equal(money(10000000),'₹1.00 Cr');assert.equal(money(-100000),'−₹1.00 L');assert.equal(money(null),'—');assert.equal(pct(null),'—');assert.equal(ratio(0),'0.00x');assert.equal(fmt(100000),'1,00,000');});
test('HTML escaping',()=>assert.equal(esc('<script>&"'), '&lt;script&gt;&amp;&quot;'));
for(const id of Object.keys(d.registry)){
 test(id+' joins and account scope',()=>{assert.equal(getAccount(d,id).account_id,id);assert.equal(getGrowth(d,id).account_id,id);assert.equal(getMetric(d,id).entity,id);assert.equal(getMeasurement(d,id).account_id,id);});
 test(id+' diagnostic filters',()=>{const r=filterFindings(d,id,'all','all');assert(r.every(x=>x.account_id===id&&x.week>=10));assert.equal(filterFindings(d,id,'nonexistent','all').length,0);assert(filterFindings(d,id,'tracking_gap','all','all').every(x=>x.rule==='tracking_gap'));});
 test(id+' QBR generated',()=>{const m=qbrMarkdown(getAccount(d,id));assert(m.includes(getAccount(d,id).name));assert(m.includes('No authorization'));assert(m.includes('90-day roadmap'));assert(m.includes('not executed'));});
 for(const cap of Object.keys(d.optimizer_presets))for(const gate of ['unverified','selective_pilot','hypothetical_repair_pilot']){
  test(id+' '+cap+' '+gate+' solution selection',()=>{const o=getOptimizer(d,id,cap,gate);assert(o);for(const k of ['strict','alternative','sensitivity'])assert(selectPlan(o,k).status);assert(!o.spend_authorized);});
 }
}
test('invalid optimizer plan rejected',()=>assert.throws(()=>selectPlan({},'bad')));
