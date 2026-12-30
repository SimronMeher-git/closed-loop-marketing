const offers=[
// name, making, MOQ, days, acceptance %, monthly units, credit days, on time %
['Aster',1450,4,21,98,100,30,95],['Beryl',1190,8,30,95,120,15,90],['Cove',1650,3,16,99,80,45,97],['Aster • counter',1320,3,18,97,100,45,95]]
const score=([n,c,m,l,q,k,p,r])=>[1190/c,3/m,16/l,q/100,k/120,p/45,r/100].reduce((s,x,i)=>s+x*[25,15,10,20,5,10,15][i],0)
const range=[ // name, form, grams, stone cost, ticket, monthly demand
['Fold','Studs',.78,0,10990,18],['Step','Studs',.9,950,13990,15],['Tide','Studs',1.12,1900,17990,11],['Span','Studs',1.45,2850,21990,5],
['Line','Pendant',.55,0,8990,16],['Trace','Pendant',.71,950,11990,14],['Arc','Pendant',.99,1900,15990,9],['Loop','Pendant',1.28,2850,19990,4],
['Bend','Ring',1.05,0,12990,7],['Edge','Ring',1.25,950,16990,6],['Dusk','Ring',1.55,1900,20990,4],['Crest','Ring',1.95,2850,24990,2]]
const base={gold:0,making:0,price:0,discount:5,mix:0,demand:0,elasticity:1.2,loss:10,vendor:0,budget:600,minimum:12,ref:7442.27,proc:0,purity:14,waste:0,recovery:0,gem:950,pack:180,ship:140,rework:3000,sell:5.5,tax:3,fee:90000,target:0,order:60,inspect:5,launch:90,ready:1}
const cases={Base:base,Upside:{...base,gold:-5,demand:15,discount:3,vendor:3},Stress:{...base,gold:15,making:10,demand:-20,discount:10,loss:25}}
const bounds={gold:[-25,35],making:[-20,30],price:[-15,25],discount:[0,30],mix:[-40,40],demand:[-50,50],elasticity:[0,3],loss:[0,100],vendor:[0,3],budget:[100,1200],minimum:[0,35],ref:[1000,30000],proc:[-50,50],purity:[9,24],waste:[0,30],recovery:[0,100],gem:[0,5000],pack:[0,1000],ship:[0,1000],rework:[0,20000],sell:[0,40],tax:[0,30],fee:[0,500000],target:[0,500000],order:[1,180],inspect:[1,30],launch:[1,240],ready:[0,1]}
function plan(o,opt=true){
for(let [k,[a,b]] of Object.entries(bounds))if(!Number.isFinite(o[k])||o[k]<a||o[k]>b||!['elasticity','ref','sell','tax','waste','proc'].includes(k)&&!Number.isInteger(o[k]))throw Error('Check '+k)
const [,fee,m,l,q,cap]=offers[o.vendor], f=k=>1+o[k]/100
const rows=range.map(([name,type,g,stone,list,d],i)=>{
let stones=stone/950;stone=stones*o.gem
let ticket=Math.round(list*f('price')),paid=ticket*(1-o.discount/100),net=paid/f('tax'),metal=g*o.ref*f('gold')*f('proc')*o.purity/14*(1+o.waste/100*(1-o.recovery/100)),make=fee*f('making')+o.rework*(100-q)/q,cost=metal+stone+make+o.pack,gm=net-cost,gc=gm-o.ship-net*o.sell/100,inc=gc-2200*o.loss/100,
want=Math.round(d*f('demand')*(1+o.mix/100*(i<4?1:i<8?-49/43:0))*(paid/(.95*list))**(-o.elasticity)),eligible=gc/net>=o.minimum/100&&inc>0
return {fee:o.fee,stones,grossWeight:g+stones*.002,name,type,g,stone,ticket,paid,net,metal,make,cost,gm,gc,inc,want,eligible}})
let qty=rows.map(()=>0)
if(opt==='greedy'){
let b=o.budget,u=cap
for(let {x,i} of rows.map((x,i)=>({x,i})).sort((a,b)=>b.x.inc/b.x.cost-a.x.inc/a.x.cost||a.i-b.i)){
if(!x.eligible)continue
let n=Math.min(u,Math.max(m,x.want),Math.floor(b*1000/x.cost))
if(n>=m&&x.inc*Math.min(n,x.want)>.02*x.cost*Math.max(0,n-x.want)){qty[i]=n;u-=n;b-=Math.ceil(n*x.cost/1000)}
}
}else if(opt){
// sparse bounded knapsack, one choice per design. Cost rounded up per line.
let dp=new Map([[0,[0,[]]]])
for(let x of rows){
let next=new Map
for(let [key,[profit,picks]] of dp){
let u=key%1000,b=Math.floor(key/1000)
for(let n=0;n<=(x.eligible?Math.max(m,x.want):0)&&n+u<=cap;n++){
if(n&&n<m)continue
let spend=b+Math.ceil(x.cost*n/1000);if(spend>o.budget)break
let id=spend*1000+u+n,v=profit+Math.min(n,x.want)*x.inc-(n-Math.min(n,x.want))*x.cost*.02
if(v>(next.get(id)?.[0]??-Infinity))next.set(id,[v,[...picks,n]])
}}
dp=next}
qty=[...dp.values()].reduce((a,b)=>a[0]>=b[0]?a:b)[1]
}else{
let b=o.budget,u=cap
for(let i=0;i<rows.length;i++){let n=Math.max(6,m),s=Math.ceil(rows[i].cost*n/1000)
if(rows[i].eligible&&b>=s&&u>=n){qty[i]=n;b-=s;u-=n}}
}
return rows.map((x,i)=>{let stock=qty[i],sold=Math.min(stock,x.want),left=stock-sold
return {...x,stock,sold,left,spend:stock*x.cost,revenue:sold*x.net,gross:sold*x.gm,contribution:sold*x.gc,value:sold*x.inc-left*x.cost*.02}})
}
function total(rows){
let sum=k=>rows.reduce((s,x)=>s+x[k],0),v=rows.reduce((s,x)=>s+x.sold*x.inc,0),avg=rows.reduce((s,x)=>s+(x.stock+x.left)*x.cost/2,0),sold=sum('sold'),rev=sum('revenue')
return {...Object.fromEntries(['want','stock','sold','left','spend','revenue','gross','contribution','value'].map(k=>[k,sum(k)])),rate:sum('contribution')/rev||0,margin:sum('gross')/rev||0,fill:sold/sum('want')||0,turn:(rev-sum('gross'))/avg||0,roi:sum('gross')/avg||0,st:sold/sum('stock')||0,be:v>0?Math.ceil((rows[0].fee+v-sum('value'))*sold/v):'—'}}
function action(x,b){
if(!x.eligible)return x.gc<=0?'Discontinue · negative unit economics':'Reprice · fails hurdle'
if(!x.stock)return 'Reduce to zero · constrained'
if(!b.stock)return 'Introduce · funded'
if(x.stock>b.stock)return 'Expand · higher return'
if(x.stock<b.stock||x.left)return 'Reduce exposure · check MOQ'
return 'Retain · stable buy'}
if(typeof module!='undefined')module.exports={base,offers,score,cases,plan,total,action,range}
function verdict(o,a){
 const t=total(a),[, ,m,l,,cap]=offers[o.vendor],arrival=o.order+l,end=arrival+o.inspect,profit=t.value-o.fee
 let hard=[],soft=[]
 if(!t.stock)hard.push('Hold launch · no qualifying buy')
 if(t.spend>1000*o.budget||a.reduce((s,x)=>s+Math.ceil(x.spend/1000),0)>o.budget)hard.push('Budget exceeded')
 if(a.some(x=>x.stock&&(x.stock<m||!Number.isInteger(x.stock))))hard.push('MOQ or quantity breach')
 if(t.stock>cap)hard.push('Capacity exceeded')
 if(a.some(x=>x.stock&&(x.gc/x.net<o.minimum/100||x.inc<=0)))hard.push('Unit economics below hurdle')
 if(profit<=0)hard.push('No positive surplus after fee')
 else if(profit<o.target)soft.push('Below profit target')
 if(!o.ready)hard.push('Prototype, quote or retail sign-off missing')
 if(o.order<56)hard.push('Order precedes day 56 approval gate')
 if(end>o.launch)soft.push('Delay launch to day '+end+' or later. '+(o.launch-l-o.inspect>=56?'Order by day '+(o.launch-l-o.inspect)+' after approvals.':'Switch supplier or defer.'))
 return {status:hard.length?'DEFER LAUNCH':soft.length?'REVISE COMMERCIAL PLAN':'APPROVE PILOT',reasons:hard.concat(soft),arrival,end,profit,ok:!hard.length&&!soft.length}
}
function lock(o){
 let a=plan(o)
 if(!verdict(o,a).ok)throw Error('Not eligible to freeze')
 return Object.freeze({o:Object.freeze({...o}),a:Object.freeze(a.map(Object.freeze))})
}
const shock={change:0,markdown:0,extra:0,days:30,carry:2,conversion:100}
const limits={change:[-100,100],markdown:[-40,40],extra:[-30,70],days:[1,180],carry:[0,10],conversion:[0,100]}
function stress({o,a},s){
 for(let [k,[min,max]] of Object.entries(limits))if(!Number.isInteger(s[k])||s[k]<min||s[k]>max)throw Error('Check '+k)
 let disc=o.discount+s.extra
 if(disc<0||disc>95)throw Error('Total discount must be 0–95%')
 return a.map(x=>{
 let ticket=Math.round(x.ticket*(1+s.markdown/100)),paid=ticket*(1-disc/100),net=paid/(1+o.tax/100),gm=net-x.cost,gc=gm-o.ship-net*o.sell/100,inc=gc-22*o.loss,
 want=Math.round(x.want*(1+s.change/100)*(paid/x.paid)**(-o.elasticity)),sold=Math.min(x.stock,Math.round(want*s.conversion/100)),left=x.stock-sold
 return {...x,ticket,paid,net,gm,gc,inc,want,sold,left,revenue:sold*net,gross:sold*gm,contribution:sold*gc,value:sold*inc-left*x.cost*s.carry/100*s.days/30}
 })
}
if(typeof module!='undefined')Object.assign(module.exports,{verdict,lock,shock,stress,bounds})
