import json,sys,hashlib,math,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
from diagnostics import ROOT,RESULTS
from optimise import response,sum_metrics
class AppSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'app/data.json').read_text())
        cls.presets=cls.d['optimizer_presets']
    def test_snapshot_scope(self):
        d=self.d
        self.assertTrue(d['simulation'])
        self.assertEqual(d['schema_version'],1)
        self.assertEqual(len(d['registry']),4)
        self.assertEqual(len(d['qbr']['accounts']),4)
    def test_source_hashes_and_values(self):
        for name,sha in self.d['source_sha256'].items():
            p=RESULTS/(name+'.json')
            if name in self.d:
                self.assertEqual(self.d[name],json.loads(p.read_text()))
            self.assertEqual(sha,hashlib.sha256(p.read_bytes()).hexdigest())
    def test_36_cases(self):
        self.assertEqual(set(self.presets),{'0.8','0.9','1.0'})
        for cases in self.presets.values():
            self.assertEqual(len(cases),12)
            self.assertEqual(len({(c['account_id'],c['mode']) for c in cases}),12)
    def test_full_budget_results_unchanged(self):
        self.assertEqual(self.presets['1.0'],json.loads((RESULTS/'cost_adjusted_plans.json').read_text()))
    def test_cap_reconciliation(self):
        for cap,cs in self.presets.items():
            for c in cs:
                full=next(x for x in self.presets['1.0'] if x['account_id']==c['account_id'] and x['mode']==c['mode'])
                self.assertAlmostEqual(c['strict']['budget'],float(cap)*full['strict']['budget'],places=2)
    def test_gates_never_actual_pass(self):
        for cs in self.presets.values():
            for c in cs:
                self.assertFalse(c['spend_authorized'])
                for g in c['gates']:
                    self.assertEqual(g['actual_status'],'UNVERIFIED')
                    self.assertFalse(g['spend_authorized'])
    def plans(self):
        for cs in self.presets.values():
            for c in cs:
                for p in (c['strict'],c['alternative'],c['attributed_only_sensitivity']['strict'],c['attributed_only_sensitivity']['alternative']):
                    if p and p['status']=='OPTIMAL_GRID':
                        yield c,p
    def test_feasible_allocations_bounds(self):
        self.assertGreater(len(list(self.plans())),0)
        for c,p in self.plans():
            self.assertLessEqual(sum(p['allocation'].values()),p['budget']+.1)
            for s in c['specs']:
                self.assertGreaterEqual(p['allocation'][s['campaign_id']],s['min_spend'])
                self.assertLessEqual(p['allocation'][s['campaign_id']],s['max_spend'])
            self.assertFalse(p['spend_authorized'])
    def test_recompute_every_feasible_scenario(self):
        for c,p in self.plans():
            for s,metrics in p['scenarios'].items():
                actual=sum_metrics(c['specs'],p['allocation'],s)
                for k,v in actual.items():
                    if v is None:self.assertIsNone(metrics[k])
                    else:self.assertAlmostEqual(v,metrics[k],places=5)
    def test_incremental_guardrail(self):
        for c,p in self.plans():
            if p['guardrail']=='incremental':
                self.assertGreaterEqual(p['scenarios']['conservative']['hypothetical_incremental_contribution'],-.1)
    def test_device_windows_reconcile(self):
        for a in self.d['measurement']['accounts']:
            for key,window in [('full','full_quarter'),('reference','reference'),('recent','recent')]:
                for metric,v in a[window]['counts'].items():
                    self.assertEqual(v,sum(x[key]['counts'][metric] for x in a['device']))
    def test_no_executed_or_approved(self):
        self.assertEqual(self.d['experiments']['actual_experiments_executed'],0)
        self.assertFalse(self.d['qbr']['proposed_spend_authorized'])
        self.assertTrue(all(not r['spend_authorized'] for r in self.d['advisor']['recommendations']))
    def test_all_account_join_keys(self):
        ids=set(self.d['registry'])
        for name,rows in [('measurement',self.d['measurement']['accounts']),('growth',self.d['account_growth']['accounts']),('advisor',self.d['advisor']['accounts']),('QBR',self.d['qbr']['accounts'])]:
            self.assertEqual(ids,{r['account_id'] for r in rows},name)
