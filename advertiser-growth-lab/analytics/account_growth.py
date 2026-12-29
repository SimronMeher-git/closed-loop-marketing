"""Phase 6: simulated account planning, revenue forecast and governed pipeline.
No customer commitments, signed contracts, live billings or actual approval.
"""
import argparse,csv,json,math,sqlite3
from collections import Counter
from diagnostics import ROOT,RESULTS,read,observations,aggregate,row_findings,div
from product_strategy import decide
from remediation_plans import run as repair_cases
from optimise import sum_metrics
SCENARIOS={'downside':'conservative','base':'base','upside':'optimistic'}
# Planning-only stage probabilities; never imply real win rates.
PROB={'DISCOVERY':.10,'BLOCKED':0.,'QUALIFIED':.35,'PROPOSAL':.60,'PILOT_APPROVED':.80,'WON':1.,'LOST':0.}
TRANSITIONS={'DISCOVERY':{'BLOCKED','QUALIFIED','LOST'},'BLOCKED':{'DISCOVERY','LOST'},'QUALIFIED':{'BLOCKED','PROPOSAL','LOST'},'PROPOSAL':{'BLOCKED','PILOT_APPROVED','LOST'},'PILOT_APPROVED':{'BLOCKED','WON','LOST'},'WON':set(),'LOST':set()}
REQUIRED={'QUALIFIED':('measurement_qa','economic_case','client_need_confirmed'),'PROPOSAL':('measurement_qa','economic_case','client_need_confirmed','stakeholder_sponsor'),'PILOT_APPROVED':('measurement_qa','economic_case','client_need_confirmed','stakeholder_sponsor','budget_approval','experiment_design'),'WON':('measurement_qa','economic_case','client_need_confirmed','stakeholder_sponsor','budget_approval','experiment_design','client_acceptance')}
# Later stages can be exercised ONLY in a distinct sandbox; no signed/authorized transaction.
def transition(op,new_stage,evidence=None,simulation=False):
    if not simulation:raise ValueError('only explicit sandbox transitions supported')
    if new_stage not in TRANSITIONS.get(op['stage'],set()):raise ValueError('invalid stage transition')
    evidence=evidence or {}
    if any(evidence.get(k) is not True for k in REQUIRED.get(new_stage,())):raise ValueError('required hypothetical evidence missing')
    # Hypothetical pipeline valuation remains zero unless separately certified positive capacity exists.
    # Even WON is a sandbox stage, not an actual transaction.
    cap=number(op.get('strict_feasible_hypothetical_incremental_media_inr',0))
    gross=cap if new_stage in ('QUALIFIED','PROPOSAL','PILOT_APPROVED','WON') else 0
    return dict(op,stage=new_stage,stage_probability=PROB[new_stage],gross_incremental_media_inr=gross,weighted_incremental_media_inr=gross*PROB[new_stage],scenario_only=True,spend_authorized=False,booked_revenue_inr=0)

