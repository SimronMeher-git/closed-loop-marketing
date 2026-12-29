import copy,math,sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
import measurement as m
import experiments as e
from diagnostics import observations,read
class MeasurementExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=m.run();cls.exp=e.run();cls.rows=observations();cls.seg=read('synthetic_segment_breakdown.csv');cls.accounts={a['account_id']:a for a in read('advertisers.csv')}
    def test_four_plans(self):self.assertEqual(len(self.data['accounts']),4)
    def test_funnel_counts_and_composition(self):
        for a in self.data['accounts']:
            f=a['full_quarter'];v=list(f['counts'].values());self.assertEqual(v,sorted(v,reverse=True));self.assertEqual(f['non_new_outcomes'],v[3]-v[4]);self.assertNotIn('verified_new_customers',f['step_dropoffs'])
    def test_funnel_zero_denom(self):
        f=m.funnel({k:0 for k in m.STAGES});self.assertIsNone(f['click_to_outcome']);self.assertIsNone(f['new_outcome_share'])
    def test_funnel_invalid(self):
        with self.assertRaises(ValueError):m.funnel(dict(zip(m.STAGES,[10,8,11,3,1])))
    def test_funnel_fractional_invalid(self):
        with self.assertRaises(ValueError):m.funnel(dict(zip(m.STAGES,[10,8,5.5,3,1])))
    def test_sql_python_parity(self):
        for r in self.data['sql_funnel']:
            a=next(x for x in self.data['accounts'] if x['account_id']==r['account_id']);b=next(d['full'] for d in a['device'] if d['device']==r['device'])
            for k in m.STAGES:self.assertEqual(r[k],b['counts'][k])
            self.assertAlmostEqual(r['completion_rate'],b['step_rates']['verified_outcomes'])
            self.assertAlmostEqual(r['new_share'],b['new_outcome_share'])
            self.assertAlmostEqual(r['cac'],b['cac'])
    def test_synthetic_segments(self):
        for a in self.data['accounts']:
            self.assertEqual(len(a['segments']),4)
            for k in m.STAGES:self.assertEqual(sum(x['counts'][k] for x in a['segments']),a['full_quarter']['counts'][k])
    def test_segment_missing(self):
        with self.assertRaises(ValueError):m.segments(self.rows,self.seg[:-1])
    def test_segment_duplicate(self):
        with self.assertRaises(ValueError):m.segments(self.rows,self.seg+[self.seg[0]])
    def test_segment_mismatch(self):
        z=copy.deepcopy(self.seg);z[0]['spend_inr']='1'
        with self.assertRaises(ValueError):m.segments(self.rows,z)
    def test_tracking_gap(self):
        a=next(a for a in self.data['accounts'] if a['account_id']=='A03');self.assertEqual(a['tracking_reconciliation']['status'],'INVESTIGATE')
    def test_proposals_unexecuted(self):
        self.assertEqual(len(self.exp['proposed_experiments']),8);self.assertEqual(self.exp['actual_experiments_executed'],0)
        self.assertTrue(all(p['status']=='PROPOSED_NOT_EXECUTED' for p in self.exp['proposed_experiments']))
    def test_plan_sources_and_guardrails(self):
        for p in self.exp['proposed_experiments']:
            for k in ('primary','control','treatment','hypothesis','guardrails','randomization','source','prelaunch','statistical_analysis'):self.assertTrue(p[k])
    def test_sample_size_known(self):self.assertEqual(e.sample_size(.05,.06,.05,.8),8158)
    def test_sample_size_monotonic(self):
        self.assertGreater(e.sample_size(.05,.055),e.sample_size(.05,.06));self.assertGreater(e.sample_size(.05,.06,.01),e.sample_size(.05,.06,.05))
    def test_sample_size_invalid(self):
        for v in (0,1,float('nan')):
            with self.assertRaises(ValueError):e.sample_size(v,.06)
        with self.assertRaises(ValueError):e.sample_size(.05,.05)
    def test_cluster_sensitivity(self):
        c=e.cluster_sensitivity(1000,100);self.assertEqual([x['approx_clusters_per_arm'] for x in c],[20,60,109])
        a=next(x for x in self.exp['proposed_experiments'] if x['experiment_id']=='A02-R');self.assertIsNone(a['independent_unit_n_per_arm']);self.assertTrue(a['cluster_design_sensitivity'])
    def test_cluster_exact_inference(self):
        z=e.paired_cluster_randomization([.01]*8);self.assertAlmostEqual(z['exact_two_sided_p'],2/256);self.assertEqual(z['assignments'],256)
        self.assertEqual(e.paired_cluster_randomization([.01,-.01])['exact_two_sided_p'],1.)
    def test_binary_metrics(self):
        r=e.two_proportions(50,1000,70,1000)
        self.assertAlmostEqual(r['relative_lift'],.4);self.assertGreater(r['p_value'],.0125);self.assertAlmostEqual(r['absolute_lift'],.02)
    def test_small_counts_fisher(self):
        r=e.two_proportions(0,10,3,10);self.assertIn('Fisher',r['test']);self.assertIsNone(r['relative_lift'])
    def test_all_zero_counts(self):
        r=e.two_proportions(0,100,0,100);self.assertEqual(r['p_value'],1);self.assertLess(r['absolute_lift_ci'][0],0);self.assertGreater(r['absolute_lift_ci'][1],0)
    def test_invalid_counts(self):
        for k,n in [(3,2),(-1,10),(1,0),(1.5,2)]:
            with self.assertRaises(ValueError):e.two_proportions(k,n,2,10)
    def test_srm(self):self.assertEqual(e.srm(1000,1000),1);self.assertLess(e.srm(1000,1300),.01)
    def test_welch_known_mean(self):
        r=e.mean_diff([1,2,3],[2,3,4]);self.assertEqual(r['mean_difference'],1);self.assertLess(r['ci'][0],1);self.assertGreater(r['ci'][1],1)
    def test_ordered_event_fixture(self):
        f=self.data['event_sequence_fixture'];self.assertEqual(f['completed_ordered_sessions'],2)
        self.assertEqual([s['user_id'] for s in f['sessions'] if s['bought'] is not None],['U1','U6'])
        for s in f['sessions']:
            if s['bought'] is not None:self.assertTrue(s['viewed']<s['carted']<s['checkout']<s['bought'])
    def test_attribution_sensitivity(self):
        for a in self.data['accounts']:
            z=a['attribution_sensitivity'];f=z['hypothetical_cases']
            self.assertEqual(f[0]['incremental_contribution'],-z['media_spend'])
            self.assertAlmostEqual(f[-1]['incremental_net_revenue'],z['attributed_net_revenue'])
            self.assertAlmostEqual(z['break_even_incremental_fraction']*z['attributed_net_revenue']*z['assumed_variable_margin'],z['media_spend'])
    def test_fixture_decisions(self):
        self.assertEqual([f['decision'] for f in self.exp['synthetic_statistical_fixtures']],['PASS_SIMULATED','INVALID_QA','NEGATIVE_EFFECT','GUARDRAIL_NOT_MET'])
    def test_fixture_profit(self):
        for f in self.exp['synthetic_statistical_fixtures']:
            a=self.accounts[f['account_id']];self.assertAlmostEqual(f['estimated_incremental_contribution'],f['estimated_incremental_net_revenue']*float(a['variable_margin'])-f['incremental_media_cost']-f['incremental_repair_cost'],places=6)
            self.assertFalse(f['spend_authorized'])
    def test_fixture_incremental_outcomes(self):
        for f in self.exp['synthetic_statistical_fixtures']:
            self.assertAlmostEqual(f['estimated_incremental_outcomes'],f['treatment_conversions']-f['control_conversions']*f['treatment_n']/f['control_n'])
    def test_fixture_reproducible(self):
        p=e.fixture('A01',20000,20000,.05,.065,10,10,701,self.accounts,10000)
        self.assertEqual(p,self.exp['synthetic_statistical_fixtures'][0])
    def arms(self):
        def arm(prefix,ys):
            return dict(ids=[prefix+str(i) for i in range(len(ys))],converted=ys,net_value=np.asarray(ys)*100,media_cost=np.repeat(1.,len(ys)),margin=.5)
        return arm('c',[0,1]*100),arm('t',[1,1]*100)
    def test_lag_invalid(self):
        c,t=self.arms();self.assertEqual(e.evaluate(c,t,planned_per_arm=100,mde_relative=.15,mature=False)['decision'],'INCONCLUSIVE_SAMPLE_OR_LAG')
    def test_missing_outcomes(self):
        c,t=self.arms();self.assertEqual(e.evaluate(c,t,planned_per_arm=100,mde_relative=.15,missing_outcomes=1)['decision'],'INVALID_QA')
    def test_underpowered_guard(self):
        c,t=self.arms();self.assertEqual(e.evaluate(c,t,planned_per_arm=201,mde_relative=.15)['decision'],'INCONCLUSIVE_SAMPLE_OR_LAG')
    def test_duplicate_assignment(self):
        c,t=self.arms();t['ids'][0]=c['ids'][0]
        with self.assertRaises(ValueError):e.evaluate(c,t,planned_per_arm=100,mde_relative=.15)
    def test_nonconverted_revenue_rejected(self):
        c,t=self.arms();c['net_value'][0]=100
        with self.assertRaises(ValueError):e.evaluate(c,t,planned_per_arm=100,mde_relative=.15)
    def test_mde_gate(self):
        c,t=self.arms();self.assertEqual(e.evaluate(c,t,planned_per_arm=100,mde_relative=1.1)['decision'],'BELOW_COMMERCIAL_MDE')
    def test_inconclusive_equal_arms(self):
        c,t=self.arms();t=dict(c,ids=t['ids']);self.assertEqual(e.evaluate(c,t,planned_per_arm=100,mde_relative=.15)['decision'],'INCONCLUSIVE')
    def test_monte_carlo_primary_validation(self):
        r=self.exp['monte_carlo_primary_validation']['results'];self.assertLess(abs(r[0]['rate']-e.ALPHA),.01);self.assertLess(abs(r[1]['rate']-e.POWER),.04)
    def test_multiplicity(self):
        self.assertEqual(len([p for p in self.exp['proposed_experiments'] if p['alpha']==.0125]),4)
if __name__=='__main__':unittest.main(verbosity=2)
