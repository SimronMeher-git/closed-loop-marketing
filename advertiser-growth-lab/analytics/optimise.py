"""Discrete constrained optimiser (SciPy HiGHS MILP). No live spend authorization."""
import argparse,math,json
from collections import defaultdict
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from diagnostics import ROOT,RESULTS,read,observations,aggregate,row_findings
from product_strategy import decide
SCENARIOS={'conservative':(.85,.80),'base':(1.,1.),'optimistic':(1.15,1.15)}
# response curvature, hypothetical incremental fraction, ceiling multiplier on historical allocation
PARAMS={'Search':(.80,.75,1.50),'Shopping':(.70,.70,1.45),'Performance Max':(.85,.65,1.45),'Demand Gen':(.55,.65,1.50),'YouTube':(.50,.70,1.40),'Display':(.90,.40,1.00)}
REPAIR={'mobile_funnel','feed_quality','brand_cost','targeting_risk','trial_conversion','creative_fatigue'}
def campaign_specs(rows,account,campaigns,findings,decisions,mode):
    aid=account['account_id'];out=[]
    pd={x['product']:x for x in decisions if x['account_id']==aid}
    tracking=any(f['account_id']==aid and f['rule']=='tracking_gap' and f['week']>=10 for f in findings)
    for c in sorted((x for x in campaigns.values() if x['account_id']==aid),key=lambda x:x['campaign_id']):
        cid=c['campaign_id'];rs=[r for r in rows if r['campaign_id']==cid]
        h=aggregate(rs);recent=aggregate([r for r in rs if r['week']>=10]);ref=aggregate([r for r in rs if r['week']<=5])
        k,incremental,cap=PARAMS[c['product']]
        if 'Brand' in c['campaign']:k=1.35;incremental=.35;cap=1.20
        observed=h['spend'];recent_y=recent['outcomes']/recent['spend']*observed
        affected=sorted({f['rule'] for f in findings if f['campaign_id']==cid and f['week']>=10})
        # Post-remediation recovery is a counterfactual calibration; no measured causal effect.
        anchor=recent_y
        if mode=='post_remediation' and REPAIR.intersection(affected):
            anchor=max(recent_y,min(ref['outcomes']/ref['spend']*observed,recent_y*1.25))
        # Keep legacy Display spend frozen: historical line, no newly authorized remarketing.
        frozen=c['product']=='Display' or (mode=='readiness' and tracking)
        state=pd[c['product']]['state']
        ceiling=observed if mode=='readiness' and state not in ('MAINTAIN','CONDITIONAL_TEST') else math.floor(observed*cap)
        if mode=='readiness':ceiling=min(ceiling,observed) # no scaling without verified marginal evidence
        minimum=min(observed,int(c['min_weekly_test_spend'])*13)
        if frozen:ceiling=minimum=observed
        out.append(dict(campaign_id=cid,campaign=c['campaign'],product=c['product'],baseline_spend=observed,min_spend=minimum,max_spend=ceiling,anchor_outcomes=anchor,observed_recent_anchor=recent_y,recovery_factor=anchor/recent_y,new_share=recent['new_share'],net_unit_value=float(account['order_value'])*float(account['revenue_share']),gross_unit_value=float(account['order_value']),margin=float(account['variable_margin']),curvature=k,incremental_fraction=incremental,readiness_state=state,frozen=frozen,issues=affected))
    return out
def response(s,spend,scenario='base'):
    if not math.isfinite(spend) or spend<0:raise ValueError('spend must be finite and nonnegative')
    mult,inc_mult=SCENARIOS[scenario]
    outcome=s['anchor_outcomes']*(-math.expm1(-s['curvature']*spend/s['baseline_spend']))/(-math.expm1(-s['curvature']))*mult
    new=outcome*s['new_share'];net=outcome*s['net_unit_value'];gross=outcome*s['gross_unit_value'];fraction=min(1,s['incremental_fraction']*inc_mult)
    repair_cost=s.get('remediation_cost_inr',0)
    return dict(spend=spend,remediation_cost=repair_cost,outcomes=outcome,new_customers=new,attributed_net_revenue=net,attributed_gross_value=gross,attributed_contribution=net*s['margin']-spend-repair_cost,hypothetical_incremental_outcomes=outcome*fraction,hypothetical_incremental_new_customers=new*fraction,hypothetical_incremental_revenue=net*fraction,hypothetical_incremental_contribution=net*fraction*s['margin']-spend-repair_cost)
def sum_metrics(specs,allocation,scenario):
    rows=[response(s,allocation[s['campaign_id']],scenario) for s in specs]
    out={k:sum(r[k] for r in rows) for k in rows[0]}
    out.update(cpa=out['spend']/out['outcomes'] if out['outcomes'] else None,cac=out['spend']/out['new_customers'] if out['new_customers'] else None,net_roas=out['attributed_net_revenue']/out['spend'] if out['spend'] else None,gross_roas=out['attributed_gross_value']/out['spend'] if out['spend'] else None,hypothetical_incremental_roas=out['hypothetical_incremental_revenue']/out['spend'] if out['spend'] else None,attributed_contribution_margin=out['attributed_contribution']/out['attributed_net_revenue'] if out['attributed_net_revenue'] else None,hypothetical_incremental_contribution_margin=out['hypothetical_incremental_contribution']/out['hypothetical_incremental_revenue'] if out['hypothetical_incremental_revenue'] else None)
    return out
