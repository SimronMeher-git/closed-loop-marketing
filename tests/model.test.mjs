import test from 'node:test';
import assert from 'node:assert/strict';
import { seed } from '../src/seed.js';
import { apply, budget, rows, kpis, sum, restore } from '../src/model.js';

const campaign = { type:'createCampaign', name:'Search retargeting', channel:'Paid Search', objective:'Recover high-intent buyers.', cpa:'350', aov:'900' };
const request = { type:'requestBudget', campaign:'P20', month:'2027-03', amount:'300000' };
const approve = { type:'decideBudget', id:'B21', decision:'Approved' };
const transfer = { type:'proposeTransfer', from:'S2', to:'H2', amount:'200000', reason:'CPA gap' };
const task = { type:'addTask', campaign:'search', owner:'Meera · Growth', hours:8, due:'2027-03-13', title:'QA refreshed ads', dependency:'T3' };
const actual = { type:'recordActuals', id:'H2', spend:100000, impressions:150000, clicks:5000, conversions:400, revenue:360000 };

test('seed reconciles to ₹67 lakh allocated and ₹19.4 lakh actual', () => {
  const s = seed();
  assert.equal(s.ceiling,7500000);
  assert.equal(budget(s),6700000);
  assert.equal(kpis(rows(s)).spend,1940000);
  assert.equal(kpis(rows(s)).variance,4760000);
});

test('approve, reject, and re-request a new campaign allocation', () => {
  const draft = apply(seed(),campaign);
  const pending = apply(draft,request);
  assert.equal(budget(pending),6700000);
  assert.throws(() => apply(pending,request),/already has/);
  assert.equal(budget(apply(pending,approve)),7000000);
  const rejected = apply(pending,{...approve,decision:'Rejected'});
  assert.equal(rejected.campaigns.at(-1).status,'Rejected');
  const resubmitted = apply(rejected,request);
  assert.equal(apply(resubmitted,{...approve,id:'B22'}).campaigns.at(-1).status,'Approved');
});

test('approval revalidates available portfolio headroom', () => {
  let s = apply(apply(seed(),campaign),{...request,amount:700000});
  s = apply(s,{...request,month:'2027-02',amount:300000});
  assert.throws(() => apply(s,{...request,month:'2027-01',amount:800001}),/ceiling/);
  s = apply(s,approve);
  assert.throws(() => apply(s,{...approve,id:'B22'}),/ceiling/);
  assert.equal(budget(s),7400000);
});

test('scenarios affect remaining forecast and preserve actuals and targets', () => {
  const s = seed();
  const [base,up,down] = ['Base','Optimistic','Pessimistic'].map(scenario => rows(s,scenario)[0]);
  assert.equal(base.forecastConversions,1150);
  assert.equal(base.forecastRevenue,977500);
  assert.ok(up.forecastRevenue > base.forecastRevenue && base.forecastRevenue > down.forecastRevenue);
  assert.equal(up.conversions,900);
  assert.equal(down.target,base.target);
});

test('resource capacity and dependencies are enforced', () => {
  const s = apply(seed(),task);
  assert.equal(s.tasks.at(-1).status,'To do');
  assert.throws(() => apply(s,{type:'completeTask',id:'T20'}),/predecessor first/);
  assert.throws(() => apply(s,{...task,hours:39}),/enough capacity/);
  assert.throws(() => apply(s,{...task,due:'2027-02-30'}),/valid due date/);
  assert.throws(() => apply(s,{...task,dependency:'T1'}),/belong to the campaign/);
  assert.equal(apply(apply(s,{type:'completeTask',id:'T3'}),{type:'completeTask',id:'T20'}).tasks.at(-1).status,'Done');
});

