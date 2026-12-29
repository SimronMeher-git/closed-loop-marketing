"""Evidence-based product decisions. Read actual diagnostic output, no truth labels.
All states are simulated proposals; none is permission to launch or scale campaigns.
"""
import argparse,json
from collections import defaultdict,Counter
from diagnostics import ROOT,RESULTS,observations,read,aggregate,row_findings
from product_catalog import CATALOG
STATES=('FIX_FIRST','HOLD','CONDITIONAL_TEST','MAINTAIN','DISCOVERY','NOT_FIT')
def decide(rows,accounts,campaigns,findings):
    by_account=defaultdict(list)
    for r in rows:
        if r['week']>=10:by_account[r['account_id']].append(r)
    recent_findings=[f for f in findings if f['week']>=10]
    output=[]
    for aid,a in sorted(accounts.items()):
        ar=by_account[aid];am=aggregate(ar)
        findings_a=[f for f in recent_findings if f['account_id']==aid]
        flags=Counter(f['rule'] for f in findings_a)
        retail=a['primary_outcome']=='net fulfilled order'
        for p,cat in CATALOG.items():
            prs=[r for r in ar if campaigns[r['campaign_id']]['product']==p]
            pm=aggregate(prs);active=bool(prs)
            pf=Counter(f['rule'] for f in findings_a if campaigns[f['campaign_id']]['product']==p)
            evidence=dict(period='weeks 10–13',campaign_ids=sorted({r['campaign_id'] for r in prs}),campaigns_active=active,product_metrics={k:pm[k] for k in ('spend','outcomes','new_customers','cpa','cac','net_roas','contribution_after_ads','lost_budget_share','tracking_gap')} if active else None,product_issue_instances=dict(pf),account_issue_instances=dict(flags),account_cac=am['cac'],account_new_share=am['new_share'],account_net_roas=am['net_roas'],target_cac=float(a['target_cac']),target_cpa=float(a['target_cpa']),target_net_roas=float(a['target_net_roas']))
            state='DISCOVERY';reason='No observed campaign or confirmed need; validate business objective and prerequisites.'
            action='Discuss objective, verify setup and determine if a measured pilot is warranted.'
            blockers=[]
            if p=='GA4 / conversion measurement':
                state='FIX_FIRST' if flags['tracking_gap'] else 'DISCOVERY'
                reason='Reported outcomes materially diverge from business ledger.' if flags['tracking_gap'] else 'Ledger baseline exists; actual tag configuration, conversion definitions and consent are unverified.'
                action='Reconcile final events, value, event IDs, CRM import and conversion windows; validate test events and resolve duplicates. For offline leads confirm Data Manager ingestion.'
            elif p=='Shopping' and not retail:
                state='NOT_FIT';reason='Service or subscription outcome is not an eligible physical retail catalog in this scenario.'
                action='Use intent Search or a suitable conversion strategy instead.'
            elif p=='Remarketing':
                state='HOLD';reason='Customer lifecycle opportunity exists, but consent, audience size and access have not been verified.'
                action='Verify documented permissions, policy, audience eligibility and holdout design before any activation.'
                blockers=['consent unverified','audience size and policy eligibility unverified']
            elif p in ('DV360','SA360'):
                state='DISCOVERY';reason='No evidence of enterprise publisher/deal needs or multi-engine search complexity in this dataset.'
                action='Qualify operational need, platform access, fees and ownership; retain Google Ads unless business case passes.'
            elif p=='Display':
                state='HOLD';reason='Legacy Display strategy requires rollout/compatibility review; no new standalone Display launch is assumed.'
                if active: reason+=' Existing synthetic Display activity appears in historical data.'
                action='Check migration eligibility and controls; if eligible plan a measured migration to GDN on Demand Gen, avoiding duplicate budgets and active lift studies.'
                blockers=['live rollout and migration status unverified','audience consent and coverage unverified where applicable']
            elif p=='NCA lifecycle goal':
                state='HOLD';reason='New-customer growth objective is explicit, but true customer identity, list/tag eligibility and consent remain unverified.'
                action='Calibrate new customer value against contribution CLV; verify tagging and eligible mode before a controlled pilot.'
                blockers=['new customer identity/tag unverified','customer list/consent and mode eligibility unverified']
            elif p=='Shopping' and pf['feed_quality']:
                state='FIX_FIRST';reason='Feed degradation is detected in recent Shopping observations.'
                action='Resolve item disapprovals and verify catalog/feed eligibility; recheck CPA and net ROAS before expansion.'
                blockers=['feed repair required']
            elif p=='Performance Max' and flags['tracking_gap']:
                state='FIX_FIRST';reason='Account measurement discrepancies can mislead goal-based bidding.'
                action='Repair offline conversion measurement, audit conversion goal and values; hold expansion until confirmed.'
                blockers=['conversion measurement repair required']
            elif p=='Performance Max' and retail and flags['feed_quality']:
                state='HOLD';reason='Retail feed degradation is detected; PMax catalog linkage is unknown and may share affected inventory.'
                action='Verify PMax feed usage and repair relevant inventory before any expansion.'
                blockers=['feed linkage/quality unverified']
            elif p=='YouTube' and pf['creative_fatigue']:
                state='FIX_FIRST';reason='High frequency, reduced CTR and restricted creative coverage indicate potential fatigue.'
                action='Refresh assets and design a controlled creative comparison; hold budget expansion.'
                blockers=['creative repair required']
            elif p=='Search' and pf['targeting_risk']:
                state='FIX_FIRST';reason='Verified paid-booking conversion quality has weakened; targeting/serviceability needs diagnosis.'
                action='Audit search queries, serviceable geographies and CRM booking quality before reallocation.'
                blockers=['targeting investigation required']
            elif p=='Search' and pf['brand_cost']:
                state='FIX_FIRST';reason='Branded Search CPC pressure is detected.'
                action='Separate brand and generic budgets, audit query economics, test incrementality before bidding changes.'
                blockers=['brand efficiency review required']
            elif active and pf['mobile_funnel']:
                state='FIX_FIRST';reason='Mobile conversion deterioration is detected on this product.'
                action='Audit mobile funnel and test recovery; do not scale through degraded landing/checkout experience.'
                blockers=['mobile funnel repair required']
            elif active and pf['trial_conversion']:
                state='FIX_FIRST';reason='Trial-to-paid funnel deterioration affects this product.'
                action='Diagnose trial activation and payment friction before expanding acquisition.'
                blockers=['trial funnel repair required']
            elif active:
                efficiency=(pm['cac'] is not None and pm['cpa'] is not None and pm['net_roas'] is not None and pm['cac']<=float(a['target_cac']) and pm['cpa']<=float(a['target_cpa']) and pm['net_roas']>=float(a['target_net_roas']) and pm['contribution_after_ads']>0)
                if efficiency:
                    state='CONDITIONAL_TEST' if pf['budget_limited'] else 'MAINTAIN'
                    reason='Recent aggregate product metrics meet illustrative efficiency targets; marginal returns remain unknown.'
                    action='Maintain monitored baseline; design capped test if incremental opportunity is demonstrated.'
                else:
                    state='HOLD';reason='Recent attributed efficiency or contribution misses at least one account threshold; awareness metrics may also be missing.'
                    action='Investigate goal-appropriate KPIs, profitability and attribution; no incremental spend recommendation.'
                    blockers=['efficiency or contribution gate not met']
            elif p in ('YouTube','Demand Gen'):
                state='DISCOVERY';reason='Potential demand-creation use case, but no observed baseline for this product.'
                action='Establish creative inventory and an objective-specific measurement/holdout plan before considering a test.'
            # Account-wide measurement issue prevents any paid-media conditional expansion.
            if flags['tracking_gap'] and p not in ('GA4 / conversion measurement','DV360','SA360') and state!='NOT_FIT':
                blockers.append('account measurement hold: reconcile conversion signals first')
                if state in ('MAINTAIN','CONDITIONAL_TEST','DISCOVERY'):state='HOLD';reason+=' Account-wide measurement hold applies.';action='Repair/validate account conversion measurement before any new media decision.'
            output.append(dict(account_id=aid,product=p,state=state,reason=reason,action=action,blockers=blockers,spend_authorized=False,commercial_objective=a['objective'],evidence=evidence,**cat))
    return output
def run():
    rows=observations();ac={a['account_id']:a for a in read('advertisers.csv')};cs={c['campaign_id']:c for c in read('campaigns.csv')};f=row_findings(rows,cs,ac)
    out=decide(rows,ac,cs,f)
    RESULTS.mkdir(exist_ok=True)
    for name,obj in [('product_catalog.json',CATALOG),('product_decisions.json',out)]:
        (RESULTS/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--account',choices=['A01','A02','A03','A04']);p.add_argument('--product',choices=list(CATALOG));a=p.parse_args();out=run()
    if a.account or a.product:print(json.dumps([x for x in out if (not a.account or x['account_id']==a.account) and (not a.product or x['product']==a.product)],indent=2))
    else:
        print(f'{len(CATALOG)} product/tactic definitions | {len(out)} account-product decisions')
        print(dict(Counter(x['state'] for x in out)))
        for aid in sorted({x['account_id'] for x in out}):print(aid,[(x['product'],x['state']) for x in out if x['account_id']==aid])