def grid(s):
    lo,hi,base=[int(s[k]) for k in ('min_spend','max_spend','baseline_spend')]
    if lo==hi:return [lo]
    step=max(25000,int(round(base*.05/1000))*1000)
    return sorted(set([lo,hi,base]+list(range(lo,hi+1,step)))-{x for x in [base] if x<lo or x>hi})
def optimise(specs,account,plan,budget,require_growth=True,objective='profit',guardrail='incremental'):
    if not math.isfinite(budget) or budget<0:raise ValueError('invalid budget')
    baseline={s['campaign_id']:s['baseline_spend'] for s in specs}
    bm=sum_metrics(specs,baseline,'base')
    n=len(specs);choices=[]
    for i,s in enumerate(specs):
        for x in grid(s):choices.append((i,x,response(s,x,'base'),response(s,x,'conservative')))
    m=len(choices);constraints=[];lower=[];upper=[]
    def add(coeff,lo=-np.inf,hi=np.inf):
        constraints.append(np.array(coeff,dtype=float));lower.append(lo);upper.append(hi)
    for i in range(n):add([int(j==i) for j,x,b,c in choices],1,1)
    add([x/1e6 for j,x,b,c in choices],hi=budget/1e6)
    # Guardrails enforced under conservative conversion scenario.
    add([(x-float(account['target_cpa'])*c['outcomes'])/1e6 for j,x,b,c in choices],hi=0)
    add([(x-float(account['target_cac'])*c['new_customers'])/1e6 for j,x,b,c in choices],hi=0)
    add([(float(account['target_net_roas'])*x-c['attributed_net_revenue'])/1e6 for j,x,b,c in choices],hi=0)
    if guardrail not in ('incremental','attributed_only'):raise ValueError('unknown guardrail')
    contribution_key='hypothetical_incremental_contribution' if guardrail=='incremental' else 'attributed_contribution'
    add([c[contribution_key]/1e6 for j,x,b,c in choices],lo=0)
    # Preserve same-basis contribution in the base scenario. Attributed-only is a sensitivity, never deployment-ready.
    add([b[contribution_key]/1e6 for j,x,b,c in choices],lo=max(0,bm[contribution_key])/1e6)
    if require_growth:add([b['new_customers'] for j,x,b,c in choices],lo=float(plan['next_q_new_customer_target']))
    values=[b['hypothetical_incremental_contribution']/1e6 if objective=='profit' else b['new_customers'] for j,x,b,c in choices]
    result=milp(c=-np.array(values),integrality=np.ones(m),bounds=Bounds(np.zeros(m),np.ones(m)),constraints=LinearConstraint(np.vstack(constraints),np.array(lower),np.array(upper)),options={'mip_rel_gap':0.0,'time_limit':20})
    if result.status!=0:
        return dict(status='INFEASIBLE' if result.status==2 else 'SOLVER_NOT_CERTIFIED',solver_message=result.message,objective=objective,guardrail=guardrail,required_growth=require_growth,budget=budget,choice_count=m)
    selection=[choices[i] for i,v in enumerate(result.x) if v>.5]
    if len(selection)!=n or len({j for j,x,b,c in selection})!=n:raise RuntimeError('invalid selection')
    allocation={specs[j]['campaign_id']:x for j,x,b,c in selection}
    scenarios={k:sum_metrics(specs,allocation,k) for k in SCENARIOS}
    return dict(status='OPTIMAL_GRID',solver_message=result.message,objective=objective,guardrail=guardrail,required_growth=require_growth,budget=budget,allocation=allocation,scenarios=scenarios,choice_count=m,mip_gap=float(result.mip_gap),spend_authorized=False)
