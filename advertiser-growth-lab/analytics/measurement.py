"""Phase 7: auditable aggregate funnel, audience segmentation and measurement QA.
All records are synthetic; no GA4 API, Ads API or actual user-level records.
"""
import json, math, sqlite3
from collections import defaultdict
from diagnostics import ROOT, RESULTS, observations, aggregate, read, div
STAGES=('clicks','landing_sessions','intent_events','verified_outcomes','verified_new_customers')
SOURCE={'events':'https://support.google.com/analytics/answer/9267735','attribution':'https://support.google.com/analytics/answer/10597962','lift':'https://support.google.com/google-ads/answer/12005564','offline':'https://support.google.com/google-ads/answer/15479486','experiment':'https://support.google.com/google-ads/answer/16856494','key_events':'https://support.google.com/analytics/answer/10607798'}
CONFIG={
'A01':dict(events=[('view_item','item_id, currency, value'),('add_to_cart','items, currency, value'),('begin_checkout','items, currency, value'),('purchase','transaction_id, items, currency, value'),('refund','transaction_id, currency, value')],primary='Net fulfilled order in reconciled commerce ledger; purchase key event only when verified; adjust cancelled/refunded value in downstream ledger',secondary='view_item / add_to_cart / begin_checkout',identity='Merchant first-paid-order flag; consented pseudonymous customer join',dedup='transaction_id',metric='Net fulfilled purchase per eligible assigned user',lag_days=14,owner='Ecommerce lead + measurement specialist'),
'A02':dict(events=[('view_item','item_id, currency, value'),('add_to_cart','items, currency, value'),('begin_checkout','items, currency, value'),('purchase','transaction_id, items, currency, value'),('refund','transaction_id, currency, value')],primary='Completed order; GA4 purchase value follows documented commerce definition; separate commission-value conversion for bidding only after validation',secondary='view_item / add_to_cart / begin_checkout',identity='Marketplace first completed buyer flag from CRM, not seller or GMV',dedup='transaction_id',metric='Completed first-buyer order per eligible assigned user',lag_days=21,owner='Catalog/growth lead + finance + measurement specialist'),
'A03':dict(events=[('generate_lead','lead_source; no PII'),('qualify_lead','qualification_state'),('close_convert_lead','conversion status; non-PII booking reference'),('booking_paid','custom event: booking_id, net revenue, currency')],primary='Completed paid booking imported from CRM; enhanced conversions for leads via supported consented path; deduplicate primary action',secondary='generate_lead / qualify_lead / booking_requested (custom)',identity='First completed booking by CRM customer; do not send raw email, phone or name to GA4',dedup='booking_id',metric='Completed paid booking per eligible assigned user',lag_days=21,owner='CRM/analytics lead + measurement specialist'),
'A04':dict(events=[('sign_up','method'),('trial_start','custom event: trial plan'),('lesson_complete','custom event: course cohort'),('purchase','transaction_id, currency, value, items'),('refund','transaction_id, currency, value')],primary='First paid invoice only for acquisition; recurring invoices separately labelled in business ledger; do not bid on duplicated primary events',secondary='sign_up / trial_start / lesson_complete',identity='Billing first-paid subscriber flag; renewal cohort tracked separately',dedup='transaction_id / invoice_id',metric='First paid subscription per eligible assigned trial user',lag_days=28,owner='Product and billing analytics lead')}
def funnel(counts):
    values=[counts[k] for k in STAGES]
    if any(not math.isfinite(v) or v<0 or int(v)!=v for v in values) or any(a<b for a,b in zip(values,values[1:])):raise ValueError('invalid aggregate stage counts')
    return dict(counts=dict(zip(STAGES,values)),step_rates={b:div(y,x) for (a,b),(x,y) in zip(zip(STAGES[:4],STAGES[1:4]),zip(values[:4],values[1:4]))},step_dropoffs={b:div(x-y,x) for (a,b),(x,y) in zip(zip(STAGES[:4],STAGES[1:4]),zip(values[:4],values[1:4]))},click_to_outcome=div(values[3],values[0]),new_outcome_share=div(values[4],values[3]),non_new_outcomes=values[3]-values[4],note='Aggregate stage counts, not user/session path; non-new outcomes are events, not unique returning customers.')