# Source: fictional client profiles and associated campaign diagnostics. Role names, not real individuals.
STRATEGY={
'A01':dict(sponsor='CMO',economic_buyer='CFO',operator='Ecommerce lead',specialist='Measurement and Search/Shopping specialists',agency='Commerce creative / web agency (role to confirm)',repair='Mobile funnel and checkout QA',measure='Mobile CVR +15% relative; CPA ≤ target; no margin decline',discovery='Which device/checkout steps and repeat purchase cohorts drive contribution? How are returns netted?',objection='We need sales now, not another checkout test.',response='Use existing traffic for a bounded test; avoid paying more for the same leakage. Show net conversion and margin before scale.',media='Performance Max',cross_sell='GA4 / conversion measurement'),
'A02':dict(sponsor='CEO',economic_buyer='CEO / finance lead (validate)',operator='Growth lead / catalog lead',specialist='Merchant Center and Search specialists',agency='Seller-feed operations partner (role to confirm)',repair='Feed eligibility and brand-cost review',measure='Feed approved ≥95%; brand CPC −10% with buyer volume protected',discovery='Which categories have reliable stock, seller service levels, take rates and commission margin?',objection='Our gross marketplace ROAS already looks excellent.',response='Optimise against commission revenue, not GMV. Demonstrate profitable new-buyer acquisition after seller costs.',media='Shopping',cross_sell='YouTube'),
'A03':dict(sponsor='Marketing head',economic_buyer='COO',operator='Analytics lead / CRM operations',specialist='Measurement and Search specialists',agency='CRM integration partner (role to confirm)',repair='Offline paid-booking reconciliation and serviceable geo QA',measure='Absolute matched-cohort gap ≤5% after lag; completed-booking CVR +15%',discovery='What percentage of leads become completed paid bookings, by serviceable city and capacity?',objection='Google reports enough conversions; why pause expansion?',response='Reconcile qualified paid bookings with unique IDs and lag. Leads are not paid jobs; keep the plan frozen until measurement is reliable.',media='Search',cross_sell='GA4 / conversion measurement'),
'A04':dict(sponsor='CEO',economic_buyer='Finance lead',operator='Product / trial activation lead',specialist='YouTube, Demand Gen and measurement specialists',agency='Creative production partner (role to confirm)',repair='Trial-to-paid activation and creative fatigue review',measure='Trial-to-paid +15% relative; refund/churn stable; CAC ≤ target',discovery='Where do trials fail to activate or renew? What is acceptable subscription payback?',objection='More video reach should fix low paid subscriptions.',response='Separate brand reach from paid conversion. Fix activation and rotate creative within current media before requesting experimental spend.',media='Demand Gen',cross_sell='GA4 / conversion measurement')}
def number(v):
    x=float(v)
    if not math.isfinite(x) or x<0:raise ValueError('invalid nonnegative planning value')
    return x
def target_status(actual,target):
    if actual is None:return dict(actual=None,target=target,gap=None,attainment=None)
    return dict(actual=actual,target=target,gap=actual-target,attainment=div(actual,target))
def forecast_status(value,target):
    return dict(forecast=value,target=target,gap=value-target,attainment=div(value,target))
def reconcile_weekly(rows,aw,plans):
    """Weekly revenue ledger must reconcile with campaign source and quarterly target source."""
    expected={(r['account_id'],int(r['week'])) for r in rows}
    by={}
    for r in aw:
        k=(r['account_id'],int(r['week']))
        if k in by or k not in expected:raise ValueError('invalid or duplicate account week')
        s=aggregate([x for x in rows if (x['account_id'],int(x['week']))==k])
        vals={key:number(r[key]) for key in ('ads_spend_inr','verified_attributed_net_revenue_inr','other_net_revenue_inr','total_business_net_revenue_inr')}
        if not math.isclose(vals['ads_spend_inr'],s['spend'],abs_tol=.01) or not math.isclose(vals['verified_attributed_net_revenue_inr'],s['net_revenue'],abs_tol=.01) or not math.isclose(vals['verified_attributed_net_revenue_inr']+vals['other_net_revenue_inr'],vals['total_business_net_revenue_inr'],abs_tol=.01):raise ValueError('weekly revenue reconciliation failed')
        dates={x['week_start'] for x in rows if (x['account_id'],int(x['week']))==k}
        if dates!={r['week_start']}:raise ValueError('week date mismatch')
        by[k]=dict(account_id=k[0],week=k[1],week_start=r['week_start'],**vals,new_customers=s['new_customers'])
    if set(by)!=expected:raise ValueError('incomplete account weeks')
    if set(plans)!={k[0] for k in expected}:raise ValueError('account plan mismatch')
    for aid,p in plans.items():
        rr=[r for k,r in by.items() if k[0]==aid];m=aggregate([x for x in rows if x['account_id']==aid])
        for key,history in [('ads_spend_inr','historical_ad_spend_inr'),('verified_attributed_net_revenue_inr','historical_attributed_net_revenue_inr'),('total_business_net_revenue_inr','historical_total_business_net_revenue_inr'),('new_customers','historical_new_customers')]:
            if not math.isclose(sum(r[key] for r in rr),number(p[history]),abs_tol=.01):raise ValueError('quarterly reconciliation failed '+history)
        for k,v in p.items():
            if k!='account_id':number(v)
        if number(p['next_q_ads_revenue_target_inr'])>number(p['next_q_budget_ceiling_inr']):raise ValueError('target exceeds ceiling')
    return list(by.values())
