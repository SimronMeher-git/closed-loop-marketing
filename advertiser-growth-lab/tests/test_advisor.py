import copy,hashlib,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
import advisor as a
import advisor_ledger as l
from diagnostics import observations,read,row_findings,campaign_review,ROOT,RESULTS
from product_strategy import decide
class AdvisorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot=a.run();cls.rs=cls.snapshot['recommendations'];cls.rows=observations();cls.ac={r['account_id']:r for r in read('advertisers.csv')};cls.cs={r['campaign_id']:r for r in read('campaigns.csv')}
        cls.f=row_findings(cls.rows,cls.cs,cls.ac);cls.rv=campaign_review(cls.rows,cls.cs,cls.ac);cls.d=decide(cls.rows,cls.ac,cls.cs,cls.f)
        cls.g=json.loads((RESULTS/'account_growth.json').read_text());cls.m=json.loads((RESULTS/'measurement.json').read_text());cls.x=json.loads((RESULTS/'experiments.json').read_text())
    def build(self,**kw):
        args=dict(rows=self.rows,accounts=self.ac,campaigns=self.cs,findings=self.f,reviews=self.rv,decisions=self.d,growth=self.g,measure=self.m,experiments=self.x);args.update(kw);return a.build(**args)
    def test_counts(self):self.assertEqual(len(self.rs),24);self.assertEqual(len(self.snapshot['accounts']),4)
    def test_unique_ids(self):self.assertEqual(len({r['recommendation_id'] for r in self.rs}),len(self.rs))
    def test_snapshot_hash(self):self.assertEqual(l.validate_snapshot(self.snapshot),self.snapshot['snapshot_id'])
    def test_source_manifest(self):
        self.assertEqual(len(self.snapshot['source_manifest']),12)
        for s in self.snapshot['source_manifest']:
            p=ROOT/s['path'];self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),s['sha256']);self.assertEqual(p.stat().st_size,s['bytes'])
    def test_priority_tracking(self):self.assertEqual(self.rs[0]['recommendation_id'],'A03-TRACKING-GAP')
    def test_rank_monotone_tiers(self):
        self.assertEqual([r['tier'] for r in self.rs],sorted(r['tier'] for r in self.rs));self.assertEqual([r['portfolio_rank'] for r in self.rs],list(range(1,25)))
    def test_account_rank(self):
        for acc in self.snapshot['accounts']:
            rr=[r for r in self.rs if r['account_id']==acc['account_id']]
            self.assertEqual([r['account_rank'] for r in rr],list(range(1,len(rr)+1)))
            self.assertEqual(acc['top_actions'],[r['recommendation_id'] for r in rr[:3]])
    def test_no_money_authorized(self):
        self.assertTrue(all(not r['spend_authorized'] and r['incremental_media_requested_inr']==0 and r['status']=='PROPOSED' for r in self.rs))
        self.assertTrue(all(x['decision']=='HOLD_INCREMENTAL_MEDIA' for x in self.snapshot['accounts']))
    def test_no_exposure_summing(self):self.assertTrue(all(not r['commercial_exposure']['is_additive'] for r in self.rs))
    def test_evidence_refs(self):
        for r in self.rs:
            self.assertTrue(r['evidence'])
            for e in r['evidence']:self.assertTrue((ROOT/e['file']).exists() and e['metric'])
    def test_repair_evidence_counts(self):
        for r in self.rs:
            if r['kind']=='REPAIR':
                e=r['evidence'][0];selector=e['selector'];count=sum(f['account_id']==r['account_id'] and f['rule']==selector['rule'] and f['week']>=10 for f in self.f)
                self.assertEqual(count,e['value'])
    def test_product_guardrails(self):
        dmap={(x['account_id'],x['product']):x for x in self.d}
        for r in self.rs:
            if r['product']:self.assertEqual(r['product_readiness'],dmap[r['account_id'],r['product']]['state']);self.assertTrue(r['product_sources'])
    def test_campaign_scope(self):
        for r in self.rs:self.assertTrue(all(self.cs[c]['account_id']==r['account_id'] for c in r['campaign_ids']))
    def test_expected_outcomes_not_forecasts(self):
        for r in self.rs:self.assertTrue(r['expected_outcome']['criterion']);self.assertIsNone(r['expected_outcome']['forecast']);self.assertEqual(r['experiment_status'],'PROPOSED_NOT_EXECUTED')
    def test_numeric_repair_acceptance(self):
        for r in self.rs:
            if r['kind']=='REPAIR':
                k=r['expected_outcome']['numeric_acceptance_target']
                self.assertIsNotNone(k['current']);self.assertIsNotNone(k['target'])
                self.assertIn(k['direction'],('at_least','at_most'))
                self.assertTrue(any(e['metric']=='computed_repair_kpi' and e['value']==k for e in r['evidence']))
    def test_dependencies(self):
        ids={r['recommendation_id']:r for r in self.rs}
        for r in self.rs:
            for dep in r['dependencies']:self.assertEqual(ids[dep]['account_id'],r['account_id'])
        for r in self.rs:
            if r['account_id']=='A03' and r['kind'] in ('REPAIR','PRODUCT_DISCOVERY','EXPERIMENT_DESIGN') and r['recommendation_id']!='A03-TRACKING-GAP':self.assertIn('A03-TRACKING-GAP',r['dependencies'])
    def test_no_fixture_claim(self):
        for r in self.rs:
            self.assertNotIn('PASS_SIMULATED',a.canonical(r))
            self.assertTrue(all(e['selector'] not in ('A01','A02','A03','A04') or e['file']!='results/experiments.json' for e in r['evidence']))
    def test_score_bounds(self):
        for r in self.rs:self.assertGreaterEqual(r['ranking']['score'],0);self.assertLessEqual(r['ranking']['score'],100)
    def test_pure_determinism(self):self.assertEqual(self.build(),self.build())
    def test_remove_signal_removes_repair(self):
        f=[x for x in self.f if not (x['account_id']=='A01' and x['rule']=='mobile_funnel')]
        p=self.build(findings=f)
        self.assertNotIn('A01-MOBILE-FUNNEL',{r['recommendation_id'] for r in p['recommendations']})
    def test_duplicate_decision_rejected(self):
        with self.assertRaises(ValueError):self.build(decisions=self.d+[self.d[0]])
    def test_missing_account_rejected(self):
        g=copy.deepcopy(self.g);g['accounts'].pop()
        with self.assertRaises(ValueError):self.build(growth=g)
    def test_cross_account_finding_rejected(self):
        f=copy.deepcopy(self.f);f[0]['account_id']='BAD'
        with self.assertRaises(ValueError):self.build(findings=f)
    def test_unauthorized_source_rejected(self):
        d=copy.deepcopy(self.d);d[0]['spend_authorized']=True
        with self.assertRaises(ValueError):self.build(decisions=d)
    def test_actual_execution_source_rejected(self):
        x=copy.deepcopy(self.x);x['actual_experiments_executed']=1
        with self.assertRaises(ValueError):self.build(experiments=x)
    def test_quota_gap_not_expansion(self):
        g=copy.deepcopy(self.g);g['accounts'][0]['next_quarter']['forecast_vs_target']['base']['ads_spend_inr']['gap']=-1e10
        obj=self.build(growth=g);self.assertEqual(obj['portfolio']['incremental_media_requested_inr'],0)
    def test_priority_score_formula(self):
        x=a.rank_score(dict(health=dict(score=50)),50,100,100,200)
        self.assertEqual(x['score'],50)
    def test_snapshot_deterministic(self):
        self.assertEqual(a.run()['snapshot_id'],self.snapshot['snapshot_id'])
class LedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.snapshot=json.loads((RESULTS/'advisor.json').read_text())
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'ledger.sqlite';self.db=l.connect(self.path);l.init(self.db,self.snapshot)
    def tearDown(self):self.db.close();self.tmp.cleanup()
    def tr(self,r,stage,revision=0,**kw):
        return l.transition(self.db,self.snapshot,r,stage,revision,kw.get('actor','Simulation reviewer'),kw.get('note','Reviewed synthetic evidence only; no actual client approvals.'),kw.get('simulation',True))
    def test_init_idempotent(self):l.init(self.db,self.snapshot);self.assertEqual(l.verify(self.db,self.snapshot)['recommendations'],24)
    def test_persistence(self):
        self.tr('A03-TRACKING-GAP','REVIEWED');self.db.close();self.db=l.connect(self.path)
        a=next(a for a in l.export(self.db,self.snapshot)['actions'] if a['recommendation_id']=='A03-TRACKING-GAP');self.assertEqual(a['status'],'REVIEWED');self.assertEqual(a['revision'],1)
    def test_actual_outcome_never_fabricated(self):
        ev=self.tr('A03-TRACKING-GAP','REVIEWED');self.assertIsNone(ev['actual_outcome']);self.assertFalse(ev['spend_authorized'])
    def test_spend_approval_invalid(self):
        with self.assertRaises(ValueError):self.tr('A03-TRACKING-GAP','APPROVED')
    def test_stale_revision(self):
        self.tr('A03-TRACKING-GAP','REVIEWED')
        with self.assertRaises(ValueError):self.tr('A03-TRACKING-GAP','PLAN_DRAFTED',0)
    def test_simulation_required(self):
        with self.assertRaises(ValueError):self.tr('A03-TRACKING-GAP','REVIEWED',simulation=False)
    def test_substantive_evidence_required(self):
        with self.assertRaises(ValueError):self.tr('A03-TRACKING-GAP','REVIEWED',note='ok')
    def test_unknown_id(self):
        with self.assertRaises(ValueError):self.tr('UNKNOWN','REVIEWED')
    def test_invalid_jump(self):
        with self.assertRaises(ValueError):self.tr('A03-TRACKING-GAP','SIMULATION_CHECKED')
    def test_dependency_blocks_plan(self):
        self.tr('A03-TARGETING-RISK','REVIEWED')
        with self.assertRaises(ValueError):self.tr('A03-TARGETING-RISK','PLAN_DRAFTED',1)
        self.tr('A03-TRACKING-GAP','REVIEWED')
        self.tr('A03-TARGETING-RISK','PLAN_DRAFTED',1)
        self.assertEqual(l.verify(self.db,self.snapshot)['events'],3)
    def test_dependencies_recheck(self):
        self.tr('A03-TRACKING-GAP','REVIEWED');self.tr('A03-TARGETING-RISK','REVIEWED');self.tr('A03-TARGETING-RISK','PLAN_DRAFTED',1)
        self.tr('A03-TRACKING-GAP','DEFERRED',1)
        with self.assertRaises(ValueError):self.tr('A03-TARGETING-RISK','SIMULATION_CHECKED',2)
    def test_valid_chain(self):
        for i,s in enumerate(('REVIEWED','PLAN_DRAFTED','SIMULATION_CHECKED')):self.tr('A03-TRACKING-GAP',s,i)
        self.assertEqual(l.verify(self.db,self.snapshot)['events'],3)
    def test_tamper_event(self):
        self.tr('A03-TRACKING-GAP','REVIEWED');self.db.execute("UPDATE action_event SET evidence_note='tampered'")
        with self.assertRaises(ValueError):l.verify(self.db,self.snapshot)
    def test_tamper_payload(self):
        self.db.execute("UPDATE recommendation SET payload='{}' WHERE id='A03-TRACKING-GAP'")
        with self.assertRaises(ValueError):l.verify(self.db,self.snapshot)
    def test_tamper_state(self):
        self.db.execute("UPDATE recommendation SET status='REVIEWED' WHERE id='A03-TRACKING-GAP'")
        with self.assertRaises(ValueError):l.verify(self.db,self.snapshot)
    def test_snapshot_conflict(self):
        x=copy.deepcopy(self.snapshot);x.pop('snapshot_id');x['engine']='changed';x['snapshot_id']=a.digest(x)
        with self.assertRaises(ValueError):l.init(self.db,x)
    def test_defer_reopen(self):
        self.tr('A03-TRACKING-GAP','DEFERRED');self.tr('A03-TRACKING-GAP','PROPOSED',1);self.assertEqual(l.verify(self.db,self.snapshot)['events'],2)
    def test_closed_terminal(self):
        self.tr('A03-TRACKING-GAP','CLOSED_NO_ACTION')
        with self.assertRaises(ValueError):self.tr('A03-TRACKING-GAP','PROPOSED',1)
    def test_db_constraint(self):
        import sqlite3
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute("UPDATE recommendation SET spend_authorized=1")
    def test_rollback_on_failure(self):
        with self.assertRaises(ValueError):self.tr('A03-TRACKING-GAP','PLAN_DRAFTED')
        self.assertEqual(l.verify(self.db,self.snapshot)['events'],0)
if __name__=='__main__':unittest.main(verbosity=2)
