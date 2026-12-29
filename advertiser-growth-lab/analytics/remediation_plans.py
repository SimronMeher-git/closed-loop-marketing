"""Campaign-level hypothetical gate ledger, cost-adjusted and calibrated sensitivity.
No actual gate can be marked passed via this module.
"""
import json
from diagnostics import RESULTS,read
from optimise import generate,run_case
from response_calibration import run as calibrate
COST={'mobile_funnel':150000,'feed_quality':100000,'brand_cost':40000,'targeting_risk':75000,'tracking_gap':150000,'creative_fatigue':125000,'trial_conversion':150000}
def gate_specs(current,post,calibrated,scenario,selected_campaigns=None):
    if scenario not in ('unverified','hypothetical_repair_pilot'):raise ValueError('invalid scenario')
    byid={x['campaign_id']:x for x in post}
    selected=set(byid) if selected_campaigns is None else set(selected_campaigns)
    if not selected <= set(byid):raise ValueError('unknown selected campaign')
    tracking_campaigns={k for k,v in byid.items() if 'tracking_gap' in v['issues']}
    tracking_cleared=not tracking_campaigns or tracking_campaigns <= selected
    ledger=[];specs=[]
    for x in current:
        y=byid[x['campaign_id']]
        issues=[k for k in y['issues'] if k in COST]
        # Scope measurement gate across account. Include explicit audience/measurement approval, never considered actually passed.
        account_tracking=any('tracking_gap' in z['issues'] for z in post)
        gate_keys=sorted(set(issues+(['tracking_gap'] if account_tracking else [])+['measurement_QA','human_approval','marginal_test']))
        if x['product']=='Display':gate_keys+=['display_migration','consent']
        # Pilot counterfactual only clears issue-specific/measurement gates; does NOT clear legacy Display.
        hypothetical=scenario=='hypothetical_repair_pilot' and x['product']!='Display' and x['campaign_id'] in selected and tracking_cleared
        s=dict(y if hypothetical else x)
        s['curvature']=calibrated[x['campaign_id']]['fit_curvature']
        # Fixed implementation cost is illustrative and charged once per active affected campaign.
        # Shared account repairs allocated once to the first eligible campaign.
        s['remediation_cost_inr']=sum(COST[k] for k in issues if k!='tracking_gap') if hypothetical else 0
        if hypothetical and account_tracking and not any(z.get('allocated_tracking_repair') for z in specs):
            s['remediation_cost_inr']+=COST['tracking_gap'];s['allocated_tracking_repair']=True
        s['gate_scenario']=scenario
        specs.append(s)
        ledger.append(dict(campaign_id=x['campaign_id'],actual_status='UNVERIFIED',required_gates=[dict(gate=k,status='HYPOTHETICAL_PASS' if hypothetical else 'UNVERIFIED') for k in gate_keys],assumed_cost_inr=s['remediation_cost_inr'],spend_authorized=False))
    # Shared mobile/trial system costs intentionally conservative by campaign (may overstate actual spend).
    return specs,ledger
def run():
    cases=generate();cal={x['campaign_id']:x for x in calibrate()};ac={a['account_id']:a for a in read('advertisers.csv')};ps={x['account_id']:x for x in read('quarterly_baseline_and_targets.csv')}
    out=[]
    for aid in ac:
        cur=next(c for c in cases if c['account_id']==aid and c['mode']=='readiness')
        post=next(c for c in cases if c['account_id']==aid and c['mode']=='post_remediation')
        tracking=[s['campaign_id'] for s in post['specs'] if 'tracking_gap' in s['issues']]
        first=next(s['campaign_id'] for s in post['specs'] if s['product']!='Display' and s['issues'])
        pilot=tracking or [first]
        for mode in ('unverified','hypothetical_repair_pilot','selective_pilot'):
            specs,gates=gate_specs(cur['specs'],post['specs'],cal,'hypothetical_repair_pilot' if mode=='selective_pilot' else mode,pilot if mode=='selective_pilot' else None)
            res=run_case(specs,ac[aid],ps[aid]);out.append(dict(account_id=aid,mode=mode,gates=gates,**res))
    (RESULTS/'cost_adjusted_plans.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print([(x['account_id'],x['mode'],x['strict']['status'],x['selected_type']) for x in out]);return out
if __name__=='__main__':run()
