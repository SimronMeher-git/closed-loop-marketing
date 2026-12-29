import sys,unittest,math,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
import account_growth as g
from diagnostics import observations,read
class AccountGrowthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj=g.run();cls.ac=cls.obj['accounts'];cls.p=cls.obj['portfolio'];cls.rows=observations();cls.weeks=read('account_week.csv');cls.plans={x['account_id']:x for x in read('quarterly_baseline_and_targets.csv')}
    def test_four_accounts(self):self.assertEqual(len(self.ac),4)
    def test_week_reconciliation(self):self.assertEqual(len(g.reconcile_weekly(self.rows,self.weeks,self.plans)),52)
    def test_bad_week_rejected(self):
        w=copy.deepcopy(self.weeks);w[0]['ads_spend_inr']='1'
        with self.assertRaises(ValueError):g.reconcile_weekly(self.rows,w,self.plans)
    def test_missing_week_rejected(self):
        with self.assertRaises(ValueError):g.reconcile_weekly(self.rows,self.weeks[:-1],self.plans)
    def test_duplicate_week_rejected(self):
        with self.assertRaises(ValueError):g.reconcile_weekly(self.rows,self.weeks+[self.weeks[0]],self.plans)
    def test_bad_date_rejected(self):
        w=copy.deepcopy(self.weeks);w[0]['week_start']='2020-01-01'
        with self.assertRaises(ValueError):g.reconcile_weekly(self.rows,w,self.plans)
    def test_bad_other_revenue_rejected(self):
        w=copy.deepcopy(self.weeks);w[0]['other_net_revenue_inr']='1'
        with self.assertRaises(ValueError):g.reconcile_weekly(self.rows,w,self.plans)
    def test_quarterly_mismatch_rejected(self):
        p=copy.deepcopy(self.plans);p['A01']['historical_ad_spend_inr']='1'
        with self.assertRaises(ValueError):g.reconcile_weekly(self.rows,self.weeks,p)
    def test_bad_target_rejected(self):
        p=copy.deepcopy(self.plans);p['A01']['next_q_ads_revenue_target_inr']='1e99'
        with self.assertRaises(ValueError):g.reconcile_weekly(self.rows,self.weeks,p)
    def test_future_actual_unknown(self):
        for a in self.ac:
            for m in a['next_quarter']['actuals'].values():self.assertIsNone(m['actual']);self.assertIsNone(m['attainment'])
        self.assertTrue(all(v is None for v in self.p['actuals'].values()))
    def test_historical_reference_no_leakage(self):
        for a in self.ac:
            t=a['historical_tracker'];r=t['weekly']
            for k,v in t['reference_weekly'].items():
                self.assertAlmostEqual(v,sum(x['metrics'][k]['actual'] for x in r[:5])/5)
                self.assertTrue(all(x['metrics'][k]['target'] is None for x in r[:5]))
                self.assertTrue(all(x['metrics'][k]['target']==v for x in r[5:]))
                self.assertAlmostEqual(t['monitoring_8_week'][k]['gap'],sum(x['metrics'][k]['actual']-v for x in r[5:]))
    def test_forecast_spend_ceiling_and_bounds(self):
        for a in self.ac:
            q=a['next_quarter'];f=q['forecast'];self.assertLessEqual(f['upside']['spend'],q['budget_ceiling'])
            self.assertLessEqual(f['upside']['spend'],a['history']['ads_spend_inr'])
            for s in f:
                self.assertAlmostEqual(f[s]['spend'],sum(f[s]['allocation'].values()))
                self.assertFalse(f[s]['spend_authorized'])
    def test_scenario_ordering(self):
        for a in self.ac:
            for k in ('spend','new_customers','total_business_net_revenue'):
                f=a['next_quarter']['forecast'];self.assertLessEqual(f['downside'][k],f['base'][k]);self.assertLessEqual(f['base'][k],f['upside'][k])
    def test_scenario_revenue_reconciliation(self):
        for a in self.ac:
            for f in a['next_quarter']['forecast'].values():self.assertAlmostEqual(f['total_business_net_revenue'],f['attributed_net_revenue']+f['other_net_revenue_assumption'])
    def test_frozen_tracking_account(self):
        a=next(a for a in self.ac if a['account_id']=='A03')
        f=a['next_quarter']['forecast'];self.assertEqual(f['downside']['allocation'],f['upside']['allocation'])
        self.assertEqual(a['prioritisation']['rank'],1)
    def test_forecast_not_actual(self):
        for a in self.ac:
            for x in a['next_quarter']['forecast_vs_target'].values():
                for m in x.values():self.assertNotIn('actual',m);self.assertAlmostEqual(m['gap'],m['forecast']-m['target'])
    def test_sql_forecast_parity(self):
        for r in self.obj['sql_reconciliation']['forecast']:
            f=self.p['forecast'][r['scenario']]
            for k,v in [('media','ads_spend_inr'),('business_net','total_business_net_revenue_inr'),('customers','new_customers')]:self.assertAlmostEqual(r[k],f[v])
            self.assertAlmostEqual(r['media_gap'],f['ads_spend_inr']-self.p['targets']['ads_spend_inr'])
    def test_sql_pipeline_parity(self):
        s=self.obj['sql_reconciliation']['pipeline'][0];p=self.p['pipeline']
        for k,v in [('opportunities','count'),('gross_incremental_media','qualified_incremental_media_inr'),('weighted_incremental_media','weighted_incremental_media_inr'),('booked_revenue','booked_revenue_inr')]:self.assertEqual(s[k],p[v])
    def test_pipeline_unique_and_blocked(self):
        ops=[o for a in self.ac for o in a['opportunities']];self.assertEqual(len(ops),16);self.assertEqual(len({o['opportunity_id'] for o in ops}),16)
        self.assertTrue(all(o['weighted_incremental_media_inr']==0 and o['booked_revenue_inr']==0 and not o['spend_authorized'] for o in ops))
        self.assertTrue(all(o['stage']=='BLOCKED' for o in ops if o['type']=='incremental media'))
    def test_priority_permutation(self):self.assertEqual(sorted(a['prioritisation']['rank'] for a in self.ac),[1,2,3,4])
    def test_health_components(self):
        for a in self.ac:
            h=a['health'];self.assertEqual(sum(c['weight'] for c in h['components']),100);self.assertEqual(h['score'],sum(c['weight'] for c in h['components'] if c['passed']));self.assertEqual(h['relationship_health'],'UNASSESSED')
    def test_downside_not_safe(self):
        self.assertTrue(all(not a['next_quarter']['forecast']['downside']['guardrail_pass'] for a in self.ac))
    def test_annual_run_rate_not_forecast_claim(self):
        for a in self.ac:
            q=a['next_quarter'];r=q['rolling_four_quarter_run_rate']
            for k,v in q['targets'].items():self.assertEqual(r['targets'][k],v*4)
            self.assertIn('no seasonality',r['note'])
    def test_roadmap_and_stakeholders(self):
        for a in self.ac:
            self.assertEqual(len(a['roadmap_90_day']),3);self.assertEqual(len(a['stakeholders']['cadence']),4)
            self.assertTrue(all(r['owner'] and r['success'] and r['gate'] for r in a['roadmap_90_day']))
    def test_transitions_require_simulation(self):
        op=self.ac[0]['opportunities'][0]
        with self.assertRaises(ValueError):g.transition(op,'BLOCKED')
    def test_invalid_jump(self):
        with self.assertRaises(ValueError):g.transition(self.ac[0]['opportunities'][0],'WON',simulation=True)
    def test_qualification_requires_evidence(self):
        with self.assertRaises(ValueError):g.transition(self.ac[0]['opportunities'][0],'QUALIFIED',simulation=True)
    def test_sandbox_weighting_and_no_booking(self):
        op=dict(self.ac[0]['opportunities'][0],strict_feasible_hypothetical_incremental_media_inr=100000)
        for stage in ('QUALIFIED','PROPOSAL','PILOT_APPROVED','WON'):
            op=g.transition(op,stage,{k:True for k in g.REQUIRED[stage]},simulation=True)
            self.assertAlmostEqual(op['weighted_incremental_media_inr'],100000*g.PROB[stage]);self.assertEqual(op['booked_revenue_inr'],0);self.assertFalse(op['spend_authorized'])
    def test_blocked_stage_probability(self):
        op=g.transition(self.ac[0]['opportunities'][0],'BLOCKED',simulation=True)
        self.assertEqual(op['weighted_incremental_media_inr'],0);self.assertEqual(op['stage_probability'],0)
    def test_zero_target(self):self.assertIsNone(g.target_status(0,0)['attainment'])
    def test_nan_rejected(self):
        with self.assertRaises(ValueError):g.number(float('nan'))
    def test_pipeline_repair_bundle_not_incremental_media(self):
        for a in self.ac:
            r=a['opportunities'][0];self.assertGreater(r['assumed_remediation_cost_inr'],0);self.assertEqual(r['gross_incremental_media_inr'],0);self.assertIn('bundle',r['note'])
if __name__=='__main__':unittest.main(verbosity=2)