def historical_tracker(weeks):
    """Fixed reference using weeks 1–5; monitoring starts week 6 (not a real approved plan)."""
    fields=('ads_spend_inr','total_business_net_revenue_inr','new_customers')
    ref={k:sum(r[k] for r in weeks if r['week']<=5)/5 for k in fields}
    tracked=[]
    for r in sorted(weeks,key=lambda r:r['week']):
        tracked.append(dict(week=r['week'],week_start=r['week_start'],period='reference' if r['week']<=5 else 'monitoring',metrics={k:target_status(r[k],None if r['week']<=5 else ref[k]) if r['week']>5 else dict(actual=r[k],target=None,gap=None,attainment=None) for k in fields}))
    monitor={k:target_status(sum(r[k] for r in weeks if r['week']>5),ref[k]*8) for k in fields}
    return dict(reference_weekly=ref,weekly=tracked,monitoring_8_week=monitor,reference_type='synthetic historical run-rate, not approved target')
def forecast(rows,weeks,case,plan):
    """Commercial exposure forecast, not spend recommendation.
    Base = last 4 weeks per campaign extrapolated to 13 weeks, capped by unverified limits.
    Downside = 90% of base, upside = historical baseline ceiling. Frozen campaigns unchanged.
    """
    specs=case['specs'];alloc={k:{} for k in SCENARIOS}
    for s in specs:
        cid=s['campaign_id'];recent=sum(r['spend_inr'] for r in rows if r['campaign_id']==cid and r['week']>=10)*13/4
        lo=s['min_spend'];hi=s['max_spend']
        base=max(lo,min(hi,round(recent)))
        for scenario,x in [('downside',max(lo,round(base*.90))),('base',base),('upside',hi)]:alloc[scenario][cid]=x
    other=sum(r['other_net_revenue_inr'] for r in weeks if r['week']>=10)*13/4
    out={}
    for scenario,model in SCENARIOS.items():
        m=sum_metrics(specs,alloc[scenario],model)
        other_factor={'downside':.9,'base':1.,'upside':1.1}[scenario]
        total=m['attributed_net_revenue']+other*other_factor
        out[scenario]=dict(**m,other_net_revenue_assumption=other*other_factor,total_business_net_revenue=total,allocation=alloc[scenario],spend_authorized=False,guardrail_pass=m['hypothetical_incremental_contribution']>=0 and m['cac'] is not None and m['cpa'] is not None and m['net_roas'] is not None and m['cac']<=float(plan['_cac']) and m['cpa']<=float(plan['_cpa']) and m['net_roas']>=float(plan['_roas']))
    return out
def health(a,rows,findings,fc):
    """Transparent evidence-based risk score; relationship health remains unassessed."""
    m=aggregate([r for r in rows if r['week']>=10]);ref=aggregate([r for r in rows if r['week']<=5])
    flags=[
        ('CAC within target',20,m['cac'] is not None and m['cac']<=float(a['target_cac'])),
        ('CPA within target',15,m['cpa'] is not None and m['cpa']<=float(a['target_cpa'])),
        ('Net ROAS within target',15,m['net_roas'] is not None and m['net_roas']>=float(a['target_net_roas'])),
        ('New acquisition stable vs reference',15,m['new_customers']/4>=ref['new_customers']/5*.9),
        ('No detected recent tracking discrepancy',15,not any(f['rule']=='tracking_gap' for f in findings)),
        ('Downside hypothetical incremental contribution nonnegative',20,fc['downside']['hypothetical_incremental_contribution']>=0)]
    score=sum(w for _,w,p in flags if p)
    return dict(score=score,band='MONITOR' if score>=85 else 'WATCH' if score>=60 else 'AT_RISK',components=[dict(indicator=k,weight=w,passed=p) for k,w,p in flags],relationship_health='UNASSESSED',renewal_contract='UNVERIFIED; Google Ads spend is not assumed contractual',retention_risk='HIGH' if score<60 or any(f['rule']=='tracking_gap' for f in findings) else 'ELEVATED' if score<85 else 'MONITOR',recent_cac=m['cac'],recent_cpa=m['cpa'],recent_net_roas=m['net_roas'],recent_new_weekly=m['new_customers']/4,reference_new_weekly=ref['new_customers']/5)
