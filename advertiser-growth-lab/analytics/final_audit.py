"""Independent arithmetic cross-check (does not import the production analytical engines).
Uses packaged CSVs and app snapshot. No campaign execution or external data.
"""
import csv,json,math,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def read(name):
    with (R/'data'/name).open() as f:return list(csv.DictReader(f))
def audit():
    rows=read('campaign_week_device.csv');weeks=read('account_week.csv');d=json.loads((R/'app/data.json').read_text())
    checks=[]
    def check(label,actual,expected):
        ok=math.isclose(actual,expected,rel_tol=1e-9,abs_tol=.01) if isinstance(actual,(int,float)) and isinstance(expected,(int,float)) else actual==expected
        checks.append(dict(check=label,actual=actual,expected=expected,pass_=ok))
    for aid in ['ALL',*sorted(d['registry'])]:
        rr=[r for r in rows if aid=='ALL' or r['account_id']==aid]
        ww=[r for r in weeks if aid=='ALL' or r['account_id']==aid]
        m=next(x for x in d['metrics'] if x['entity']==aid)
        total=lambda k:sum(float(x[k]) for x in rr)
        spend=total('spend_inr'); clicks=total('clicks'); imp=total('impressions'); conv=total('verified_outcomes'); new=total('verified_new_customers'); value=total('verified_attributed_net_revenue_inr')
        for k,v in {'spend':spend,'ctr':clicks/imp,'cpc':spend/clicks,'cpm':1000*spend/imp,'cvr':conv/clicks,'cpa':spend/conv,'cac':spend/new,'net_roas':value/spend,'new_customers':new,'contribution_after_ads':total('verified_attributed_contribution_pre_ads_inr')-spend}.items(): check(f'{aid} {k}',m[k],v)
        check(f'{aid} business revenue',sum(float(x['total_business_net_revenue_inr']) for x in ww),sum(float(x['verified_attributed_net_revenue_inr'])+float(x['other_net_revenue_inr']) for x in ww))
        check(f'{aid} weekly spend reconciliation',sum(float(x['ads_spend_inr']) for x in ww),spend)
    all_cases=[c for ss in d['optimizer_presets'].values() for c in ss]
    check('36 distinct budget-gate-account cases',len(all_cases),36)
    for c in all_cases:
        check(f"{c['account_id']} {c['mode']} cap={c['strict']['budget']} authorization",c['spend_authorized'],False)
    check('strict feasible count',sum(c['strict']['status']=='OPTIMAL_GRID' for c in all_cases),0)
    check('actual experiment count',d['experiments']['actual_experiments_executed'],0)
    # Annual hurdle is a planning scenario, not a forecast: assume the existing annual run-rate target
    # and Q1 base exposure. Required average Q2–Q4 is the arithmetic residual/3.
    hurdle=[]
    for a in d['account_growth']['accounts']:
        q=a['next_quarter'];out={'account_id':a['account_id'],'name':a['name'],'spend_authorized':False}
        for key,sc in [('ads_spend_inr','spend'),('total_business_net_revenue_inr','total_business_net_revenue'),('new_customers','new_customers')]:
            target=q['rolling_four_quarter_run_rate']['targets'][key];base=q['forecast']['base'][sc];rest=(target-base)/3
            out[key]={'annual_target_assumption':target,'q1_base_exposure':base,'q2_q4_average_required':rest,'required_change_vs_q1_base':rest/base-1}
            check(f"{a['account_id']} annual hurdle {key}",base+3*rest,target)
        hurdle.append(out)
    result={'source':'Packaged synthetic CSV + browser snapshot','checks':checks,'pass_count':sum(x['pass_'] for x in checks),'check_count':len(checks),'annual_hurdles':hurdle,'annual_note':'Annual target is four times quarterly target, not actual annual commitment or seasonal forecast. Q1 forecast is not actual. Required average is a conditional hurdle, not an authorized budget.'}
    (R/'results/final_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(f"{result['pass_count']}/{result['check_count']} independent arithmetic cross-checks pass")
    if result['pass_count']!=len(checks):raise SystemExit(1)
    return result
if __name__=='__main__':audit()
