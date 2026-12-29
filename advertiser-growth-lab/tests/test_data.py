import csv, hashlib, io, math, subprocess, sys, unittest
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(name):
    with (ROOT/'data'/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def n(r,k):return float(r[k])
class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a={r['account_id']:r for r in read('advertisers.csv')}
        cls.c={r['campaign_id']:r for r in read('campaigns.csv')}
        cls.r=read('campaign_week_device.csv');cls.w=read('account_week.csv');cls.q=read('quarterly_baseline_and_targets.csv');cls.t=read('injected_conditions.csv')
    def test_account_coverage(self):self.assertEqual(len(self.a),4)
    def test_campaign_coverage(self):self.assertEqual(len(self.c),23)
    def test_grain(self):
        self.assertEqual(len(self.r),598)
        self.assertEqual(len({(r['campaign_id'],r['week'],r['device']) for r in self.r}),598)
        self.assertTrue(all(x==26 for x in Counter(r['campaign_id'] for r in self.r).values()))
    def test_foreign_keys(self):
        for r in self.r:self.assertEqual(self.c[r['campaign_id']]['account_id'],r['account_id'])
    def test_account_week_grain(self):
        self.assertEqual(len(self.w),52)
        self.assertEqual(len({(r['account_id'],r['week']) for r in self.w}),52)
    def test_funnel(self):
        for r in self.r:
            v=[n(r,k) for k in ['impressions','clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers']]
            self.assertEqual(v,sorted(v,reverse=True));self.assertGreaterEqual(v[-1],0)
    def test_nonnegative_money(self):
        for r in self.r:
            for k,v in r.items():
                if k.endswith('_inr'):self.assertGreaterEqual(float(v),0)
    def test_gross_value(self):
        for r in self.r:self.assertEqual(n(r,'verified_gross_value_inr'),n(r,'verified_outcomes')*n(self.a[r['account_id']],'order_value'))
    def test_net_revenue(self):
        for r in self.r:self.assertAlmostEqual(n(r,'verified_attributed_net_revenue_inr'),n(r,'verified_gross_value_inr')*n(self.a[r['account_id']],'revenue_share'),places=2)
    def test_contribution(self):
        for r in self.r:self.assertAlmostEqual(n(r,'verified_attributed_contribution_pre_ads_inr'),n(r,'verified_attributed_net_revenue_inr')*n(self.a[r['account_id']],'variable_margin'),places=2)
    def test_tracking_value(self):
        for r in self.r:self.assertEqual(n(r,'ads_reported_value_inr'),n(r,'ads_reported_conversions')*n(self.a[r['account_id']],'order_value'))
    def test_injected_tracking_discrepancy(self):
        for r in self.r:
            expected= self.c[r['campaign_id']]['campaign']=='PMax' and r['account_id']=='A03' and int(r['week'])>=8
            self.assertEqual(n(r,'ads_reported_conversions')!=n(r,'verified_outcomes'),expected)
    def test_auction_metrics_scope(self):
        for r in self.r:
            applicable=self.c[r['campaign_id']]['product'] in ('Search','Shopping')
            for k in ['eligible_impressions','lost_budget_impressions','lost_rank_impressions']:self.assertEqual(bool(r[k]),applicable)
            if applicable:
                self.assertEqual(n(r,'eligible_impressions'),sum(n(r,k) for k in ['impressions','lost_budget_impressions','lost_rank_impressions']))
    def test_feed_scope(self):
        for r in self.r:self.assertEqual(bool(r['feed_approval_rate']),self.c[r['campaign_id']]['product']=='Shopping')
    def test_frequency_scope(self):
        for r in self.r:self.assertEqual(bool(r['frequency']),self.c[r['campaign_id']]['product'] in ('YouTube','Demand Gen','Display'))
    def test_account_week_reconciliation(self):
        for w in self.w:
            rs=[r for r in self.r if (r['account_id'],r['week'])==(w['account_id'],w['week'])]
            for k in ['spend_inr','verified_attributed_net_revenue_inr']:
                self.assertAlmostEqual(sum(n(r,k) for r in rs),n(w,'ads_spend_inr' if k=='spend_inr' else k),places=2)
            self.assertAlmostEqual(n(w,'total_business_net_revenue_inr'),n(w,'verified_attributed_net_revenue_inr')+n(w,'other_net_revenue_inr'),places=2)
    def test_quarter_reconciliation(self):
        for q in self.q:
            rs=[r for r in self.r if r['account_id']==q['account_id']]
            sums={k:sum(n(r,k) for r in rs) for k in ['spend_inr','verified_outcomes','verified_new_customers','verified_attributed_net_revenue_inr','verified_gross_value_inr','verified_attributed_contribution_pre_ads_inr']}
            spend=sums['spend_inr']
            mapping={'historical_ad_spend_inr':spend,'historical_verified_outcomes':sums['verified_outcomes'],'historical_new_customers':sums['verified_new_customers'],'historical_attributed_net_revenue_inr':sums['verified_attributed_net_revenue_inr'],'historical_gross_value_inr':sums['verified_gross_value_inr'],'historical_attributed_contribution_after_ads_inr':sums['verified_attributed_contribution_pre_ads_inr']-spend,'historical_total_business_net_revenue_inr':sum(n(w,'total_business_net_revenue_inr') for w in self.w if w['account_id']==q['account_id'])}
            for k,v in mapping.items():self.assertAlmostEqual(n(q,k),v,places=2)
            self.assertEqual(n(q,'historical_cac'),round(spend/sums['verified_new_customers'],2))
            self.assertEqual(n(q,'historical_cpa'),round(spend/sums['verified_outcomes'],2))
            self.assertEqual(n(q,'historical_net_roas'),round(sums['verified_attributed_net_revenue_inr']/spend,4))
            self.assertEqual(n(q,'historical_gross_roas'),round(sums['verified_gross_value_inr']/spend,4))
    def test_target_bounds(self):
        for q in self.q:
            self.assertLessEqual(n(q,'next_q_ads_revenue_target_inr'),n(q,'next_q_budget_ceiling_inr'))
            self.assertGreater(n(q,'next_q_new_customer_target'),n(q,'historical_new_customers'))
    def test_ltv(self):
        for a in self.a.values():self.assertAlmostEqual(n(a,'ltv_12m_contribution'),n(a,'ltv_12m_revenue')*n(a,'variable_margin'),places=2)
    def test_diagnostic_truth_references(self):
        keys={(r['campaign_id'],r['week'],r['device']) for r in self.r}
        self.assertEqual(len(self.t),160)
        self.assertTrue(all((r['campaign_id'],r['week'],r['device']) in keys for r in self.t))
    def test_subscription_new_customer_semantics(self):
        for r in self.r:
            if r['account_id']=='A04':self.assertEqual(n(r,'verified_new_customers'),n(r,'verified_outcomes'))
    def test_reproducible_generation(self):
        def hashes():return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'data').glob('*.csv')}
        before=hashes();subprocess.run([sys.executable,str(ROOT/'analytics/generate_data.py')],check=True,capture_output=True);self.assertEqual(before,hashes())
if __name__=='__main__':unittest.main(verbosity=2)
