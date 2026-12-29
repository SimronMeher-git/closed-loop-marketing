"""Rule-based diagnostics; truth labels are never imported by this module."""
import argparse,csv,json,sqlite3
from data_quality import validate_rows,validate_windows,DataQualityError
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data';RESULTS=ROOT/'results'
NUMERIC={'week','spend_inr','impressions','clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers','ads_reported_conversions','ads_reported_value_inr','verified_gross_value_inr','verified_attributed_net_revenue_inr','verified_attributed_contribution_pre_ads_inr','eligible_impressions','lost_budget_impressions','lost_rank_impressions','feed_approval_rate','creative_coverage','frequency'}
FIELDS={'spend':'spend_inr','impressions':'impressions','clicks':'clicks','sessions':'landing_sessions','intents':'intent_events','outcomes':'verified_outcomes','new_customers':'verified_new_customers','reported':'ads_reported_conversions','reported_value':'ads_reported_value_inr','gross_value':'verified_gross_value_inr','net_revenue':'verified_attributed_net_revenue_inr','pre_ads_contribution':'verified_attributed_contribution_pre_ads_inr'}
def read(name):
    with (DATA/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def observations():
    try:
        rows=[{k:(float(v) if v else None) if k in NUMERIC else v for k,v in x.items()} for x in read('campaign_week_device.csv')]
    except (ValueError,TypeError) as e:raise DataQualityError(f'CSV numeric parse failure: {e}') from e
    cs={r['campaign_id']:r for r in read('campaigns.csv')};ac={r['account_id']:r for r in read('advertisers.csv')}
    return validate_rows(rows,full=True,campaigns=cs,accounts=ac)
def div(a,b):return a/b if a is not None and b not in (0,None) else None
def aggregate(rows):
    # Low-level metric calculator also rejects duplicates and invalid measures, including incomplete toy rows.
    import math
    seen=set()
    for r in rows:
        if all(k in r for k in ('campaign_id','week','device')):
            key=(r['campaign_id'],r['week'],r['device'])
            if key in seen:raise DataQualityError(f'duplicate observation: {key}')
            seen.add(key)
        for k in FIELDS.values():
            v=r.get(k)
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0:raise DataQualityError(f'invalid measure: {k}')
    t={k:sum(r[v] for r in rows) for k,v in FIELDS.items()}
    supported=[r for r in rows if r['eligible_impressions'] is not None]
    for k,v in [('eligible','eligible_impressions'),('served_eligible','impressions'),('lost_budget','lost_budget_impressions'),('lost_rank','lost_rank_impressions')]:
        t[k]=sum(r[v] for r in supported) if supported else None
    pairs={'ctr':('clicks','impressions'),'cpc':('spend','clicks'),'cvr':('outcomes','clicks'),'cpa':('spend','outcomes'),'cac':('spend','new_customers'),'reported_cpa':('spend','reported'),'reported_roas':('reported_value','spend'),'gross_roas':('gross_value','spend'),'net_roas':('net_revenue','spend'),'impression_share':('served_eligible','eligible'),'lost_budget_share':('lost_budget','eligible'),'lost_rank_share':('lost_rank','eligible'),'new_share':('new_customers','outcomes'),'session_rate':('sessions','clicks'),'intent_rate':('intents','sessions'),'intent_completion':('outcomes','intents')}
    t.update({k:div(t[a],t[b]) for k,(a,b) in pairs.items()})
    t['cpm']=div(t['spend']*1000,t['impressions']);t['contribution_after_ads']=t['pre_ads_contribution']-t['spend'];t['tracking_gap']=div(t['reported']-t['outcomes'],t['outcomes'])
    return t
def aggregations(rows):
    out=[dict(level='portfolio',entity='ALL',**aggregate(rows))]
    for level,key in [('account','account_id'),('campaign','campaign_id')]:
        groups=defaultdict(list)
        for r in rows:groups[r[key]].append(r)
        out.extend(dict(level=level,entity=k,**aggregate(v)) for k,v in sorted(groups.items()))
    return out
def sql_metrics(rows):
    validate_rows(rows)
    db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
    cols=list(rows[0]);db.execute('CREATE TABLE campaign_week_device ('+','.join(k+(' REAL' if k in NUMERIC else ' TEXT') for k in cols)+')')
    db.executemany('INSERT INTO campaign_week_device VALUES ('+','.join('?' for k in cols)+')',[[r[k] for k in cols] for r in rows])
    db.executescript((ROOT/'analytics/metrics.sql').read_text());output=[dict(r) for r in db.execute('SELECT * FROM metrics ORDER BY level,entity')];db.close();return output
def relative(current,base):return div(current,base) if current is not None else None
PLAYBOOK={
'budget_limited': dict(situation='Budget-limited campaigns',hypothesis='Budget suppresses eligible demand; profitability of the next unit of spend is unproven.',evidence='Eligible impression share and lost budget share; confirm campaign-level Google Ads status and marginal response.',action='Check marginal CPA and net ROAS, then propose a capped budget test only if profitability gates pass.',success='Lost budget share falls by ≥10 percentage points while CPA and net ROAS stay within targets.',priority=2),
'mobile_funnel':dict(situation='Rising CPA / weak conversion funnel',hypothesis='Mobile conversion deterioration is observed; traffic quality, landing experience, intent or checkout may explain it.',evidence='Compare mobile/desktop CVR, checkout event errors, device funnel and landing-page performance.',action='Localize funnel loss; test the affected stage only after reviewing event quality and matched device traffic.',success='Mobile conversion rate increases ≥15% relative to pre-test baseline with no desktop or margin deterioration.',priority=2),
'feed_quality':dict(situation='Poor product-feed quality',hypothesis='Reduced product eligibility may lower coverage and purchase volume.',evidence='Merchant Center item diagnostics, disapproval reasons, price and availability match.',action='Fix rejected items and refresh feed; confirm eligible products before raising Shopping budget.',success='Approval rate ≥95% and conversion rate recovers without breaching CPA target.',priority=1),
'brand_cost':dict(situation='Rising CPA / keyword cost pressure',hypothesis='Branded auction cost pressure or saturation; CPC alone cannot establish competitive cause.',evidence='Search terms, auction insights, brand incrementality holdout and CPC trend.',action='Review search terms and brand/nonbrand segmentation; test bid limits or reallocation.',success='CPC ≥10% lower with net revenue and new-customer volume protected.',priority=2),
'targeting_risk':dict(situation='Falling conversion volume',hypothesis='Lower click-to-booking quality may reflect targeting, serviceability, landing page or demand shift.',evidence='CRM booking outcomes, search terms, geo coverage, booking completion and service capacity.',action='Investigate serviceable locations and query relevance; exclude only evidenced poor traffic.',success='Verified booking CVR improves ≥15% and cost per completed booking remains within target.',priority=2),
'tracking_gap':dict(situation='Conversion tracking discrepancies',hypothesis='Reported conversions materially diverge from verified synthetic booking records.',evidence='Conversion action settings, transaction IDs, timestamps, offline imports and matching failure logs.',action='Reconcile IDs and import status; prevent scaling on unreliable signals; validate a test conversion.',success='Absolute reported-to-verified gap ≤5% in matched cohort after attribution lag.',priority=1),
'creative_fatigue':dict(situation='Creative fatigue',hypothesis='Higher frequency plus declining CTR and coverage may signal creative wear-out.',evidence='Creative-level reach, frequency, asset age, CTR and audience mix.',action='Refresh distinct creative assets and run an audience-balanced creative test.',success='CTR improves ≥15% relative; frequency falls or stabilises and downstream CAC is protected.',priority=2),
'trial_conversion':dict(situation='Declining customer acquisition',hypothesis='Intent-to-paid progression has weakened; trial onboarding, fit or pricing may be responsible.',evidence='Trial cohort activation, subscription events, source mix and payment failures.',action='Audit trial-to-paid journey; test onboarding with a holdout and retain capture of paid conversions.',success='Trial-to-paid rate improves ≥15% with no material refund or churn deterioration.',priority=2),
'rising_cpa':dict(situation='Rising CPA',hypothesis='Cost per outcome rose versus the reference window.',evidence='CPC, conversion rate, traffic mix and tracking reconciliation.',action='Decompose cost and conversion effects; validate root cause before changing bidding.',success='Verified CPA returns to target or improves ≥10% without volume loss.',priority=3),
'declining_roas':dict(situation='Declining ROAS',hypothesis='Net revenue per media rupee fell; check outcome value and efficiency.',evidence='Net order value, returns, commission, conversion volume and spend.',action='Prioritise value-based fixes and remove budget expansion until margin and ROAS recover.',success='Net ROAS reaches account target or improves ≥10%, with positive contribution.',priority=3),
'falling_volume':dict(situation='Falling conversion volume',hypothesis='Average weekly completed outcomes declined.',evidence='Spend, impressions, click-through rate, conversion rate and seasonality.',action='Check demand versus operational bottlenecks; validate with matched periods.',success='Weekly verified outcomes recover ≥10% with acceptable CPA.',priority=3),
'declining_acquisition':dict(situation='Declining customer acquisition',hypothesis='Average weekly verified new customers fell.',evidence='First-time buyer tagging, segment mix, audience saturation and CAC.',action='Validate new customer identification, then test prospecting against retention trade-offs.',success='New-customer volume grows ≥10% with CAC within account target.',priority=3)
}
def row_findings(rows,campaigns,accounts):
    validate_rows(rows,campaigns=campaigns,accounts=accounts);validate_windows(rows)
    groups=defaultdict(list)
    for r in rows:groups[(r['campaign_id'],r['device'])].append(r)
    baseline={k:aggregate([r for r in v if r['week']<=5]) for k,v in groups.items()}
    lookup={(r['campaign_id'],r['device'],r['week']):r for r in rows};findings=[]
    for r in rows:
        c=campaigns[r['campaign_id']];a=accounts[r['account_id']];key=(r['campaign_id'],r['device']);m=aggregate([r]);b=baseline[key]
        def add(rule,e):
            item=dict(account_id=r['account_id'],campaign_id=r['campaign_id'],week=int(r['week']),device=r['device'],rule=rule,signals=e,**PLAYBOOK[rule])
            item['evidence_status']='observed synthetic symptom; underlying cause unconfirmed'
            if rule=='mobile_funnel':
                intent=relative(m['intent_rate'],b['intent_rate']);completion=relative(m['intent_completion'],b['intent_completion'])
                item['signals'].update(intent_rate_ratio=intent,intent_completion_ratio=completion)
                item['suspected_stage']='pre-intent' if intent is not None and intent<.85 and completion is not None and completion>=.90 else 'post-intent' if completion is not None and completion<.85 and intent is not None and intent>=.90 else 'mixed or unresolved'
                item['action']='Investigate '+item['suspected_stage']+' deterioration; confirm with event-level QA and matched traffic before choosing a controlled intervention.'
            findings.append(item)
        if m['lost_budget_share'] is not None and m['lost_budget_share']>=.30 and m['impression_share']<=.65:add('budget_limited',{'lost_budget_share':m['lost_budget_share'],'impression_share':m['impression_share']})
        if r['week']<=5:continue
        cv=relative(m['cvr'],b['cvr']);cp=relative(m['cpc'],b['cpc']);ct=relative(m['ctr'],b['ctr']);ic=relative(m['intent_completion'],b['intent_completion'])
        if r['feed_approval_rate'] is not None and r['feed_approval_rate']<.85:add('feed_quality',{'approval':r['feed_approval_rate']})
        if r['device']=='mobile' and a['primary_outcome']=='net fulfilled order' and c['funnel_stage']=='conversion' and cv is not None and cv<=.80:
            peer=lookup.get((r['campaign_id'],'desktop',r['week']))
            pr=relative(aggregate([peer])['cvr'],baseline[(r['campaign_id'],'desktop')]['cvr']) if peer else None
            if pr is not None and pr>=.85 and (r['feed_approval_rate'] is None or r['feed_approval_rate']>=.85):add('mobile_funnel',{'mobile_cvr_ratio':cv,'desktop_cvr_ratio':pr})
        if c['product']=='Search' and 'Brand' in c['campaign'] and cp is not None and cp>=1.15:add('brand_cost',{'cpc_ratio':cp})
        if a['primary_outcome']=='completed paid booking' and c['product']=='Search' and cv is not None and cv<=.82:add('targeting_risk',{'cvr_ratio':cv})
        if m['outcomes']>=10 and abs(m['tracking_gap'])>=.15:add('tracking_gap',{'relative_gap':m['tracking_gap'],'verified':m['outcomes'],'reported':m['reported']})
        if r['frequency'] is not None and r['frequency']>=3.2 and r['creative_coverage']<=.60 and ct is not None and ct<=.85:add('creative_fatigue',{'frequency':r['frequency'],'asset_coverage':r['creative_coverage'],'ctr_ratio':ct})
        if a['primary_outcome']=='first paid subscription' and ic is not None and ic<=.82 and cv is not None and cv<=.88:add('trial_conversion',{'intent_completion_ratio':ic,'cvr_ratio':cv})
    return findings
def campaign_review(rows,campaigns,accounts):
    validate_rows(rows,campaigns=campaigns,accounts=accounts);validate_windows(rows,required_weeks=list(range(1,6))+list(range(10,14)))
    groups=defaultdict(list)
    for r in rows:groups[r['campaign_id']].append(r)
    output=[]
    for cid,rs in sorted(groups.items()):
        a=accounts[campaigns[cid]['account_id']];b=aggregate([r for r in rs if r['week']<=5]);m=aggregate([r for r in rs if r['week']>=10]);trends={k:relative(m[k],b[k]) for k in ['cpa','net_roas','cvr','cpc']}
        trends.update(outcomes=relative(m['outcomes']/4,b['outcomes']/5),new_customers=relative(m['new_customers']/4,b['new_customers']/5))
        alerts=[]
        for rule,k,bound,up in [('rising_cpa','cpa',1.15,True),('declining_roas','net_roas',.85,False),('falling_volume','outcomes',.85,False),('declining_acquisition','new_customers',.85,False)]:
            v=trends[k]
            if v is not None and (v>=bound if up else v<=bound):alerts.append(dict(rule=rule,ratio=v,**PLAYBOOK[rule]))
        # Opportunity is a scenario based on restoring the earlier CVR at observed recent clicks, not causal or forecast.
        gap=max(0,(b['cvr'] or 0)*m['clicks']-m['outcomes'])
        units=round(gap,2);value=units*float(a['order_value'])*float(a['revenue_share'])
        output.append(dict(account_id=a['account_id'],campaign_id=cid,campaign=campaigns[cid]['campaign'],product=campaigns[cid]['product'],reference=b,recent=m,trend_ratios=trends,alerts=alerts,reference_cvr_recovery_outcomes=units,reference_cvr_recovery_net_value_inr=round(value,2),reference_cvr_recovery_pre_ads_contribution_inr=round(value*float(a['variable_margin']),2),target_cpa=float(a['target_cpa']),target_cac=float(a['target_cac']),target_net_roas=float(a['target_net_roas'])))
    return output
def run():
    rows=observations();cs={r['campaign_id']:r for r in read('campaigns.csv')};ac={r['account_id']:r for r in read('advertisers.csv')}
    metrics=aggregations(rows)
    for m in metrics:
        if m['level']=='account':
            a=ac[m['entity']];m['ltv_12m_contribution']=float(a['ltv_12m_contribution']);m['ltv_cac']=div(m['ltv_12m_contribution'],m['cac'])
    findings=row_findings(rows,cs,ac);review=campaign_review(rows,cs,ac)
    RESULTS.mkdir(exist_ok=True)
    for name,obj in [('metrics.json',metrics),('sql_metrics.json',sql_metrics(rows)),('row_findings.json',findings),('campaign_review.json',review),('troubleshooting_playbook.json',PLAYBOOK)]:
        (RESULTS/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(f'{len(metrics)} KPI summaries | {len(findings)} row findings | {len(review)} campaign reviews | {sum(len(r["alerts"]) for r in review)} campaign trend alerts')
    return metrics,findings,review
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--situation',choices=sorted(PLAYBOOK));p.add_argument('--account',choices=['A01','A02','A03','A04']);args=p.parse_args()
    m,f,r=run()
    if args.situation:
        print(json.dumps({'playbook':PLAYBOOK[args.situation],'matching_findings':[x for x in f if x['rule']==args.situation and (not args.account or x['account_id']==args.account)],'matching_campaign_alerts':[dict(campaign_id=x['campaign_id'],alert=a) for x in r if not args.account or x['account_id']==args.account for a in x['alerts'] if a['rule']==args.situation]},indent=2))
    elif args.account:print(json.dumps([x for x in m if x['level']=='account' and x['entity']==args.account],indent=2))
