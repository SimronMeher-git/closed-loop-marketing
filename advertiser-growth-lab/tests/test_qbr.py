import copy,json,math,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analytics'))
import qbr
from diagnostics import RESULTS,read,observations,aggregate
class QBRTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q=qbr.run()
        get=lambda name:json.loads((RESULTS/(name+'.json')).read_text())
        cls.inputs=dict(advisor=get('advisor'),growth=get('account_growth'),measurement=get('measurement'),experiments=get('experiments'),registry={r['account_id']:r for r in read('advertisers.csv')},rows=observations(),weekly=read('account_week.csv'))
    def test_four_qbrs(self):
        self.assertEqual(len(self.q['accounts']),4)
        self.assertEqual([a['priority'] for a in self.q['accounts']],[1,2,3,4])
    def test_distinct_accounts(self):
        self.assertEqual(len({a['account_id'] for a in self.q['accounts']}),4)
    def test_history_period(self):
        for a in self.q['accounts']: self.assertEqual(a['historical_period'],{'start':'2026-09-28','end':'2026-12-27'})
    def test_campaign_reconciliation(self):
        for a in self.q['accounts']:
            h=aggregate([r for r in self.inputs['rows'] if r['account_id']==a['account_id']])
            self.assertEqual(a['historical_metrics'],{k:h[k] for k in a['historical_metrics']})
    def test_business_history(self):
        for a in self.q['accounts']:
            v=sum(float(r['total_business_net_revenue_inr']) for r in self.inputs['weekly'] if r['account_id']==a['account_id'])
            self.assertAlmostEqual(a['objective_scorecard']['total_business_net_revenue_inr']['historical'],v,places=2)
    def test_target_gap(self):
        for a in self.q['accounts']:
            for k,r in a['objective_scorecard'].items():
                self.assertAlmostEqual(r['gap'],r['forecast']-r['target'])
                self.assertAlmostEqual(r['attainment'],r['forecast']/r['target'])
    def test_portfolio_reconciliation(self):
        for k,r in self.q['portfolio'].items():
            for s in ('historical','target'):
                self.assertAlmostEqual(r[s],sum(a['objective_scorecard'][k][s] for a in self.q['accounts']),places=2)
            for s in ('base','upside','downside'):
                self.assertAlmostEqual(r[s],sum(a['scenarios'][s][qbr.METRICS[k][1]] for a in self.q['accounts']),places=2)
    def test_budget_constraints(self):
        for a in self.q['accounts']:
            self.assertFalse(a['spend_authorized'])
            self.assertEqual(a['incremental_media_requested_inr'],0)
            for s in a['scenarios'].values():
                self.assertLessEqual(s['spend'],a['budget_ceiling'])
                self.assertFalse(s['spend_authorized'])
    def test_revenue_components(self):
        for a in self.q['accounts']:
            for s in a['scenarios'].values():
                self.assertAlmostEqual(s['total_business_net_revenue'],s['attributed_net_revenue']+s['other_net_revenue_assumption'],places=2)
    def test_strict_hold(self):
        for a in self.q['accounts']:
            self.assertEqual(a['strict_growth_status'],'INFEASIBLE')
            self.assertEqual(a['decision'],'HOLD_INCREMENTAL_MEDIA')
            self.assertLess(a['scenarios']['downside']['hypothetical_incremental_contribution'],0)
    def test_proposed_experiments(self):
        self.assertEqual(self.q['actual_experiments_executed'],0)
        self.assertEqual(sum(len(a['experiments']) for a in self.q['accounts']),8)
        for a in self.q['accounts']:
            self.assertTrue(all(e['status']=='PROPOSED_NOT_EXECUTED' for e in a['experiments']))
    def test_evidence_and_roadmap(self):
        for a in self.q['accounts']:
            self.assertTrue(a['repairs'] and a['products'] and a['stakeholders']['cadence'])
            self.assertEqual(len(a['roadmap']),3)
            self.assertTrue(all(r['evidence'] for r in a['repairs']+a['products']))
    def test_markdown(self):
        m=qbr.markdown(self.q)
        for a in self.q['accounts']:self.assertIn(a['name'],m)
        self.assertEqual(m.count('90-day joint plan'),4)
        self.assertIn('No actual Google Ads activity',m)
    def test_reject_history_mismatch(self):
        args=copy.deepcopy(self.inputs);args['growth']['accounts'][0]['history']['ads_spend_inr']+=100
        with self.assertRaises(ValueError):qbr.build(**args)
    def test_reject_future_actual(self):
        args=copy.deepcopy(self.inputs);args['growth']['accounts'][0]['next_quarter']['actuals']['ads_spend_inr']['actual']=100
        with self.assertRaises(ValueError):qbr.build(**args)
    def test_reject_authorized_spend(self):
        args=copy.deepcopy(self.inputs);args['advisor']['portfolio']['spend_authorized']=True
        with self.assertRaises(ValueError):qbr.build(**args)
    def test_reject_scenario_reconciliation(self):
        args=copy.deepcopy(self.inputs);args['growth']['accounts'][0]['next_quarter']['forecast']['base']['total_business_net_revenue']+=100
        with self.assertRaises(ValueError):qbr.build(**args)