test('creative rejection, new draft version, and publication snapshot controls', () => {
  let s = seed();
  assert.throws(() => apply(s,{type:'pageStatus',status:'Published'}),/approved before/);
  s = apply(s,{type:'assetStatus',id:'social-card',status:'Rejected',feedback:'Revise pack crop.'});
  s = apply(s,{type:'reviseAsset',id:'social-card',file:'hero.webp',tags:'hero, launch, hero',note:'New crop'});
  assert.equal(s.assets[1].tags,'hero, launch');
  const page = { type:'savePage',headline:'A new routine',body:'Product description',cta:'Explore',asset:'social-card' };
  s = apply(apply(s,page),{type:'pageStatus',status:'Review'});
  assert.throws(() => apply(s,{type:'pageStatus',status:'Approved'}),/current approved asset/);
  s = apply(s,{type:'assetStatus',id:'social-card',status:'Review'});
  s = apply(s,{type:'assetStatus',id:'social-card',status:'Approved',feedback:'Crop confirmed.'});
  s = apply(s,{type:'pageStatus',status:'Approved'});
  const revised = apply(s,{type:'reviseAsset',id:'social-card',file:'detail.webp',tags:'hero',note:'Another crop'});
  assert.throws(() => apply(revised,{type:'pageStatus',status:'Published'}),/current approved asset/);
  s = apply(s,{type:'pageStatus',status:'Published'});
  s = apply(s,{...page,headline:'Next draft'});
  assert.equal(s.page.published.headline,'A new routine');
  assert.equal(s.page.published.file,'hero.webp');
  assert.equal(s.page.published.version,2);
});

test('actuals reject overspending, impossible funnel, and invalid numbers', () => {
  const s = seed();
  assert.throws(() => apply(s,{...actual,spend:1000001}),/exceeds/);
  assert.throws(() => apply(s,{...actual,clicks:100}),/funnel/);
  assert.throws(() => apply(s,{...actual,revenue:-1}),/whole number/);
  const m = kpis(rows(apply(s,actual)).filter(row => row.id === 'H2'));
  assert.equal(m.cpa,250);
  assert.equal(m.roas,3.6);
  assert.ok(Math.abs(m.roi - 0.98) < 1e-12);
  assert.equal(m.ctr,1/30);
  assert.equal(m.cvr,0.08);
});

test('transfer preserves approved total and updates both rows and forecast', () => {
  const s = seed();
  const p = apply(s,transfer);
  assert.deepEqual(rows(p),rows(s));
  const a = apply(p,{type:'decideTransfer',id:'X20',decision:'Approved'});
  assert.equal(budget(a),budget(s));
  assert.equal(rows(a).find(r => r.id === 'S2').amount,700000);
  assert.equal(rows(a).find(r => r.id === 'H2').amount,1200000);
  assert.equal(sum(rows(a),'forecastRevenue') - sum(rows(s),'forecastRevenue'),220550);
  assert.equal(kpis(rows(a)).spend,kpis(rows(s)).spend);
  assert.throws(() => apply(a,{type:'decideTransfer',id:'X20',decision:'Approved'}),/pending transfers/);
});

test('transfer cannot cross periods or underfund actuals and is rechecked on approval', () => {
  let s = seed();
  assert.throws(() => apply(s,{...transfer,to:'H0'}),/same month/);
  assert.throws(() => apply(s,{...transfer,from:'S0',to:'H0'}),/actual spend/);
  s = apply(s,transfer);
  s = apply(s,{...actual,id:'S2',spend:800000});
  assert.throws(() => apply(s,{type:'decideTransfer',id:'X20',decision:'Approved'}),/actual spend/);
  assert.equal(s.transfers[0].status,'Review');
  assert.equal(apply(s,{type:'decideTransfer',id:'X20',decision:'Rejected'}).transfers[0].status,'Rejected');
});

test('full transfer cannot leave existing tasks without funding, including completed tasks', () => {
  const s = seed();
  const full = { ...transfer, from:'H2', to:'S2', amount:1000000 };
  assert.throws(() => apply(s,full),/leave campaign tasks unfunded/);
  const done = apply(s,{type:'completeTask',id:'T3'});
  assert.throws(() => apply(done,full),/leave campaign tasks unfunded/);
  const partial = apply(s,{...full,amount:999999});
  const approved = apply(partial,{type:'decideTransfer',id:'X20',decision:'Approved'});
  assert.equal(approved.lines.find(line => line.id === 'H2').amount,1);
});