def pipeline(a,case,full_repair,decisions,forecast_base,plan):
    aid=a['account_id']; st=STRATEGY[aid]; pd={d['product']:d for d in decisions}
    base=case['matched_baseline']['base'];repair=full_repair['matched_baseline']['base']
    # Identical spend and calibrated curves; differences include assumed repair costs and recovery.
    delta=repair['attributed_net_revenue']-base['attributed_net_revenue']
    profit=repair['hypothetical_incremental_contribution']-base['hypothetical_incremental_contribution']
    strict=full_repair['strict'];candidate=strict['scenarios']['base'] if strict['status']=='OPTIMAL_GRID' else None
    # Current strict certification never replaces hypothetical approval. One expansion bucket only.
    potential=max(0,candidate['spend']-forecast_base['spend']) if candidate else 0
    hypothetical_target_gap=max(0,float(plan['next_q_ads_revenue_target_inr'])-forecast_base['spend'])
    def op(key,name,kind,product,stage,owner,action,gate):
        return dict(opportunity_id=aid+'-'+key,account_id=aid,title=name,type=kind,product=product,product_readiness=pd[product]['state'],stage=stage,stage_probability=PROB[stage],owner=owner,next_action=action,required_gate=gate,expected_decision_day={'R':30,'M':45,'X':60,'E':90}[key],gross_incremental_media_inr=0,weighted_incremental_media_inr=0,booked_revenue_inr=0,spend_authorized=False,scenario_only=True)
    ops=[op('R',st['repair'],'retention / repair',st['media'],'DISCOVERY',st['operator'],st['repair'],'Confirm baseline and agree test scope'),
         op('M','Improve adoption depth: '+st['media'],'upsell / existing product',st['media'],'BLOCKED',st['sponsor'],pd[st['media']]['action'],'Repair and conservative marginal economics'),
         op('X','Evaluate '+st['cross_sell'],'cross-sell / adoption',st['cross_sell'],'DISCOVERY' if pd[st['cross_sell']]['state'] in ('DISCOVERY','FIX_FIRST') else 'BLOCKED',st['specialist'],pd[st['cross_sell']]['action'],'Fit, measurement and eligibility; no media assumption'),
         op('E','Conditional account expansion','incremental media',st['media'],'BLOCKED',st['economic_buyer'],'Revisit budget only after experiment and CFO review','Strict growth feasibility, downside margin, signed client approval')]
    ops[0].update(illustrative_same_spend_attributed_revenue_change_inr=delta,illustrative_same_spend_incremental_contribution_change_inr=profit,assumed_remediation_cost_inr=repair['remediation_cost'],conservative_post_repair_incremental_contribution_inr=full_repair['matched_baseline']['conservative']['hypothetical_incremental_contribution'],note='Counterfactual full-repair bundle, not standalone impact of this action; avoid double count.')
    ops[3].update(strict_feasible_hypothetical_incremental_media_inr=potential,unqualified_target_gap_inr=hypothetical_target_gap,note='Target gap is not opportunity value; excluded from weighted pipeline')
    return ops
