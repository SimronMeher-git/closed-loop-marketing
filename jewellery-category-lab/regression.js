const {base,plan,total,verdict,lock,stress,shock,cases,bounds,offers}=require('./model'),fs=require('fs'),assert=require('node:assert/strict'),hash=require('crypto')
const near=(a,b)=>assert(Math.abs(a-b)<1e-6)
for(let [k,[lo,hi]] of Object.entries(bounds))for(let v of [lo-1,hi+1,null,NaN])assert.throws(()=>plan({...base,[k]:v}))
console.log(Object.keys(bounds).length*4,'invalid inputs rejected')
function check(o){return verdict(o,plan(o))}
for(let [budget,p] of [[100,-62206],[300,-5467],[600,70904]]){
 let o={...base,budget},v=check(o);assert.equal(Math.round(v.profit),p);assert.equal(v.ok,p>0)
 if(p<0)assert.throws(()=>lock(o))
}
for(let o of [cases.Stress,{...base,ready:0},{...base,order:55},{...base,fee:160904}])assert.equal(check(o).status,'DEFER LAUNCH')
for(let o of [{...base,target:80000},{...base,vendor:1},{...base,inspect:10}])assert.equal(check(o).status,'REVISE COMMERCIAL PLAN')
assert(check({...base,vendor:1,launch:95}).ok)
for(let n of [1,101]){let a=plan(base);a[0].stock=n;assert(!verdict(base,a).ok)}
let frozen=lock(base),initial=JSON.stringify(frozen)
const cash=t=>Math.round(t.value-base.fee)
let stressCSV=['change,sold,left,exposure,GC,after_fee,sell_through']
for(let [change,sold,left,p] of [[0,69,0,70904],[-20,58,11,43048],[-30,52,17,27960],[-40,45,24,9674],[-50,40,29,-2577]]){
 let a=stress(frozen,{...shock,change}),t=total(a)
 assert.deepEqual([t.sold,t.left,cash(t)],[sold,left,p])
 near(t.spend,598096.5999959185)
 stressCSV.push([change,t.sold,t.left,Math.max(0,Math.round((t.spend-t.revenue+t.gross)*100)/100),t.contribution,t.value-base.fee,t.st].join(','))
}
fs.writeFileSync('fixed.csv',stressCSV.join('\n'))
let run=s=>total(stress(frozen,{...shock,...s}))
near(run({conversion:0,days:60,carry:3}).value,-run({}).spend*.06)
assert(run({extra:5}).value<run({}).value)
assert.throws(()=>run({extra:-6}))
assert.equal(JSON.stringify(frozen),initial)
let altered=plan({...base,ref:8000,purity:18,proc:-10,waste:10,recovery:70,gem:1200,pack:145,ship:121,rework:2000,sell:6,tax:5})[1]
near(altered.grossWeight,.902)
near(altered.cost,.9*8000*18/14*.9*1.03+1200+1450+2000*2/98+145)
near(altered.gc,13990*.95/1.05*.94-121-altered.cost)
near(plan({...base,waste:25,recovery:100})[0].cost,plan(base)[0].cost)
let csv=['cap_k,method,styles,spend,GC,GC_per_rupee,fill,sell_through,exposure,post_fee']
for(let budget of [600,554])for(let p of [false,'greedy',true]){
 let r=plan({...base,budget},p),t=total(r)
 if(p=='greedy'&&budget==600)assert.deepEqual([Math.round(t.spend),Math.round(t.contribution),cash(t)],[573418,169980,65680])
 csv.push([budget,p===false?'Equal':p===true?'Optimized':'Greedy',r.filter(x=>x.stock).length,t.spend,t.contribution,t.contribution/t.spend,t.fill,t.st,Math.max(0,Math.round((t.spend-t.revenue+t.gross)*100)/100),t.value-90000].join(','))
}
fs.writeFileSync('policies.csv',csv.join('\n'))
for(let c of Object.values(cases))for(let vendor=0;vendor<4;vendor++){
 let o={...c,vendor},r=plan(o,'greedy'),t=total(r)
 assert(t.spend<=o.budget*1000&&t.stock<=offers[vendor][5]&&r.every(x=>!x.stock||x.stock>=offers[vendor][2]&&x.eligible))
 assert(t.value<=total(plan(o)).value+1e-6)
}
for(let [name,h] of [['market.jsonl','38cda541b17faece2608453c2a2870df642e956959fa02ceadac01381a2fd076'],['benchmark.csv','481f07dd23676a6fd722d443d3ac769523806cf3e25186ce09852e094a7f82bc']])assert.equal(hash.createHash('sha256').update(fs.readFileSync(name)).digest('hex'),h)
let read=f=>fs.readFileSync(f,'utf8').trim().split('\n').map(JSON.parse),newRows=read('additions.jsonl'),old=read('market.jsonl')
assert.equal(newRows.length,42)
assert.equal(new Set([...newRows,...old].map(x=>x.id||x.name)).size,243)
for(let x of newRows)assert(!old.some(y=>x.name==y.name)&&x.metal.startsWith('14K')&&x.grams>=.55&&x.grams<=1.65&&x.price>0&&x.date=='2026-12-30'&&x.age&&x.url.startsWith('https://www.bluestone.com/')&&x.url.includes('diamond'))
console.log('PASS • decision, timing, frozen lot, alternative policies, cost bridge, original hashes, provenance')
let scenarios=[base,cases.Upside,cases.Stress,...Array.from({length:14},(_,i)=>({...base,budget:100+60*i,vendor:i%4,gold:i-6,mix:i*4-26,demand:i-10,discount:i,loss:i*2}))]
fs.writeFileSync('crosscheck.json',JSON.stringify(scenarios.map(o=>({o,a:plan(o),supplier:offers[o.vendor]}))))