test('transfer approval rechecks intervening task assignment in the source month', () => {
  const full = { ...transfer, amount:900000 };
  const pending = apply(seed(),full);
  const withTask = apply(pending,{...task, campaign:'social', dependency:''});
  assert.throws(() => apply(withTask,{type:'decideTransfer',id:'X20',decision:'Approved'}),/leave campaign tasks unfunded/);
  assert.equal(withTask.transfers.at(-1).status,'Review');
  assert.equal(withTask.lines.find(line => line.id === 'S2').amount,900000);
  const withoutTask = apply(pending,{type:'decideTransfer',id:'X20',decision:'Approved'});
  assert.equal(withoutTask.lines.find(line => line.id === 'S2').amount,0);
  assert.throws(() => apply(withoutTask,{...task, campaign:'social', dependency:''}),/funded campaign month/);
});

test('first approval sets the baseline and repeated transfers preserve it separately from actual spend', () => {
  let s = apply(apply(apply(seed(),campaign),request),approve);
  assert.equal(s.lines.at(-1).baseline,300000);
  s = apply(s,actual);
  for (let i=0;i<2;i++) {
    s = apply(s,transfer);
    s = apply(s,{type:'decideTransfer',id:s.transfers.at(-1).id,decision:'Approved'});
  }
  const m = kpis(rows(s).filter(line => line.id === 'H2'));
  assert.deepEqual([m.baseline,m.planned,m.spend],[1000000,1400000,100000]);
  assert.deepEqual([m.revision,m.baselineVariance,m.variance],[400000,900000,1300000]);
});

test('v1 migration reverses approved transfers only and preserves assets, snapshot and task recovery', () => {
  const prior = seed();
  prior.version = 1;
  for (const line of prior.lines) delete line.baseline;
  for (const asset of prior.assets) {
    for (const version of asset.versions) delete version.campaign;
  }
  prior.lines.find(line => line.id === 'H2').amount = 0;
  prior.lines.find(line => line.id === 'S2').amount = 1900000;
  prior.transfers.push({id:'X17',from:'H2',to:'S2',amount:1000000,status:'Approved'});
  prior.transfers.push({id:'X18',from:'S2',to:'H2',amount:100000,status:'Review'});
  prior.transfers.push({id:'X19',from:'S2',to:'H2',amount:100000,status:'Rejected'});
  prior.page.published = { asset:'social-card',version:1,file:'social.webp' };
  const migrated = restore(prior);
  assert.equal(migrated.version,2);
  assert.deepEqual(migrated.lines.filter(l => ['S2','H2'].includes(l.id)).map(l => [l.amount,l.baseline]), [[1900000,900000],[0,1000000]]);
  assert.equal(migrated.page.published.campaign,'social');
  assert.equal(migrated.page.published.file,'social.webp');
  assert.equal(prior.version,1);
  assert.throws(() => apply(migrated,{type:'completeTask',id:'T3'}),/Restore a positive allocation/);
  const restored = apply(migrated,{type:'decideTransfer',id:'X18',decision:'Approved'});
  assert.equal(apply(restored,{type:'completeTask',id:'T3'}).tasks.at(-1).status,'Done');
});

test('campaign lineage is pinned to the saved asset version and the published snapshot', () => {
  let s = apply(apply(apply(seed(),{type:'pageStatus',status:'Review'}),{type:'pageStatus',status:'Approved'}),{type:'pageStatus',status:'Published'});
  const revision = {type:'reviseAsset',id:'hero',file:'hero.webp',tags:'hero',note:'Adapt to creator channel',campaign:'creator'};
  assert.throws(() => apply(s,{...revision,campaign:'missing'}),/Creative campaign/);
  s = apply(s,revision);
  s = apply(s,{type:'savePage',headline:'Next draft',body:'Product detail',cta:'Explore',asset:'hero'});
  assert.equal(s.page.campaign,'creator');
  assert.equal(s.page.version,2);
  assert.equal(s.page.published.campaign,'search');
  assert.equal(s.page.published.version,1);
  assert.equal(s.assets[0].versions[0].campaign,'search');
});
