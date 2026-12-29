"""Evidence-grounded, deterministic account advisor. No LLM, API, live campaigns, or actual authorization."""
import argparse,hashlib,json,math
from collections import Counter
from diagnostics import ROOT,RESULTS,observations,read,aggregate,row_findings,campaign_review,PLAYBOOK
from product_strategy import decide
from account_growth import run as growth_run
from experiments import run as experiment_run
from measurement import run as measurement_run
RULE_PRODUCT={'tracking_gap':'GA4 / conversion measurement','mobile_funnel':'GA4 / conversion measurement','feed_quality':'Shopping','brand_cost':'Search','targeting_risk':'Search','creative_fatigue':'YouTube','trial_conversion':'GA4 / conversion measurement','budget_limited':'Search','rising_cpa':'Search','declining_roas':'Search','falling_volume':'Search','declining_acquisition':'NCA lifecycle goal'}
REPAIR_RULES=('tracking_gap','mobile_funnel','feed_quality','brand_cost','targeting_risk','creative_fatigue','trial_conversion')
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(v):return hashlib.sha256(canonical(v).encode()).hexdigest()
def unique(items,key):
    out={}
    for x in items:
        k=key(x)
        if k in out:raise ValueError('duplicate source key '+str(k))
        out[k]=x
    return out
def entity_id(aid,key):return aid+'-'+key.upper().replace('_','-')
def rank_score(account,affected_spend,value,account_spend,account_revenue):
    """Transparent 0–100 within-tier commercial ranking, NOT learned or a probability."""
    risk=100-account['health']['score']
    if not 0<=risk<=100 or min(affected_spend,value,account_spend,account_revenue)<0:raise ValueError('invalid ranking source')
    spend_share=min(1,affected_spend/account_spend) if account_spend else 0
    recovery_share=min(1,value/account_revenue) if account_revenue else 0
    score=round(.40*risk+30*spend_share+30*recovery_share,4)
    return dict(score=score,health_risk_points=.4*risk,spend_exposure_points=30*spend_share,cvr_sensitivity_points=30*recovery_share,method='40% account-health risk + 30% recent exposed spend share + 30% recent noncausal CVR-recovery sensitivity share; tier dominates score')
def evidence_ref(file,selector,metric,value):
    return dict(file=file,selector=selector,metric=metric,value=value)
def repair_kpi(rule,rows):
    # Relevant recent scoped metric and target criterion, not a prediction.
    if rule=='mobile_funnel':rows=[r for r in rows if r['device']=='mobile']
    m=aggregate(rows)
    if rule=='feed_quality':
        rates=[r['feed_approval_rate'] for r in rows if r['feed_approval_rate'] is not None]
        cur=sum(rates)/len(rates) if rates else None
        return dict(metric='Mean row feed approval (unweighted; item counts unavailable)',current=cur,target=.95,direction='at_least',unit='fraction')
    if rule=='tracking_gap':
        cur=abs(m['tracking_gap']) if m['tracking_gap'] is not None else None
        return dict(metric='Absolute reported vs verified conversion gap in affected campaigns',current=cur,target=.05,direction='at_most',unit='fraction')
    if rule=='brand_cost':
        return dict(metric='CPC',current=m['cpc'],target=m['cpc']*.9 if m['cpc'] is not None else None,direction='at_most',unit='INR')
    metric={'mobile_funnel':'cvr','targeting_risk':'cvr','creative_fatigue':'ctr','trial_conversion':'intent_completion'}[rule];cur=m[metric]
    return dict(metric=metric,current=cur,target=min(1,cur*1.15) if cur is not None else None,direction='at_least',unit='fraction')
