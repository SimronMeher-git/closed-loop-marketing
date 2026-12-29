import sys,unittest,math
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
import diagnostics as d
from data_quality import DataQualityError,validate_rows
from public_benchmark import analyse
from segment_extension import make
from cohort_economics import project
from campaign_blueprints import blueprint,ACCOUNT
from product_strategy import decide
from response_calibration import fit_fixture,TRAIN,HOLDOUT
from remediation_plans import gate_specs
from optimise import generate,run_case,response
class RemediationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs=d.observations();cls.ac={x['account_id']:x for x in d.read('advertisers.csv')};cls.cs={x['campaign_id']:x for x in d.read('campaigns.csv')};cls.plans={x['account_id']:x for x in d.read('quarterly_baseline_and_targets.csv')}
        cls.findings=d.row_findings(cls.rs,cls.cs,cls.ac);cls.decisions=decide(cls.rs,cls.ac,cls.cs,cls.findings);cls.cases=generate();cls.seg=make(cls.rs)
        cls.cal={x['campaign_id']:x for x in fit_fixture([s for c in cls.cases if c['mode']=='readiness' for s in c['specs']])}
    def test_duplicate_rejected(self):
        with self.assertRaises(DataQualityError):d.aggregate(self.rs+[self.rs[0]])
        with self.assertRaises(DataQualityError):d.sql_metrics(self.rs+[self.rs[0]])
    def test_negative_rejected(self):
        with self.assertRaises(DataQualityError):d.aggregate([dict(self.rs[0],spend_inr=-100)])
    def test_nan_inf_rejected(self):
        for v in [float('nan'),float('inf')]:
            with self.assertRaises(DataQualityError):d.aggregate([dict(self.rs[0],spend_inr=v)])
    def test_missing_reference_rejected(self):
        with self.assertRaises(DataQualityError):d.row_findings([r for r in self.rs if r['week']>=6],self.cs,self.ac)
    def test_missing_recent_rejected(self):
        with self.assertRaises(DataQualityError):d.campaign_review([r for r in self.rs if r['week']<=12],self.cs,self.ac)
    def test_full_grid_rejected(self):
        with self.assertRaises(DataQualityError):validate_rows(self.rs[:-1],full=True,campaigns=self.cs,accounts=self.ac)
    def test_bad_revenue_rejected(self):
        with self.assertRaises(DataQualityError):validate_rows([dict(self.rs[0],verified_gross_value_inr=1)],campaigns=self.cs,accounts=self.ac)
    def test_bad_foreign_key_rejected(self):
        with self.assertRaises(DataQualityError):validate_rows([dict(self.rs[0],account_id='UNKNOWN')],campaigns=self.cs,accounts=self.ac)
    def test_invalid_funnel_rejected(self):
        with self.assertRaises(DataQualityError):validate_rows([dict(self.rs[0],clicks=0)])
    def test_invalid_date_rejected(self):
        with self.assertRaises(DataQualityError):validate_rows([dict(self.rs[0],week_start='2020-01-01')])
    def test_auction_reconciliation_rejected(self):
        with self.assertRaises(DataQualityError):validate_rows([dict(self.rs[0],eligible_impressions=1)])
    def test_mobile_stage_location_is_hypothesis(self):
        fs=[r for r in self.findings if r['rule']=='mobile_funnel'];self.assertTrue(fs)
        self.assertTrue(all(r['evidence_status'].endswith('unconfirmed') and r['suspected_stage'] in ('pre-intent','post-intent','mixed or unresolved') for r in fs))
    def test_new_tracking_overreport_hypothesis(self):
        # Counterexample to original underreport-only generator: platform overreports.
        row=next(r for r in self.rs if r['campaign_id']=='A03-C01' and r['week']==11)
        new=dict(row,ads_reported_conversions=round(row['verified_outcomes']*1.35));new['ads_reported_value_inr']=new['ads_reported_conversions']*float(self.ac['A03']['order_value'])
        test=[new if r is row else r for r in self.rs]
        out=d.row_findings(test,self.cs,self.ac)
        self.assertTrue(any(r['campaign_id']==row['campaign_id'] and r['week']==11 and r['device']==row['device'] and r['rule']=='tracking_gap' and r['signals']['relative_gap']>0 for r in out))
    def test_segment_reconciliation(self):
        groups=defaultdict(list)
        for r in self.seg:groups[(r['campaign_id'],r['week'],r['device'])].append(r)
        self.assertEqual(len(self.seg),4*len(self.rs))
        for r in self.rs:
            g=groups[(r['campaign_id'],r['week'],r['device'])]
            self.assertEqual(len(g),4)
            for k in ('spend_inr','impressions','clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers'):self.assertEqual(sum(z[k] for z in g),r[k])
            self.assertEqual(sum(z['gross_value_inr'] for z in g),r['verified_gross_value_inr'])
            for z in g:
                f=[z[k] for k in ('impressions','clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers')]
                self.assertEqual(f,sorted(f,reverse=True))
    def test_segment_deterministic(self):self.assertEqual(self.seg,make(self.rs))
    def test_public_aggregate_arithmetic(self):
        x=analyse(2096937,80105,11882655,576824)
        self.assertAlmostEqual(x['relative_visit_lift'],.27073675539019615)
        self.assertGreater(x['naive_unpooled_95_ci'][0],0)
    def test_public_invalid_counts(self):
        with self.assertRaises(ValueError):analyse(1,2,10,1)
    def test_payback_ltv(self):
        for a in self.ac.values():
            x=project(a,1000);self.assertAlmostEqual(x['base']['contribution_ltv'],float(a['ltv_12m_contribution']))
            self.assertLess(x['downside']['contribution_ltv'],x['base']['contribution_ltv'])
            self.assertGreater(x['upside']['contribution_ltv'],x['base']['contribution_ltv'])
    def test_no_payback(self):self.assertIsNone(project(self.ac['A01'],1e9)['base']['payback_month'])
    def test_blueprint_complete(self):
        dd={(x['account_id'],x['product']):x for x in self.decisions}
        for c in self.cs.values():
            b=blueprint(c,ACCOUNT[c['account_id']],dd[c['account_id'],c['product']])
            for k in ['structure','bidding','controls','primary_conversion','secondary_events','landing','geo','cadence','guardrail','sources']:self.assertTrue(b[k])
            self.assertFalse(b['planned_spend_authorized'])
    def test_calibration_disjoint(self):self.assertFalse(set(TRAIN)&set(HOLDOUT))
    def test_calibration_holdout(self):
        self.assertEqual(len(self.cal),23)
        self.assertLess(sum(x['holdout_mape'] for x in self.cal.values())/23,.05)
        self.assertTrue(all(not x['real_experiment'] for x in self.cal.values()))
    def test_unverified_gate_freezes_expansion(self):
        for aid in self.ac:
            c=next(c for c in self.cases if c['account_id']==aid and c['mode']=='readiness')
            p=next(c for c in self.cases if c['account_id']==aid and c['mode']=='post_remediation')
            specs,g=gate_specs(c['specs'],p['specs'],self.cal,'unverified')
            self.assertTrue(all(s['max_spend']<=s['baseline_spend'] and s['remediation_cost_inr']==0 for s in specs))
            self.assertTrue(all(x['actual_status']=='UNVERIFIED' and not x['spend_authorized'] for x in g))
    def test_cost_reduces_profit_not_attributed_revenue(self):
        s=self.cases[0]['specs'][0];a=response(s,s['baseline_spend']);b=response(dict(s,remediation_cost_inr=100000),s['baseline_spend'])
        self.assertEqual(a['attributed_net_revenue'],b['attributed_net_revenue'])
        self.assertAlmostEqual(a['hypothetical_incremental_contribution']-b['hypothetical_incremental_contribution'],100000)
    def test_tracking_cost_once_and_no_display_expansion(self):
        c=next(c for c in self.cases if c['account_id']=='A03' and c['mode']=='readiness');p=next(c for c in self.cases if c['account_id']=='A03' and c['mode']=='post_remediation')
        ss,g=gate_specs(c['specs'],p['specs'],self.cal,'hypothetical_repair_pilot')
        self.assertEqual(sum(bool(x.get('allocated_tracking_repair')) for x in ss),1)
        self.assertTrue(all(x['min_spend']==x['max_spend'] for x in ss if x['product']=='Display'))
        self.assertTrue(all(x['actual_status']=='UNVERIFIED' for x in g))
    def test_selective_gate_and_account_dependency(self):
        c=next(c for c in self.cases if c['account_id']=='A03' and c['mode']=='readiness');p=next(c for c in self.cases if c['account_id']=='A03' and c['mode']=='post_remediation')
        selected=[s['campaign_id'] for s in p['specs'] if 'tracking_gap' not in s['issues'] and s['product']!='Display'][:1]
        ss,g=gate_specs(c['specs'],p['specs'],self.cal,'hypothetical_repair_pilot',selected)
        self.assertTrue(all(z['assumed_cost_inr']==0 for z in g))
        self.assertTrue(all(s['max_spend']<=s['baseline_spend'] for s in ss))
        c=next(c for c in self.cases if c['account_id']=='A01' and c['mode']=='readiness');p=next(c for c in self.cases if c['account_id']=='A01' and c['mode']=='post_remediation')
        selected=[p['specs'][0]['campaign_id']]
        ss,g=gate_specs(c['specs'],p['specs'],self.cal,'hypothetical_repair_pilot',selected)
        self.assertTrue(all(z['assumed_cost_inr']==0 and all(k['status']=='UNVERIFIED' for k in z['required_gates']) for z in g if z['campaign_id'] not in selected))
if __name__=='__main__':unittest.main(verbosity=2)