def summary(rows):
    m=aggregate(rows)
    return dict(**funnel(dict(zip(STAGES,[m[k] for k in ('clicks','sessions','intents','outcomes','new_customers')]))),spend=m['spend'],cpa=m['cpa'],cac=m['cac'],net_roas=m['net_roas'],verified_net_revenue=m['net_revenue'],reported_conversion_gap=div(m['reported']-m['outcomes'],m['outcomes']))
def segments(rows,segment_rows):
    expected=defaultdict(list)
    for r in rows:expected[(r['campaign_id'],int(r['week']),r['device'])].append(r)
    groups=defaultdict(list); by=defaultdict(list);seen=set()
    numeric=(*STAGES,'spend_inr','gross_value_inr','impressions')
    for r in segment_rows:
        key=(r['campaign_id'],int(r['week']),r['device'])
        if key not in expected or r['account_id']!=expected[key][0]['account_id'] or r['geo'] not in ('Metro','Tier 2/3') or r['intent_segment'] not in ('Core intent','Exploration'):raise ValueError('invalid segment linkage')
        full=key+(r['geo'],r['intent_segment'])
        if full in seen:raise ValueError('duplicate segment')
        seen.add(full)
        z=dict(r,**{k:float(r[k]) for k in numeric});funnel(z)
        if any(not math.isfinite(z[k]) or z[k]<0 for k in numeric) or z['clicks']>z['impressions']:raise ValueError('invalid segment measures')
        groups[key].append(z);by[(r['account_id'],r['geo'],r['intent_segment'])].append(z)
    for k,rr in expected.items():
        g=groups[k]
        if len(g)!=4:raise ValueError('missing segment rows')
        for v in (*STAGES,'spend_inr','impressions'):
            if not math.isclose(sum(z[v] for z in g),sum(z[v] for z in rr),abs_tol=.01):raise ValueError('segment mismatch '+v)
        if not math.isclose(sum(z['gross_value_inr'] for z in g),sum(z['verified_gross_value_inr'] for z in rr),abs_tol=.01):raise ValueError('gross value mismatch')
    result=[]
    for (aid,geo,intent),g in sorted(by.items()):
        c={k:sum(r[k] for r in g) for k in STAGES};spend=sum(r['spend_inr'] for r in g)
        result.append(dict(account_id=aid,geo=geo,intent_segment=intent,**funnel(c),spend=spend,cac=div(spend,c['verified_new_customers']),source='Synthetic allocated geography/intent, not observed user segments'))
    return result
def sql_funnel(rows):
    db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE measures(account_id TEXT,device TEXT,week INTEGER,clicks INTEGER,landing_sessions INTEGER,intent_events INTEGER,verified_outcomes INTEGER,verified_new_customers INTEGER,spend REAL,campaign_id TEXT,PRIMARY KEY(account_id,device,week,campaign_id))')
    db.executemany('INSERT INTO measures VALUES (?,?,?,?,?,?,?,?,?,?)',[(r['account_id'],r['device'],r['week'],*[r[k] for k in STAGES],r['spend_inr'],r['campaign_id']) for r in rows])
    db.executescript((ROOT/'analytics/measurement.sql').read_text())
    out=[dict(r) for r in db.execute('SELECT * FROM account_device_funnel ORDER BY account_id,device')];db.close();return out