def run_case(specs,account,plan,budget=None):
    baseline={s['campaign_id']:s['baseline_spend'] for s in specs}
    budget=float(plan['next_q_budget_ceiling_inr']) if budget is None else budget
    history={k:float(v) for k,v in plan.items() if k!='account_id'}
    base={k:sum_metrics(specs,baseline,k) for k in SCENARIOS}
    strict=optimise(specs,account,plan,budget,True,'profit')
    # If strict acquisition target infeasible, explicitly labelled alternative maximises attainable new customers.
    # No silent relaxation of profitability, efficiency, baseline economics or budget constraints.
    alternative=optimise(specs,account,plan,budget,False,'new_customers') if strict['status']=='INFEASIBLE' else None
    selected=strict if strict['status']=='OPTIMAL_GRID' else alternative if alternative and alternative['status']=='OPTIMAL_GRID' else None
    def enrich(sol):
        if sol is None or sol['status']!='OPTIMAL_GRID':return
        s=sol['scenarios']['base'];b=base['base']
        sol['delta_vs_matched_baseline']={k:(s[k]-b[k] if s[k] is not None and b[k] is not None else None) for k in b}
        sol['new_customer_target_gap']=s['new_customers']-float(plan['next_q_new_customer_target'])
        sol['ad_spend_target_gap']=s['spend']-float(plan['next_q_ads_revenue_target_inr'])
        sol['delta_vs_historical']={k:s[k]-history[h] for k,h in [('spend','historical_ad_spend_inr'),('outcomes','historical_verified_outcomes'),('new_customers','historical_new_customers'),('attributed_net_revenue','historical_attributed_net_revenue_inr'),('attributed_contribution','historical_attributed_contribution_after_ads_inr'),('cpa','historical_cpa'),('cac','historical_cac'),('net_roas','historical_net_roas')]}
        other=history['historical_total_business_net_revenue_inr']-history['historical_attributed_net_revenue_inr']
        sol['total_business_revenue_sensitivity']={k:dict(assumed_unchanged_other_net_revenue_inr=other,total_net_revenue_inr=v['attributed_net_revenue']+other,gap_to_target_inr=v['attributed_net_revenue']+other-history['next_q_business_net_revenue_target_inr']) for k,v in sol['scenarios'].items()}
        sol['allocation_detail']=[dict(campaign_id=sp['campaign_id'],campaign=sp['campaign'],product=sp['product'],before=sp['baseline_spend'],after=sol['allocation'][sp['campaign_id']],delta=sol['allocation'][sp['campaign_id']]-sp['baseline_spend']) for sp in specs]
        # Uniform incremental fraction needed for break-even under each scenario, not a measured fraction.
        sol['break_even_incremental_fraction']={k:(v['spend']+v['remediation_cost'])/(v['attributed_contribution']+v['spend']+v['remediation_cost']) if v['attributed_contribution']+v['spend']+v['remediation_cost']>0 else None for k,v in sol['scenarios'].items()}
    enrich(selected)
    # Explicitly separate business-case sensitivity; no claim of incremental profitability.
    sensitivity=optimise(specs,account,plan,budget,True,'profit','attributed_only')
    sensitivity_alt=optimise(specs,account,plan,budget,False,'new_customers','attributed_only') if sensitivity['status']=='INFEASIBLE' else None
    sensitivity_selected=sensitivity if sensitivity['status']=='OPTIMAL_GRID' else sensitivity_alt if sensitivity_alt and sensitivity_alt['status']=='OPTIMAL_GRID' else None
    enrich(sensitivity_selected)
    return dict(historical=history,matched_baseline=base,baseline_allocation=baseline,specs=specs,strict=strict,alternative=alternative,selected_type='strict' if selected is strict else 'max_attainable_acquisition' if selected else None,attributed_only_sensitivity=dict(strict=sensitivity,alternative=sensitivity_alt,selected_type='strict' if sensitivity_selected is sensitivity else 'max_attainable_acquisition' if sensitivity_selected else None,decision='NOT_EXECUTION_READY: incremental profitability not required by this sensitivity'),spend_authorized=False)

def generate(budget_multiplier=1.0):
    if not math.isfinite(budget_multiplier) or not 0<=budget_multiplier<=1:raise ValueError('budget multiplier must be within [0,1] of hard ceiling')
    rows=observations();accounts={x['account_id']:x for x in read('advertisers.csv')};campaigns={x['campaign_id']:x for x in read('campaigns.csv')};plans={x['account_id']:x for x in read('quarterly_baseline_and_targets.csv')};f=row_findings(rows,campaigns,accounts);decisions=decide(rows,accounts,campaigns,f)
    cases=[]
    for aid,a in accounts.items():
        for mode in ('readiness','post_remediation'):
            specs=campaign_specs(rows,a,campaigns,f,decisions,mode)
            cases.append(dict(account_id=aid,mode=mode,budget_multiplier=budget_multiplier,**run_case(specs,a,plans[aid],float(plans[aid]['next_q_budget_ceiling_inr'])*budget_multiplier)))
    return cases
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--budget-multiplier',type=float,default=1.0);args=p.parse_args()
    if not 0<=args.budget_multiplier<=1:p.error('budget multiplier must be within [0,1] of hard ceiling')
    cases=generate(args.budget_multiplier)
    if args.budget_multiplier==1:
        (RESULTS/'optimisation.json').write_text(json.dumps(cases,indent=2,allow_nan=False)+'\n')
        (RESULTS/'optimisation_budget_presets.json').write_text(json.dumps({'0.8':generate(.8),'0.9':generate(.9),'1.0':cases},indent=2,allow_nan=False)+'\n')
    for c in cases:
        sel=c['strict'] if c['selected_type']=='strict' else c['alternative'] if c['selected_type'] else None
        print(c['account_id'],c['mode'],c['strict']['status'],c['selected_type'],{k:round(sel['scenarios']['base'][k],2) for k in ['spend','new_customers','attributed_net_revenue','hypothetical_incremental_contribution','cac','net_roas']} if sel else 'NO CERTIFIED PLAN')