def build(rows,aw,accounts,plans,findings,decisions,cases):
    weeks=reconcile_weekly(rows,aw,plans);out=[]
    for aid,a in sorted(accounts.items()):
        r=[r for r in rows if r['account_id']==aid];w=[r for r in weeks if r['account_id']==aid];f=[r for r in findings if r['account_id']==aid and r['week']>=10];p=plans[aid]
        ca=next(x for x in cases if x['account_id']==aid and x['mode']=='unverified')
        full=next(x for x in cases if x['account_id']==aid and x['mode']=='hypothetical_repair_pilot')
        fc=forecast(r,w,ca,dict(p,_cac=a['target_cac'],_cpa=a['target_cpa'],_roas=a['target_net_roas']))
        h=health(a,r,f,fc);st=STRATEGY[aid];targets={'ads_spend_inr':float(p['next_q_ads_revenue_target_inr']),'total_business_net_revenue_inr':float(p['next_q_business_net_revenue_target_inr']),'new_customers':float(p['next_q_new_customer_target'])}
        keys={'ads_spend_inr':'spend','total_business_net_revenue_inr':'total_business_net_revenue','new_customers':'new_customers'}
        comparison={s:{k:forecast_status(fc[s][v],targets[k]) for k,v in keys.items()} for s in SCENARIOS}
        historical={k:sum(x[k] for x in w) for k in targets}
        ops=pipeline(a,ca,full,[d for d in decisions if d['account_id']==aid],fc['base'],p)
        road=[dict(window='Days 1–30',owner=st['operator'],deliverable=st['repair'],success=st['measure'],gate='Baseline evidence agreed; no scale'),
              dict(window='Days 31–60',owner=st['sponsor'],deliverable='Run proposed controlled repair pilot / product discovery if approved',success='Validate primary outcome and guardrails after lag',gate='Pilot design, consent, economics, client approval'),
              dict(window='Days 61–90',owner=st['economic_buyer'],deliverable='Executive review: retain, reduce, reallocate or defer; qualify expansion only if evidence supports',success='Positive conservative incremental contribution; CPA/CAC/ROAS within thresholds; target gaps reviewed',gate='Experimental and finance approval; no actual spend authorization')]
        out.append(dict(account_id=aid,name=a['name'],objective=a['objective'],history=historical,historical_tracker=historical_tracker(w),next_quarter=dict(period='illustrative 13-week Q1 2027 plan; not actual calendar billing',targets=targets,actuals={k:target_status(None,v) for k,v in targets.items()},forecast=fc,forecast_vs_target=comparison,budget_ceiling=float(p['next_q_budget_ceiling_inr']),strict_growth_status=ca['strict']['status'],rolling_four_quarter_run_rate=dict(note='Four repetitions of Q1 scenario; no seasonality, churn or signed commitments modelled',targets={k:v*4 for k,v in targets.items()},forecasts={s:{k:fc[s][v]*4 for k,v in keys.items()} for s in SCENARIOS})),health=h,active_recent_diagnostic_counts=dict(Counter(x['rule'] for x in f)),opportunities=ops,stakeholders=dict(**st,cadence=[{'role':st['operator'],'meeting':'Weekly operational WBR','ask':st['measure']},{'role':st['sponsor'],'meeting':'Monthly business review','ask':'agree growth hypotheses and cross-functional priorities'},{'role':st['economic_buyer'],'meeting':'Quarterly executive review','ask':'approve economics and scope; no automatic expansion'},{'role':st['specialist'],'meeting':'Biweekly specialist working session','ask':'evidence and implementation gates'}]),roadmap_90_day=road,spend_authorized=False))
    # Largest downside exposure x risk; score depends on advertiser health, not quota alone.
    for x in out:
        h=x['health'];q=x['next_quarter'];exposure=max(0,x['history']['ads_spend_inr']-q['forecast']['downside']['spend'])
        x['prioritisation']=dict(retention_spend_exposure_inr=exposure,priority_score=(100-h['score'])+25*(exposure/max(1,x['history']['ads_spend_inr']))+30*('tracking_gap' in x['active_recent_diagnostic_counts']),reason='Risk severity plus relative downside media retention exposure and 30-point critical tracking escalation; relationship evidence unavailable')
    for rank,x in enumerate(sorted(out,key=lambda x:(-x['prioritisation']['priority_score'],x['account_id'])),1):x['prioritisation']['rank']=rank
    return out