def build(rows,accounts,campaigns,findings,reviews,decisions,growth,measure,experiments):
    """Pure planning logic. Reject mismatched or duplicate inputs; never infer platform eligibility."""
    dmap=unique(decisions,lambda d:(d['account_id'],d['product']));rmap=unique(reviews,lambda r:r['campaign_id'])
    gmap=unique(growth['accounts'],lambda a:a['account_id']);mmap=unique(measure['accounts'],lambda a:a['account_id'])
    xmap=unique(experiments['proposed_experiments'],lambda e:e['experiment_id'])
    if set(gmap)!=set(accounts) or set(mmap)!=set(accounts) or set(rmap)!=set(campaigns):raise ValueError('source account or campaign coverage mismatch')
    if any(f['campaign_id'] not in campaigns or campaigns[f['campaign_id']]['account_id']!=f['account_id'] or f['rule'] not in PLAYBOOK for f in findings):raise ValueError('invalid finding linkage')
    if any(r['account_id']!=campaigns[cid]['account_id'] for cid,r in rmap.items()):raise ValueError('review campaign linkage mismatch')
    if experiments['actual_experiments_executed']!=0 or any(x['status']!='PROPOSED_NOT_EXECUTED' for x in xmap.values()):raise ValueError('unexpected experiment provenance')
    if any(d['spend_authorized'] for d in decisions) or any(g['spend_authorized'] for g in gmap.values()):raise ValueError('unauthorized source state')
    recs=[];summaries=[]
    for aid,a in sorted(accounts.items()):
        g=gmap[aid];m=mmap[aid];q=g['next_quarter'];fc=q['forecast']['base'];down=q['forecast']['downside'];st=g['stakeholders']
        rr=[r for r in rows if r['account_id']==aid and r['week']>=10];tot=aggregate(rr)
        f=[x for x in findings if x['account_id']==aid and x['week']>=10]
        rv=[r for r in reviews if r['account_id']==aid];cid_all=sorted(r['campaign_id'] for r in rv)
        # Primitive evidence is recomputed, with upstream references; no synthetic fixture result may be used as advertiser evidence.
        track=any(x['rule']=='tracking_gap' for x in f) or m['tracking_reconciliation']['status']!='WITHIN_ILLUSTRATIVE_THRESHOLD'
        active_repairs=[k for k in REPAIR_RULES if any(x['rule']==k for x in f)]
        if track and 'tracking_gap' not in active_repairs:active_repairs.insert(0,'tracking_gap')
        hold= q['strict_growth_status']!='OPTIMAL_GRID' or not down['guardrail_pass'] or track
        def rec(key,title,tier,kind,product,cids,action,why,evidence,expected,owner,due,dependencies=(),hypothesis=None,exposure_scoped=True):
            owned=[rmap[cid] for cid in cids]
            if any(r['account_id']!=aid for r in owned):raise ValueError('cross-account recommendation')
            spend=sum(r['recent']['spend'] for r in owned)
            sens=sum(r['reference_cvr_recovery_net_value_inr'] for r in owned) if exposure_scoped else 0
            pd=dmap[(aid,product)] if product else None
            rank=rank_score(g,spend,sens,tot['spend'],tot['net_revenue'])
            obj=dict(recommendation_id=entity_id(aid,key),account_id=aid,title=title,tier=tier,kind=kind,product=product,product_readiness=pd['state'] if pd else 'NOT_APPLICABLE',commercial_problem=why,root_cause_hypothesis=hypothesis,action=action,evidence=evidence,expected_outcome=expected,owner=owner,due_day=due,dependencies=list(dependencies),campaign_ids=list(cids),affected_products=sorted({campaigns[c]['product'] for c in cids}),product_fit=pd['fit'] if pd else None,product_sources=pd['sources'] if pd else [],product_risks=pd['risks'] if pd else [],product_blockers=pd['blockers'] if pd else [],product_measurement=pd['measurement'] if pd else None,product_stage=pd['stage'] if pd else None,ranking=rank,commercial_exposure=dict(recent_4week_media_spend_inr=spend,reference_cvr_recovery_net_value_sensitivity_inr=sens,scope='Whole affected campaigns, not isolated action impact; not incremental revenue, overlapping across recommendations; never sum.',is_additive=False),status='PROPOSED',spend_authorized=False,incremental_media_requested_inr=0,scenario_only=True,evidence_status='Synthetic observed signals / illustrative scenario; root cause and efficacy unconfirmed',experiment_status='PROPOSED_NOT_EXECUTED')
            recs.append(obj);return obj
        # One account-level spend decision: no expansion based on quota or modeled exposure.
        rec('budget-decision','Protect advertiser economics before expansion' if hold else 'Review conditional budget feasibility',0 if hold else 2,'COMMERCIAL_GATE',None,cid_all,'Do not seek incremental media; review retain/reallocate/reduce scenarios with CFO after measurement and experiments.' if hold else 'Review certified scenario with finance and experiment owner; no budget authorization.', 'Quarterly target gap is not a qualified opportunity; conservative economics have priority.',
            [evidence_ref('results/account_growth.json',aid,'forecast_base_media_inr',fc['spend']),evidence_ref('results/account_growth.json',aid,'forecast_media_gap_inr',q['forecast_vs_target']['base']['ads_spend_inr']['gap']),evidence_ref('results/account_growth.json',aid,'downside_incremental_contribution_inr',down['hypothetical_incremental_contribution']),evidence_ref('results/account_growth.json',aid,'strict_growth_status',q['strict_growth_status'])],
            dict(metric='Conservative incremental contribution; verified CPA/CAC/ROAS',criterion='Nonnegative conservative hypothetical incremental contribution AND efficiency targets AND strict growth feasibility AND measured test evidence before commercial review',baseline=down['hypothetical_incremental_contribution'],baseline_unit='INR; hypothetical next quarter',forecast=None,approval='Economic buyer + client measurement owner'),st['economic_buyer'],7,exposure_scoped=False)
        for rule in active_repairs:
            fs=[x for x in f if x['rule']==rule];cids=sorted({x['campaign_id'] for x in fs}) if fs else cid_all
            product=RULE_PRODUCT[rule]
            # Creative fatigue may affect Demand Gen; use actual affected product if relevant.
            if rule=='creative_fatigue':
                products=Counter(campaigns[c]['product'] for c in cids);product=sorted(products,key=lambda p:(-products[p],p))[0]
            play=PLAYBOOK[rule]
            evid=[evidence_ref('results/row_findings.json',dict(account=aid,rule=rule,weeks=[10,13]),'flag_count',len(fs))]
            # Representative numeric signals include exact week/device and campaign; not fabricated confidence score.
            for ex in sorted(fs,key=lambda x:(-x['week'],x['campaign_id'],x['device']))[:3]:
                evid.append(evidence_ref('results/row_findings.json',dict(campaign=ex['campaign_id'],week=ex['week'],device=ex['device'],rule=rule),'signals',ex['signals']))
            for cid in cids:
                row=rmap[cid]
                evid.append(evidence_ref('results/campaign_review.json',cid,'recent_and_reference_metrics',{'recent_cpa':row['recent']['cpa'],'recent_cvr':row['recent']['cvr'],'reference_cvr':row['reference']['cvr'],'trend_ratios':row['trend_ratios'],'trend_alerts':[x['rule'] for x in row['alerts']]}))
            if rule=='tracking_gap':evid.append(evidence_ref('results/measurement.json',aid,'reported_vs_verified_gap',m['tracking_reconciliation']['relative_reported_vs_verified_gap']))
            expid=aid+'-R';exp=xmap[expid];matches={'A01':'mobile_funnel','A02':'feed_quality','A03':'targeting_risk','A04':'trial_conversion'}
            kpi=repair_kpi(rule,[r for r in rr if r['campaign_id'] in cids]);evid.append(evidence_ref('data/campaign_week_device.csv',dict(campaign_ids=cids,weeks=[10,13]),'computed_repair_kpi',kpi))
            expected=dict(metric=play['situation'],criterion=play['success'],numeric_acceptance_target=kpi,baseline='See evidence: recent scoped KPI, weeks 10–13 vs reference 1–5',forecast=None,approval='Client operational owner + measurement specialist; no scale until profit and test evidence',experiment_id=expid if matches[aid]==rule else None,experiment_link_status='Linked proposal only; not executed' if matches[aid]==rule else 'Separate diagnostic or proposed test required')
            # Cross-account tracking hold dependency; account-specific linked experiment cannot clear it automatically.
            deps=[] if rule=='tracking_gap' else [entity_id(aid,'tracking_gap')] if track else []
            rec(rule,play['situation'],0 if rule=='tracking_gap' else 1,'REPAIR',product,cids,play['action']+' Confirm the symptom before testing; preserve existing spend controls.',play['hypothesis'],evid,expected,st['operator'] if rule!='tracking_gap' else st['specialist'],7 if rule=='tracking_gap' else 30,deps,play['hypothesis'])
        # Only uncompensated symptoms get a distinct investigation; alerts on repair campaigns remain evidence of repair.
        repair_covered={cid for r in recs if r['account_id']==aid and r['kind']=='REPAIR' for cid in r['campaign_ids']}
        leftovers=[r for r in rv if r['alerts'] and r['campaign_id'] not in repair_covered]
        if leftovers:
            evidence=[evidence_ref('results/campaign_review.json',r['campaign_id'],'trend_alerts',r['alerts']) for r in leftovers]
            rec('unresolved-trends','Investigate residual performance declines',1,'DIAGNOSTIC',None,sorted(r['campaign_id'] for r in leftovers),'Decompose CPA/ROAS and demand changes; confirm targeting, outcome quality and tracking before interventions.','Unexplained campaign alerts not already covered by the repair queue.',evidence,dict(metric='CPA, ROAS, outcome pacing',criterion='Return to target or improve ≥10% without volume or contribution loss',baseline='Campaign reference vs recent trend ratios',forecast=None),st['operator'],30,[entity_id(aid,'tracking_gap')] if track else [],'Cause not established')
        budget_fs=[x for x in f if x['rule']=='budget_limited']
        if budget_fs:
            cids=sorted({x['campaign_id'] for x in budget_fs});product=campaigns[cids[0]]['product']
            rec('budget-limited','Investigate lost impression share without raising spend',2,'DIAGNOSTIC',product,cids,PLAYBOOK['budget_limited']['action']+' No additional budget now.',PLAYBOOK['budget_limited']['hypothesis'],
                [evidence_ref('results/row_findings.json',dict(account=aid,rule='budget_limited',weeks=[10,13]),'flag_count',len(budget_fs))]+[evidence_ref('results/campaign_review.json',cid,'recent_lost_budget_share',rmap[cid]['recent']['lost_budget_share']) for cid in cids],dict(metric='Lost budget impression share',criterion=PLAYBOOK['budget_limited']['success'],baseline='Recent eligible impression metrics',forecast=None),st['operator'],45,[entity_id(aid,'budget-decision')],exposure_scoped=False)
        # One adoption recommendation from Phase 6, not a claim of live deployment.
        for op in g['opportunities']:
            if op['type'] not in ('upsell / existing product','cross-sell / adoption'):continue
            p=op['product'];pd=dmap[(aid,p)]
            if pd['state']=='NOT_FIT':continue
            active=[r['campaign_id'] for r in rv if r['product']==p]
            deps=[entity_id(aid,'budget-decision')]+[entity_id(aid,k) for k in active_repairs]
            rec('adoption-'+op['opportunity_id'].split('-')[-1],op['title'],2,'PRODUCT_DISCOVERY',p,active,op['next_action']+' Discovery/implementation planning only; do not activate media.',pd['reason'],
                [evidence_ref('results/product_decisions.json',dict(account=aid,product=p),'decision_state',pd['state']),evidence_ref('results/product_decisions.json',dict(account=aid,product=p),'product_evidence',pd['evidence']),evidence_ref('results/account_growth.json',op['opportunity_id'],'pipeline_stage',op['stage'])],
                dict(metric=pd['kpis'],criterion='Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised',baseline=pd['evidence']['product_metrics'],forecast=None),op['owner'],op['expected_decision_day'],deps,exposure_scoped=False)
        # Independent holdout planning; no fixture used as an actual result.
        exp=xmap[aid+'-L']
        rec('lift-plan','Design incrementality holdout',3,'EXPERIMENT_DESIGN','GA4 / conversion measurement',[], 'Confirm eligible population, control/treatment split, outcome lag and platform access. Draft preregistration; do not launch.',exp['hypothesis'],
            [evidence_ref('results/experiments.json',exp['experiment_id'],'planned_independent_n_per_arm',exp['independent_unit_n_per_arm']),evidence_ref('results/experiments.json',exp['experiment_id'],'control_rate_proxy',exp['control_rate_proxy']),evidence_ref('results/measurement.json',aid,'break_even_incremental_fraction',m['attribution_sensitivity']['break_even_incremental_fraction'])],
            dict(metric=exp['primary'],criterion=exp['guardrails'],baseline='Click-derived planning proxy only',forecast=None,experiment_id=exp['experiment_id']),st['specialist'],60,[entity_id(aid,'budget-decision')]+([entity_id(aid,'tracking_gap')] if track else []),exposure_scoped=False)
        summaries.append(dict(account_id=aid,name=a['name'],objective=a['objective'],health=g['health'],account_priority=g['prioritisation']['rank'],forecast_media_target_gap_inr=q['forecast_vs_target']['base']['ads_spend_inr']['gap'],downside_hypothetical_incremental_contribution_inr=down['hypothetical_incremental_contribution'],decision='HOLD_INCREMENTAL_MEDIA' if hold else 'REVIEW_CONDITIONAL_FEASIBILITY',stakeholder=st['sponsor'],account_plan='Keep client economics and verified outcomes ahead of media quota; consult owner and review at WBR/MBR/QBR.'))
    ids=unique(recs,lambda r:r['recommendation_id'])
    for r in recs:
        if any(d not in ids or ids[d]['account_id']!=r['account_id'] or d==r['recommendation_id'] for d in r['dependencies']):raise ValueError('invalid recommendation dependency')
    ordered=sorted(recs,key=lambda r:(r['tier'],0 if r['recommendation_id'].endswith('-TRACKING-GAP') else 1,-r['ranking']['score'],r['recommendation_id']))
    for i,r in enumerate(ordered,1):r['portfolio_rank']=i
    for a in summaries:
        owned=[r for r in ordered if r['account_id']==a['account_id']]
        for i,r in enumerate(owned,1):r['account_rank']=i
        a['top_actions']=[r['recommendation_id'] for r in owned[:3]]
        a['recommended_incremental_media_inr']=sum(r['incremental_media_requested_inr'] for r in owned)
    payload=dict(engine='Deterministic rule-based analytical advisor; no integrated LLM',simulation=True,accounts=summaries,recommendations=ordered,portfolio=dict(count=len(ordered),by_kind=dict(Counter(r['kind'] for r in ordered)),by_tier=dict(Counter(str(r['tier']) for r in ordered)),incremental_media_requested_inr=0,spend_authorized=False,warning='Overlapping exposures are not additive; no actual experiment results.'))
    payload['snapshot_id']=digest(payload)
    return payload
