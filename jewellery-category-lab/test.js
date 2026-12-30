const {plan,base,total,cases,score,offers,action}=require('./model'),ok=require('node:assert/strict'),fs=require('fs')
const near=(a,b)=>ok(Math.abs(a-b)<.0001,[a,b].join('/'))
const data=fs.readFileSync('market.jsonl','utf8').trim().split('\n').map(JSON.parse)
ok.equal(data.length,201);ok.equal(new Set(data.map(x=>x.id||x.name)).size,201)
for(let x of data)ok(x.price>0&&x.grams>0&&x.metal.startsWith('14K')&&x.date=='2026-12-30'&&new URL(x.url).hostname==(x.brand=='Mia'?'www.miabytanishq.com':'www.bluestone.com'))
for(let k of Object.keys(base).slice(0,11))for(let v of [NaN,Infinity,9999,null])ok.throws(()=>plan({...base,[k]:v}))
for(let [i,s] of [84.07,76.79,90.71,94.24].entries())near(+score(offers[i]).toFixed(2),s)
for(let c of Object.values(cases))for(let vendor=0;vendor<4;vendor++)for(let opt of [false,true]){
let o={...c,vendor},r=plan(o,opt),t=total(r),[,fee,m,,qa,cap]=offers[vendor]
ok.deepEqual(r,plan(o,opt));ok(t.spend<=o.budget*1000&&t.stock<=cap)
let check=0
for(let x of r){
let cost=7442.27*x.g*(1+o.gold/100)+x.stone+fee*(1+o.making/100)+300000/qa-3000+180
near(x.cost,cost)
let net=x.ticket*(100-o.discount)/103,gc=net*.945-cost-140
near(gc,x.gc);ok(!x.stock||x.stock>=m&&gc>=net*o.minimum/100&&gc>22*o.loss)
ok(x.left>=0&&x.sold<=x.want&&x.sold+x.left==x.stock)
check+=x.sold*(gc-22*o.loss)-.02*x.left*cost
}near(t.value,check)}
let r=plan(base),t=total(r)
near(t.contribution,176083.742237);ok.equal(t.be,39);ok.equal(total(plan(cases.Stress)).stock,0)
ok.equal(action(r[0],plan(base,false)[0]).split(' ')[0],'Retain')
let best=0
function search(i,b,v){if(i==12){best=Math.max(best,v);return}
search(i+1,b,v)
let x=r[i];if(x.eligible)for(let n=4;n<=Math.max(4,x.want)&&Math.ceil(n*x.cost/1000)<=b;n++)search(i+1,b-Math.ceil(n*x.cost/1000),v+Math.min(n,x.want)*x.inc-.02*Math.max(0,n-x.want)*x.cost)}
search(0,100,0);near(total(plan({...base,budget:100})).value,best)
console.log('PASS • 201 records, 44 original invalid inputs, 4 scores, 24 plans, ₹100k exhaustive check')
console.log('₹554k ceiling',total(plan({...base,budget:554})))
fs.writeFileSync('plans.csv','case,method,'+Object.keys(r[0]).join(',')+'\n'+Object.entries(cases).flatMap(([k,c])=>[false,true].flatMap(opt=>plan(c,opt).map(x=>[k,opt?'optimized':'equal',...Object.values(x)].join(',')))).join('\n'))