def portfolio(accounts):
    targets={k:sum(x['next_quarter']['targets'][k] for x in accounts) for k in accounts[0]['next_quarter']['targets']}
    ops=[o for x in accounts for o in x['opportunities']]
    forecast={s:{k:sum(x['next_quarter']['forecast_vs_target'][s][k]['forecast'] for x in accounts) for k in targets} for s in SCENARIOS}
    return dict(targets=targets,actuals={k:None for k in targets},forecast=forecast,scenario_vs_target={s:{k:forecast_status(v,targets[k]) for k,v in vals.items()} for s,vals in forecast.items()},pipeline=dict(count=len(ops),by_stage=dict(Counter(o['stage'] for o in ops)),qualified_incremental_media_inr=sum(o['gross_incremental_media_inr'] for o in ops),weighted_incremental_media_inr=sum(o['weighted_incremental_media_inr'] for o in ops),booked_revenue_inr=sum(o['booked_revenue_inr'] for o in ops)),historical_media_spend_inr=sum(x['history']['ads_spend_inr'] for x in accounts),portfolio_downside_retention_exposure_inr=sum(x['prioritisation']['retention_spend_exposure_inr'] for x in accounts),note='Media spend is a simulation proxy for gross advertising billings, not Google recognized revenue; no commitments. Forecast is exposure not a recommended plan.')
def sql_reconciliation(accounts):
    db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE account_forecast(account_id TEXT, scenario TEXT, media REAL, business_net REAL, customers REAL, media_target REAL, business_target REAL, customer_target REAL, PRIMARY KEY(account_id,scenario))')
    db.execute('CREATE TABLE opportunities(opportunity_id TEXT PRIMARY KEY, account_id TEXT, stage TEXT, gross REAL, weighted REAL, booked REAL)')
    for a in accounts:
        q=a['next_quarter'];t=q['targets']
        for s,f in q['forecast'].items():db.execute('INSERT INTO account_forecast VALUES (?,?,?,?,?,?,?,?)',(a['account_id'],s,f['spend'],f['total_business_net_revenue'],f['new_customers'],t['ads_spend_inr'],t['total_business_net_revenue_inr'],t['new_customers']))
        for o in a['opportunities']:db.execute('INSERT INTO opportunities VALUES (?,?,?,?,?,?)',(o['opportunity_id'],a['account_id'],o['stage'],o['gross_incremental_media_inr'],o['weighted_incremental_media_inr'],o['booked_revenue_inr']))
    db.executescript((ROOT/'analytics/account_growth.sql').read_text())
    result=dict(forecast=[dict(r) for r in db.execute('SELECT * FROM consolidated_forecast ORDER BY scenario')],pipeline=[dict(r) for r in db.execute('SELECT * FROM consolidated_pipeline')]);db.close();return result
def run():
    rows=observations();ac={x['account_id']:x for x in read('advertisers.csv')};cs={x['campaign_id']:x for x in read('campaigns.csv')};plans={x['account_id']:x for x in read('quarterly_baseline_and_targets.csv')}
    f=row_findings(rows,cs,ac);d=decide(rows,ac,cs,f);cases=repair_cases()
    accounts=build(rows,read('account_week.csv'),ac,plans,f,d,cases);p=portfolio(accounts);sql=sql_reconciliation(accounts)
    obj=dict(simulation=True,accounts=accounts,portfolio=p,sql_reconciliation=sql)
    (RESULTS/'account_growth.json').write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
    ops=[o for a in accounts for o in a['opportunities']]
    fields=list(dict.fromkeys(k for o in ops for k in o))
    with (RESULTS/'account_pipeline.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=fields);writer.writeheader();writer.writerows(ops)
    return obj
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',choices=STRATEGY);parser.add_argument('--sandbox-transition',metavar='OP_ID:STAGE',help='Demonstrate hypothetical transition with synthetic evidence, never persists or approves spend');args=parser.parse_args();out=run()
    if args.sandbox_transition:
        try:
            oid,stage=args.sandbox_transition.split(':');op=next(o for a in out['accounts'] for o in a['opportunities'] if o['opportunity_id']==oid);demo=transition(op,stage,{k:True for k in REQUIRED.get(stage,())},simulation=True)
        except (ValueError,StopIteration) as exc:parser.error(str(exc) or 'unknown opportunity')
        print(json.dumps({'mode':'hypothetical nonpersistent stage demo','opportunity':demo},indent=2));raise SystemExit(0)
    print(json.dumps(next(a for a in out['accounts'] if a['account_id']==args.account) if args.account else out['portfolio'],indent=2,allow_nan=False))