def run():
    rows=observations();accounts={a['account_id']:a for a in read('advertisers.csv')};campaigns={c['campaign_id']:c for c in read('campaigns.csv')}
    f=row_findings(rows,campaigns,accounts);r=campaign_review(rows,campaigns,accounts);d=decide(rows,accounts,campaigns,f)
    # Refresh named evidence artifacts directly from the same inputs rather than using stale prior derived files.
    for name,obj in [('row_findings',f),('campaign_review',r),('product_decisions',d)]:
        (RESULTS/(name+'.json')).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
    g=growth_run();m=measurement_run();x=experiment_run()
    payload=build(rows,accounts,campaigns,f,r,d,g,m,x)
    payload.pop('snapshot_id')
    paths=[ROOT/'data'/name for name in ('advertisers.csv','campaigns.csv','campaign_week_device.csv','account_week.csv','quarterly_baseline_and_targets.csv','synthetic_segment_breakdown.csv')]
    paths += [RESULTS/(name+'.json') for name in ('row_findings','campaign_review','product_decisions','account_growth','measurement','experiments')]
    payload['source_manifest']=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in paths]
    payload['snapshot_id']=digest(payload)
    (RESULTS/'advisor.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    return payload
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--account',choices=('A01','A02','A03','A04'));args=p.parse_args();out=run()
    print(json.dumps({'account':next(a for a in out['accounts'] if a['account_id']==args.account),'recommendations':[r for r in out['recommendations'] if r['account_id']==args.account]} if args.account else out['portfolio'],indent=2))
