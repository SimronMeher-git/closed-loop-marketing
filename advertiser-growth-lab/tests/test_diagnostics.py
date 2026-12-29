import inspect, math, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'analytics'))
import diagnostics as d
from evaluate_diagnostics import evaluate
class DiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=d.observations();cls.cs={r['campaign_id']:r for r in d.read('campaigns.csv')};cls.ac={r['account_id']:r for r in d.read('advertisers.csv')};cls.f=d.row_findings(cls.rows,cls.cs,cls.ac);cls.rev=d.campaign_review(cls.rows,cls.cs,cls.ac)
    def test_summary_coverage(self):self.assertEqual(len(d.aggregations(self.rows)),28)
    def test_sql_independent_parity(self):
        p={(r['level'],r['entity']):r for r in d.aggregations(self.rows)};s={(r['level'],r['entity']):r for r in d.sql_metrics(self.rows)}
        self.assertEqual(p.keys(),s.keys())
        for key in p:
            self.assertEqual(p[key].keys(),s[key].keys())
            for k,v in p[key].items():
                w=s[key][k]
                if isinstance(v,(int,float)):self.assertTrue(math.isclose(v,w,rel_tol=1e-11,abs_tol=1e-8),(key,k,v,w))
                else:self.assertEqual(v,w,(key,k))
    def test_known_metric_math(self):
        r={k:1 for k in d.FIELDS.values()};r.update(spend_inr=200,impressions=1000,clicks=100,landing_sessions=80,intent_events=40,verified_outcomes=20,verified_new_customers=10,ads_reported_conversions=18,ads_reported_value_inr=540,verified_gross_value_inr=600,verified_attributed_net_revenue_inr=400,verified_attributed_contribution_pre_ads_inr=300,eligible_impressions=2000,lost_budget_impressions=600,lost_rank_impressions=400)
        m=d.aggregate([r]);expected={'ctr':.1,'cpc':2,'cpm':200,'cvr':.2,'cpa':10,'cac':20,'reported_cpa':200/18,'reported_roas':2.7,'gross_roas':3,'net_roas':2,'contribution_after_ads':100,'impression_share':.5,'lost_budget_share':.3,'lost_rank_share':.2,'new_share':.5,'session_rate':.8,'intent_rate':.5,'intent_completion':.5,'tracking_gap':-.1}
        for k,v in expected.items():self.assertAlmostEqual(m[k],v)
    def test_empty_no_div_zero(self):
        m=d.aggregate([])
        for k in ['ctr','cpc','cpm','cvr','cpa','cac','net_roas','impression_share','tracking_gap']:self.assertIsNone(m[k])
        self.assertEqual(m['contribution_after_ads'],0)
    def test_zero_conversion_nonzero_spend(self):
        r=dict(self.rows[0]);r.update(verified_outcomes=0,verified_new_customers=0,ads_reported_conversions=0,verified_attributed_net_revenue_inr=0,verified_attributed_contribution_pre_ads_inr=0)
        m=d.aggregate([r]);self.assertIsNone(m['cpa']);self.assertIsNone(m['cac']);self.assertEqual(m['net_roas'],0);self.assertEqual(m['contribution_after_ads'],-r['spend_inr'])
    def test_weighted_ratio(self):
        a=dict(self.rows[0],spend_inr=100,clicks=10);b=dict(self.rows[1],spend_inr=100,clicks=2)
        self.assertAlmostEqual(d.aggregate([a,b])['cpc'],200/12)
    def test_unsupported_impression_share(self):
        r=[x for x in self.rows if self.cs[x['campaign_id']]['product']=='YouTube'];m=d.aggregate(r)
        self.assertIsNone(m['impression_share']);self.assertIsNone(m['lost_budget_share'])
    def test_auction_mixed_scope(self):
        r=d.aggregate(self.rows);self.assertAlmostEqual(r['impression_share']+r['lost_budget_share']+r['lost_rank_share'],1)
        self.assertLess(r['served_eligible'],r['impressions'])
    def test_marketplace_value_not_commission(self):
        m=d.aggregate([r for r in self.rows if r['account_id']=='A02']);self.assertAlmostEqual(m['net_roas'],m['gross_roas']*.25)
    def test_recent_window_normalized(self):
        for r in self.rev:
            self.assertAlmostEqual(r['trend_ratios']['outcomes'],r['recent']['outcomes']/4/(r['reference']['outcomes']/5))
    def test_reference_recovery_math(self):
        for r in self.rev:
            a=self.ac[r['account_id']];gap=round(max(0,r['reference']['cvr']*r['recent']['clicks']-r['recent']['outcomes']),2)
            self.assertAlmostEqual(r['reference_cvr_recovery_outcomes'],gap)
            self.assertAlmostEqual(r['reference_cvr_recovery_net_value_inr'],round(gap*float(a['order_value'])*float(a['revenue_share']),2))
    def test_all_findings_explainable(self):
        for f in self.f:
            for k in ['signals','hypothesis','evidence','action','success','priority']:self.assertTrue(f[k],(f['rule'],k))
    def test_no_truth_dependency(self):
        self.assertNotIn('injected_conditions',inspect.getsource(d))
        self.assertNotIn('evaluate_diagnostics',inspect.getsource(d))
    def test_prior_baseline_no_future_leakage(self):
        earlier=[r for r in self.rows if r['week']<=9];result=d.row_findings(earlier,self.cs,self.ac)
        self.assertEqual(result,[x for x in self.f if x['week']<=9])
    def test_diagnostic_fixture_score_floor(self):
        s=evaluate(self.f)['overall'];self.assertGreaterEqual(s['precision'],.90);self.assertGreaterEqual(s['recall'],.90)
    def test_all_eight_fault_classes_detected(self):
        ev=evaluate(self.f)
        self.assertEqual(len(ev['by_rule']),8)
        self.assertTrue(all(x['tp']>0 for x in ev['by_rule'].values()))
    def test_tracking_repair_not_budget_expansion(self):
        for f in self.f:
            if f['rule']=='tracking_gap':self.assertEqual(f['priority'],1);self.assertIn('prevent scaling',f['action'])
    def test_feed_repair_precedes_scaling(self):
        for f in self.f:
            if f['rule']=='feed_quality':self.assertEqual(f['priority'],1);self.assertIn('before raising',f['action'])
    def test_campaign_review_count(self):self.assertEqual(len(self.rev),23)
    def test_all_requested_situations(self):
        situations={v['situation'] for v in d.PLAYBOOK.values()}
        for s in ['Rising CPA','Declining ROAS','Falling conversion volume','Budget-limited campaigns','Conversion tracking discrepancies','Poor product-feed quality','Creative fatigue','Declining customer acquisition']:self.assertIn(s,situations)
    def test_deterministic(self):self.assertEqual(self.f,d.row_findings(self.rows,self.cs,self.ac))
    def test_no_infinite_or_nan_output(self):
        def walk(x):
            if isinstance(x,dict):
                for v in x.values():walk(v)
            elif isinstance(x,list):
                for v in x:walk(v)
            elif isinstance(x,float):self.assertTrue(math.isfinite(x))
        walk(d.aggregations(self.rows));walk(self.f);walk(self.rev)
if __name__=='__main__':unittest.main(verbosity=2)
