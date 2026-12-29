"""Fail-closed validation for the synthetic campaign-week-device data contract."""
from datetime import date,timedelta
import math
class DataQualityError(ValueError):pass
REQUIRED_NUMERIC={'week','spend_inr','impressions','clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers','ads_reported_conversions','ads_reported_value_inr','verified_gross_value_inr','verified_attributed_net_revenue_inr','verified_attributed_contribution_pre_ads_inr'}
COUNTS={'week','impressions','clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers','ads_reported_conversions','eligible_impressions','lost_budget_impressions','lost_rank_impressions'}
OPTIONAL={'eligible_impressions','lost_budget_impressions','lost_rank_impressions','feed_approval_rate','creative_coverage','frequency'}
STRINGS={'account_id','campaign_id','week_start','device'}
def validate_rows(rows,full=False,campaigns=None,accounts=None):
    """Validate individual cells and unique grain; full validates reference and recent completeness."""
    seen=set()
    for i,r in enumerate(rows):
        def fail(msg):raise DataQualityError(f'row {i+1}: {msg}')
        if not (REQUIRED_NUMERIC|OPTIONAL|STRINGS)<=set(r):fail('required fields missing')
        for k in STRINGS:
            if not isinstance(r[k],str) or not r[k]:fail(f'invalid {k}')
        for k in REQUIRED_NUMERIC|OPTIONAL:
            v=r[k]
            if k in OPTIONAL and v is None:continue
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0:fail(f'invalid {k}: expected finite nonnegative number')
            if k in COUNTS and v!=int(v):fail(f'noninteger {k}')
        if r['week'] not in range(1,14) or r['device'] not in ('mobile','desktop'):fail('invalid week/device')
        try:actual=date.fromisoformat(r['week_start'])
        except ValueError:fail('invalid week_start')
        if actual!=date(2026,9,28)+timedelta(weeks=int(r['week'])-1):fail('week_start does not match week')
        key=(r['campaign_id'],r['week'],r['device'])
        if key in seen:fail(f'duplicate observation {key}')
        seen.add(key)
        funnel=[r[k] for k in ('impressions','clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers')]
        if funnel!=sorted(funnel,reverse=True):fail('invalid funnel counts')
        eligible=[r[k] for k in ('eligible_impressions','lost_budget_impressions','lost_rank_impressions')]
        if any(x is not None for x in eligible):
            if any(x is None for x in eligible) or eligible[0]!=r['impressions']+eligible[1]+eligible[2]:fail('auction counts do not reconcile')
        for k in ('feed_approval_rate','creative_coverage'):
            if r[k] is not None and r[k]>1:fail(f'{k} outside [0,1]')
        if campaigns is not None:
            c=campaigns.get(r['campaign_id'])
            if not c or c['account_id']!=r['account_id']:fail('invalid campaign/account foreign key')
            if (eligible[0] is not None)!=(c['product'] in ('Search','Shopping')):fail('auction scope invalid')
            if (r['feed_approval_rate'] is not None)!=(c['product']=='Shopping'):fail('feed scope invalid')
        if accounts is not None:
            a=accounts.get(r['account_id'])
            if not a:fail('unknown account')
            checks=[('verified_gross_value_inr',r['verified_outcomes']*float(a['order_value'])),('ads_reported_value_inr',r['ads_reported_conversions']*float(a['order_value'])),('verified_attributed_net_revenue_inr',r['verified_gross_value_inr']*float(a['revenue_share'])),('verified_attributed_contribution_pre_ads_inr',r['verified_attributed_net_revenue_inr']*float(a['variable_margin']))]
            for k,expected in checks:
                if abs(r[k]-expected)>.011:fail(f'{k} does not reconcile')
    if full:
        if campaigns is None:raise DataQualityError('full validation needs campaign registry')
        expected={(cid,w,d) for cid in campaigns for w in range(1,14) for d in ('mobile','desktop')}
        if seen!=expected:raise DataQualityError(f'incomplete campaign grid: {len(expected-seen)} missing, {len(seen-expected)} unexpected')
    return rows
def validate_windows(rows,required_weeks=range(1,6)):
    groups={}
    for r in rows:groups.setdefault((r['campaign_id'],r['device']),set()).add(r['week'])
    if not groups:raise DataQualityError('no observations')
    missing=[k for k,v in groups.items() if not set(required_weeks)<=v]
    if missing:raise DataQualityError(f'required reference/review weeks missing: {missing[:3]} ({len(missing)} groups)')
