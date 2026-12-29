import inspect,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
import diagnostics as d
from product_catalog import CATALOG
from product_strategy import decide,STATES,run
class ProductTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs=d.observations();cls.ac={r['account_id']:r for r in d.read('advertisers.csv')};cls.cs={r['campaign_id']:r for r in d.read('campaigns.csv')};cls.f=d.row_findings(cls.rs,cls.cs,cls.ac);cls.out=decide(cls.rs,cls.ac,cls.cs,cls.f);cls.by={(x['account_id'],x['product']):x for x in cls.out}
    def test_catalog_coverage(self):
        self.assertEqual(len(CATALOG),11)
        self.assertTrue({'Search','Shopping','Performance Max','YouTube','Demand Gen','Display','Remarketing','GA4 / conversion measurement','DV360','SA360','NCA lifecycle goal'}<=set(CATALOG))
    def test_decision_grain(self):self.assertEqual(len(self.by),44);self.assertEqual(len(self.out),44)
    def test_complete_explanations(self):
        for x in self.out:
            for k in ['stage','fit','problem','measurement','kpis','risks','gates','sources','reason','action','evidence','commercial_objective']:self.assertTrue(x[k],(x['product'],k))
    def test_official_sources_only(self):
        for x in self.out:
            self.assertTrue(all(s.startswith(('https://support.google.com/','https://marketingplatform.google.com/')) for s in x['sources']))
    def test_states(self):self.assertTrue(all(x['state'] in STATES for x in self.out))
    def test_no_spend_authorization(self):self.assertTrue(all(x['spend_authorized'] is False for x in self.out))
    def test_remarketing_hold(self):
        for aid in self.ac:
            x=self.by[aid,'Remarketing'];self.assertEqual(x['state'],'HOLD');self.assertIn('consent unverified',x['blockers'])
    def test_nca_gate(self):
        for aid in self.ac:self.assertEqual(self.by[aid,'NCA lifecycle goal']['state'],'HOLD')
    def test_nonretail_no_shopping(self):
        for aid in ['A03','A04']:self.assertEqual(self.by[aid,'Shopping']['state'],'NOT_FIT')
    def test_feed_precedes_shopping_scale(self):self.assertEqual(self.by['A02','Shopping']['state'],'FIX_FIRST')
    def test_feed_backed_pmax_link_uncertainty(self):self.assertEqual(self.by['A02','Performance Max']['state'],'HOLD')
    def test_tracking_ga4_fix(self):self.assertEqual(self.by['A03','GA4 / conversion measurement']['state'],'FIX_FIRST')
    def test_tracking_pmax_fix(self):self.assertEqual(self.by['A03','Performance Max']['state'],'FIX_FIRST')
    def test_tracking_account_scope(self):
        for x in self.out:
            if x['account_id']=='A03' and x['product'] not in ['GA4 / conversion measurement','DV360','SA360','Shopping']:self.assertIn('account measurement hold: reconcile conversion signals first',x['blockers'])
    def test_fatigue_creative_first(self):self.assertEqual(self.by['A04','YouTube']['state'],'FIX_FIRST')
    def test_mobile_funnel_first(self):self.assertEqual(self.by['A01','Search']['state'],'FIX_FIRST')
    def test_enterprise_tools_discovery(self):
        for aid in self.ac:
            for p in ['DV360','SA360']:self.assertEqual(self.by[aid,p]['state'],'DISCOVERY')
    def test_display_migration_gate(self):
        for aid in self.ac:
            x=self.by[aid,'Display'];self.assertEqual(x['state'],'HOLD');self.assertIn('migration',x['action'])
    def test_maintain_efficiency(self):
        for x in self.out:
            if x['state'] in ['MAINTAIN','CONDITIONAL_TEST']:
                m=x['evidence']['product_metrics'];e=x['evidence'];self.assertLessEqual(m['cpa'],e['target_cpa']);self.assertLessEqual(m['cac'],e['target_cac']);self.assertGreaterEqual(m['net_roas'],e['target_net_roas']);self.assertGreater(m['contribution_after_ads'],0)
    def test_conditional_branch_counterfactual(self):
        # Synthetic counterfactual removes mobile issue and eases goals; no activated spend.
        ac={k:dict(v) for k,v in self.ac.items()}
        ac['A01'].update(target_cpa='10000',target_cac='10000',target_net_roas='0.1')
        flags=[x for x in self.f if not(x['account_id']=='A01' and x['rule']=='mobile_funnel')]
        x=next(x for x in decide(self.rs,ac,self.cs,flags) if x['account_id']=='A01' and x['product']=='Search')
        self.assertEqual(x['state'],'CONDITIONAL_TEST');self.assertFalse(x['spend_authorized'])
    def test_evidence_aggregate(self):
        x=self.by['A02','Shopping'];rs=[r for r in self.rs if r['account_id']=='A02' and r['week']>=10 and self.cs[r['campaign_id']]['product']=='Shopping']
        self.assertEqual(x['evidence']['product_metrics']['spend'],sum(r['spend_inr'] for r in rs))
        self.assertAlmostEqual(x['evidence']['product_metrics']['net_roas'],d.aggregate(rs)['net_roas'])
    def test_no_injected_labels(self):
        import product_strategy
        self.assertNotIn('injected_conditions',inspect.getsource(product_strategy))
        self.assertNotIn('evaluate_diagnostics',inspect.getsource(product_strategy))
    def test_deterministic(self):self.assertEqual(self.out,decide(self.rs,self.ac,self.cs,self.f))
if __name__=='__main__':unittest.main(verbosity=2)