def event_fixture():
    """Toy synthetic edge cases; local SQLite SQL sequence, NOT GA4 dataset execution."""
    events=[]
    def add(user,session,seq):
        for ts,event,txn in seq:events.append((len(events)+1,user,session,ts,event,txn))
    add('U1','S1',[(1,'view_item',None),(2,'add_to_cart',None),(3,'begin_checkout',None),(4,'purchase','T1'),(5,'purchase','T1')])
    add('U2','S2',[(1,'add_to_cart',None),(2,'view_item',None),(3,'begin_checkout',None),(4,'purchase','T2')])
    add('U3','S3',[(1,'view_item',None),(2,'add_to_cart',None),(3,'begin_checkout',None),(6,'purchase','T1')])
    add('U4','S4',[(1,'view_item',None),(2,'add_to_cart',None),(3,'begin_checkout',None),(4,'purchase',None)])
    add('U5','S5',[(1,'view_item',None),(1,'add_to_cart',None),(2,'begin_checkout',None),(3,'purchase','T5')])
    add('U6','S6',[(1,'view_item',None),(2,'add_to_cart',None),(3,'begin_checkout',None),(4,'purchase','T6')])
    db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE event_fixture(event_id INTEGER PRIMARY KEY,user_id TEXT,session_id TEXT,ts INTEGER,event_name TEXT,txn TEXT)')
    db.executemany('INSERT INTO event_fixture VALUES (?,?,?,?,?,?)',events)
    rr=[dict(r) for r in db.execute((ROOT/'analytics/event_funnel_fixture.sql').read_text())];db.close()
    return dict(source='Synthetic six-session edge-case fixture; no actual user data',sessions=rr,completed_ordered_sessions=sum(r['bought'] is not None for r in rr),notes='Duplicate IDs, missing IDs, invalid order and tied timestamps rejected; not full event pipeline.')
def attribution_sensitivity(rows,account):
    # Same observed synthetic net attributed revenue, varied causal-share assumption.
    m=aggregate(rows);margin=float(account['variable_margin']);v=m['net_revenue'];spend=m['spend']
    return dict(attributed_net_revenue=v,media_spend=spend,assumed_variable_margin=margin,
        break_even_incremental_fraction=div(spend,v*margin),
        hypothetical_cases=[dict(assumed_incremental_fraction=f,incremental_net_revenue=v*f,incremental_contribution=v*f*margin-spend) for f in (0,.25,.5,.75,1)],
        note='Uniform incremental share sensitivity only. No estimated causal fraction, no proof of profit; before additional implementation costs.')
def build(rows,accounts,segment_rows):
    test_segments=segments(rows,segment_rows);out=[]
    for aid,a in sorted(accounts.items()):
        rr=[r for r in rows if r['account_id']==aid];recent=[r for r in rr if r['week']>=10];ref=[r for r in rr if r['week']<=5]
        m=summary(recent)
        out.append(dict(account_id=aid,name=a['name'],plan=dict(**CONFIG[aid],sources=SOURCE,consent_gate='Confirm consent/eligibility and data minimisation; no PII in GA4 event fields; no new remarketing list until eligibility checked',conversion_scope='Only one primary action for same business outcome; secondary funnel signals for observation',qa=['Validate DebugView/test events and expected parameters','Verify duplicate transaction/booking IDs and currency','Reconcile cancelled/refunded value and late CRM outcomes','Align cohort, conversion window, timezone, attribution scope and lag; reconcile to source ledger','Review tag consent and linkage; do not equate modeled data with verified IDs'],attribution='GA4 data-driven attribution assigns credit; source ledger measures recorded business outcomes; neither establishes causal incrementality'),attribution_sensitivity=attribution_sensitivity(rr,a),full_quarter=summary(rr),reference=summary(ref),recent=m,device=[dict(device=d,full=summary([r for r in rr if r['device']==d]),reference=summary([r for r in ref if r['device']==d]),recent=summary([r for r in recent if r['device']==d])) for d in ('mobile','desktop')],segments=[x for x in test_segments if x['account_id']==aid],tracking_reconciliation=dict(relative_reported_vs_verified_gap=m['reported_conversion_gap'],status='UNKNOWN_ZERO_VERIFIED' if m['reported_conversion_gap'] is None else 'INVESTIGATE' if abs(m['reported_conversion_gap'])>.05 else 'WITHIN_ILLUSTRATIVE_THRESHOLD',note='Aggregated simulated discrepancy; compare IDs/cohorts/lag before claiming tracking root cause.')))
    return dict(simulated=True,accounts=out,sql_funnel=sql_funnel(rows),event_sequence_fixture=event_fixture())
def run():
    obj=build(observations(),{a['account_id']:a for a in read('advertisers.csv')},read('synthetic_segment_breakdown.csv'))
    (RESULTS/'measurement.json').write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n');return obj
if __name__=='__main__':print([(a['account_id'],a['tracking_reconciliation']['status']) for a in run()['accounts']])
