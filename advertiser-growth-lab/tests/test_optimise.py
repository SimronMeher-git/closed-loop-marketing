import itertools,math,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
from optimise import *
class OptimiseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=generate();cls.accounts={x['account_id']:x for x in read('advertisers.csv')};cls.plans={x['account_id']:x for x in read('quarterly_baseline_and_targets.csv')}
    def solutions(self):
        for c in self.cases:
            for g in [c,c['attributed_only_sensitivity']]:
                for s in (g['strict'],g['alternative']):
                    if s and s['status']=='OPTIMAL_GRID':yield c,s
    def test_case_coverage(self):self.assertEqual(len(self.cases),8)
    def test_curves_anchor(self):
        for c in self.cases:
            for s in c['specs']:self.assertAlmostEqual(response(s,s['baseline_spend'])['outcomes'],s['anchor_outcomes'])
    def test_zero_spend(self):
        for c in self.cases:
            for s in c['specs']:self.assertTrue(all(v==0 for v in response(s,0).values()))
    def test_diminishing_returns(self):
        for c in self.cases:
            for s in c['specs']:
                y=[response(s,s['baseline_spend']*x)['outcomes'] for x in (0,.5,1,1.5)]
                self.assertGreater(y[1]-y[0],y[2]-y[1]);self.assertGreater(y[2]-y[1],y[3]-y[2])
    def test_uncertainty_order(self):
        for c in self.cases:
            for s in c['specs']:
                r=[response(s,s['baseline_spend'],x) for x in SCENARIOS]
                for k in ['outcomes','new_customers','attributed_net_revenue','hypothetical_incremental_revenue','hypothetical_incremental_contribution']:self.assertLess(r[0][k],r[1][k]);self.assertLess(r[1][k],r[2][k])
    def test_increments_not_attribution(self):
        for c in self.cases:
            for s in c['specs']:
                for scenario in SCENARIOS:
                    r=response(s,s['baseline_spend'],scenario);self.assertLessEqual(r['hypothetical_incremental_outcomes'],r['outcomes']);self.assertLessEqual(r['hypothetical_incremental_revenue'],r['attributed_net_revenue'])
    def test_grid_bounds(self):
        for c in self.cases:
            for s in c['specs']:
                g=grid(s);self.assertEqual(g[0],s['min_spend']);self.assertEqual(g[-1],s['max_spend']);self.assertIn(s['baseline_spend'],g)
    def test_readiness_no_expansion(self):
        for c in self.cases:
            if c['mode']=='readiness':
                for s in c['specs']:self.assertLessEqual(s['max_spend'],s['baseline_spend'])
    def test_tracking_account_frozen(self):
        c=next(c for c in self.cases if c['account_id']=='A03' and c['mode']=='readiness')
        self.assertTrue(all(s['min_spend']==s['max_spend']==s['baseline_spend'] for s in c['specs']))
    def test_display_frozen(self):
        for c in self.cases:
            for s in c['specs']:
                if s['product']=='Display':self.assertEqual(s['min_spend'],s['max_spend'])
    def test_recovery_cap(self):
        for c in self.cases:
            for s in c['specs']:
                self.assertGreaterEqual(s['recovery_factor'],1);self.assertLessEqual(s['recovery_factor'],1.25+1e-12)
                if c['mode']=='readiness' or not REPAIR.intersection(s['issues']):self.assertAlmostEqual(s['recovery_factor'],1)
    def test_budget_and_channel_bounds(self):
        for c,s in self.solutions():
            self.assertLessEqual(sum(s['allocation'].values()),s['budget']+1e-5)
            for p in c['specs']:self.assertIn(s['allocation'][p['campaign_id']],grid(p))
    def test_conservative_efficiency_constraints(self):
        for c,s in self.solutions():
            m=s['scenarios']['conservative'];a=self.accounts[c['account_id']]
            self.assertLessEqual(m['cpa'],float(a['target_cpa'])+1e-6);self.assertLessEqual(m['cac'],float(a['target_cac'])+1e-6);self.assertGreaterEqual(m['net_roas']+1e-8,float(a['target_net_roas']))
    def test_profitability_guardrails(self):
        for c,s in self.solutions():
            key='hypothetical_incremental_contribution' if s['guardrail']=='incremental' else 'attributed_contribution'
            self.assertGreaterEqual(s['scenarios']['conservative'][key],-1e-4)
            self.assertGreaterEqual(s['scenarios']['base'][key]+1e-4,max(0,c['matched_baseline']['base'][key]))
    def test_acquisition_constraints(self):
        for c,s in self.solutions():
            if s['required_growth']:self.assertGreaterEqual(s['scenarios']['base']['new_customers']+1e-6,float(self.plans[c['account_id']]['next_q_new_customer_target']))
    def test_exact_recalculation(self):
        for c,s in self.solutions():
            for scenario in SCENARIOS:
                self.assertEqual(s['scenarios'][scenario],sum_metrics(c['specs'],s['allocation'],scenario))
    def test_optimality_certificate(self):
        for c,s in self.solutions():self.assertLessEqual(s['mip_gap'],1e-9)
    def test_bruteforce_toy_grid(self):
        s=dict(campaign_id='toy-a',baseline_spend=100000,min_spend=50000,max_spend=150000,anchor_outcomes=1000,new_share=.8,net_unit_value=1000,gross_unit_value=1000,margin=.9,curvature=.7,incremental_fraction=.8)
        t=dict(s,campaign_id='toy-b',anchor_outcomes=700,curvature=1.2)
        ac=dict(target_cpa=1000,target_cac=1000,target_net_roas=1.1);p=dict(next_q_new_customer_target=900)
        result=optimise([s,t],ac,p,250000,True)
        self.assertEqual(result['status'],'OPTIMAL_GRID')
        baseline=sum_metrics([s,t],{'toy-a':100000,'toy-b':100000},'base')['hypothetical_incremental_contribution']
        vals=[]
        for a,b in itertools.product(grid(s),grid(t)):
            alloc={'toy-a':a,'toy-b':b};z=sum_metrics([s,t],alloc,'base');v=sum_metrics([s,t],alloc,'conservative')
            if a+b<=250000 and v['cpa']<=1000 and v['cac']<=1000 and v['net_roas']>=1.1 and v['hypothetical_incremental_contribution']>=0 and z['hypothetical_incremental_contribution']>=max(0,baseline) and z['new_customers']>=900:vals.append(z['hypothetical_incremental_contribution'])
        self.assertTrue(vals);self.assertAlmostEqual(result['scenarios']['base']['hypothetical_incremental_contribution'],max(vals),places=5)
    def test_zero_budget_infeasible(self):
        c=self.cases[0];a=self.accounts[c['account_id']];p=self.plans[c['account_id']]
        self.assertEqual(optimise(c['specs'],a,p,0)['status'],'INFEASIBLE')
    def test_invalid_budget_and_spend(self):
        c=self.cases[0]
        with self.assertRaises(ValueError):optimise(c['specs'],self.accounts[c['account_id']],self.plans[c['account_id']],-1)
        with self.assertRaises(ValueError):response(c['specs'][0],float('nan'))
    def test_separate_sensitivity(self):
        for c in self.cases:
            g=c['attributed_only_sensitivity'];self.assertIn('NOT_EXECUTION_READY',g['decision']);self.assertEqual(g['strict']['guardrail'],'attributed_only')
    def test_no_authorization(self):
        for c,s in self.solutions():self.assertFalse(s['spend_authorized'])
    def test_target_and_delta_reconcile(self):
        for c,s in self.solutions():
            v=s['scenarios']['base'];b=c['matched_baseline']['base']
            self.assertAlmostEqual(s['delta_vs_matched_baseline']['attributed_net_revenue'],v['attributed_net_revenue']-b['attributed_net_revenue'])
            self.assertAlmostEqual(s['new_customer_target_gap'],v['new_customers']-float(self.plans[c['account_id']]['next_q_new_customer_target']))
    def test_break_even_fraction(self):
        for c,s in self.solutions():
            for k,v in s['scenarios'].items():self.assertAlmostEqual(s['break_even_incremental_fraction'][k]*(v['attributed_contribution']+v['spend']),v['spend'])
    def test_total_business_revenue_sensitivity(self):
        for c,s in self.solutions():
            for k,v in s['total_business_revenue_sensitivity'].items():
                self.assertAlmostEqual(v['total_net_revenue_inr'],v['assumed_unchanged_other_net_revenue_inr']+s['scenarios'][k]['attributed_net_revenue'])
                self.assertAlmostEqual(v['gap_to_target_inr'],v['total_net_revenue_inr']-c['historical']['next_q_business_net_revenue_target_inr'])
    def test_restricted_budget_presets(self):
        for case in generate(.8):
            for group in [case,case['attributed_only_sensitivity']]:
                for s in (group['strict'],group['alternative']):
                    if s is not None and s['status']=='OPTIMAL_GRID':self.assertLessEqual(sum(s['allocation'].values()),case['historical']['next_q_budget_ceiling_inr']*.8+1e-5)
        with self.assertRaises(ValueError):generate(1.01)
    def test_seed_outcome_unmodified(self):
        # historical ledger stays intact; future counterfactuals cannot change reported actuals.
        for c in self.cases:
            self.assertEqual(c['historical']['historical_ad_spend_inr'],float(self.plans[c['account_id']]['historical_ad_spend_inr']))
if __name__=='__main__':unittest.main(verbosity=2)
