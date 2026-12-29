"""Deterministic synthetic advertiser history. Run from any directory."""
import csv, json, random, math
from pathlib import Path
from datetime import date, timedelta

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
SEED=20261229
# All monetary amounts INR; all names fictional; quarterly planning period is 13 weeks.
ACCOUNTS=[
 dict(account_id='A01',name='Luma Leaf (fictional)',vertical='D2C beauty',business_model='Owned online retail; skincare bundles',primary_outcome='net fulfilled order',order_value=2200,revenue_share=1.0,variable_margin=0.58,ltv_12m_revenue=5100,ltv_12m_contribution=2958,target_cac=1400,target_cpa=950,target_net_roas=2.3,organic_weekly_revenue=2800000,objective='Acquire profitable first-time buyers; improve repeat purchase',challenge='Mobile checkout friction and over-reliance on returning buyers',maturity='Search, Shopping and PMax active; video pilot',stakeholders='CMO: profitable customer growth; CFO: contribution; ecommerce lead: checkout completion'),
 dict(account_id='A02',name='ModeLane (fictional)',vertical='Fashion marketplace',business_model='Third-party marketplace; commission on completed sales',primary_outcome='net fulfilled order',order_value=3400,revenue_share=.25,variable_margin=.72,ltv_12m_revenue=3100,ltv_12m_contribution=2232,target_cac=850,target_cpa=550,target_net_roas=1.45,organic_weekly_revenue=4200000,objective='Grow new buyers and profitable category demand',challenge='Feed disapprovals and saturated branded search',maturity='Search, Shopping, PMax, Demand Gen active',stakeholders='CEO: net revenue; growth lead: new buyers; catalog lead: feed quality'),
 dict(account_id='A03',name='HearthLink (fictional)',vertical='Home services platform',business_model='Commission on completed paid home-service jobs',primary_outcome='completed paid booking',order_value=5200,revenue_share=.38,variable_margin=.70,ltv_12m_revenue=5400,ltv_12m_contribution=3780,target_cac=1900,target_cpa=1450,target_net_roas=1.55,organic_weekly_revenue=1600000,objective='Increase qualified demand in serviceable cities',challenge='Offline booking tracking mismatch; low-intent locations',maturity='Search and PMax active; Display remarketing pilot',stakeholders='COO: service capacity; marketing head: qualified bookings; analytics lead: CRM matching'),
 dict(account_id='A04',name='BrightCourse (fictional)',vertical='Digital learning platform',business_model='Monthly learning subscription; first paid invoice only in current-period acquisition value',primary_outcome='first paid subscription',order_value=2400,revenue_share=1.0,variable_margin=.76,ltv_12m_revenue=7200,ltv_12m_contribution=5472,target_cac=2400,target_cpa=2400,target_net_roas=1.2,organic_weekly_revenue=2200000,objective='Increase paid subscribers and diversify acquisition',challenge='Video creative fatigue and declining trial-to-paid conversion',maturity='Search, YouTube and Demand Gen active; PMax pilot',stakeholders='CEO: subscription growth; finance: payback; product: trial activation')
]
# weekly spend, base CPC, CTR, verified outcome/click, new share, stage, min weekly proposed investment
CONFIG={
'A01': [('Search Brand','Search',180000,18,.09,.075,.24,'conversion',70000),('Search Generic','Search',380000,32,.055,.042,.75,'conversion',150000),('Shopping','Shopping',330000,24,.034,.045,.68,'conversion',120000),('PMax','Performance Max',440000,28,.032,.048,.65,'conversion',180000),('Demand Gen','Demand Gen',120000,14,.017,.014,.86,'consideration',50000),('YouTube','YouTube',90000,12,.008,.006,.90,'awareness',40000)],
'A02': [('Search Brand','Search',420000,15,.09,.085,.26,'conversion',160000),('Search Generic','Search',580000,24,.05,.050,.74,'conversion',230000),('Shopping','Shopping',720000,18,.04,.047,.72,'conversion',260000),('PMax','Performance Max',740000,19,.032,.049,.71,'conversion',280000),('Demand Gen','Demand Gen',290000,12,.015,.027,.88,'consideration',90000),('Display Remarketing','Display',100000,9,.012,.038,.18,'retention',35000)],
'A03': [('Search Brand','Search',100000,24,.08,.060,.37,'conversion',40000),('Search Local','Search',480000,45,.05,.043,.78,'conversion',180000),('PMax','Performance Max',370000,37,.031,.034,.76,'conversion',140000),('Demand Gen','Demand Gen',110000,17,.014,.009,.84,'consideration',40000),('Display Remarketing','Display',80000,11,.012,.026,.28,'retention',25000)],
'A04': [('Search Brand','Search',95000,19,.08,.047,1.0,'conversion',30000),('Search Generic','Search',320000,36,.046,.022,1.0,'conversion',120000),('PMax','Performance Max',170000,30,.03,.018,1.0,'conversion',60000),('Demand Gen','Demand Gen',250000,13,.015,.010,1.0,'consideration',80000),('YouTube','YouTube',260000,11,.009,.007,1.0,'awareness',85000),('Display Remarketing','Display',65000,10,.012,.013,1.0,'consideration',20000)]}
def write(name,rows):
    with (DATA/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def generate():
    DATA.mkdir(exist_ok=True)
    rng=random.Random(SEED);rows=[];campaigns=[];weeks=[];truth=[]
    start=date(2026,9,28)
    for a in ACCOUNTS:
        aid=a['account_id']
        for j,(name,product,budget,cpc,ctr,cvr,new,stage,min_spend) in enumerate(CONFIG[aid],1):
            cid=f'{aid}-C{j:02}'
            campaigns.append(dict(account_id=aid,campaign_id=cid,campaign=name,product=product,funnel_stage=stage,planned_weekly_budget=budget,min_weekly_test_spend=min_spend,baseline_cpc=cpc,baseline_click_ctr=ctr,baseline_outcome_cvr=cvr,baseline_new_share=new,remarketing_eligible='assumed consented audience; verify before activation' if 'Remarketing' in name else 'not assessed'))
            for w in range(1,14):
                for device,share in [('mobile',.72),('desktop',.28)]:
                    spend=round(budget*share*rng.uniform(.91,1.08))
                    cpc_eff=cpc*rng.uniform(.91,1.10)*(1.10 if device=='desktop' else .96)
                    ctr_eff=ctr*rng.uniform(.92,1.08)
                    cvr_eff=cvr*rng.uniform(.90,1.10)*(1.22 if device=='desktop' else .92)
                    feed=None;frequency=None;coverage=round(rng.uniform(.74,.96),3);match=1.0
                    fault=[]
                    if aid=='A01' and device=='mobile' and w>=8 and stage=='conversion':
                        cvr_eff*=.65;fault.append('mobile checkout conversion loss')
                    if aid=='A01' and name=='Search Generic':
                        fault.append('budget suppressed eligible search demand')
                    if product=='Shopping':
                        feed=round(rng.uniform(.94,.99),3)
                    if aid=='A02' and name=='Shopping' and w>=7:
                        feed=round(rng.uniform(.70,.82),3);ctr_eff*=.82;cvr_eff*=.76;fault.append('product feed degradation')
                    if aid=='A02' and name=='Search Brand' and w>=9:
                        cpc_eff*=1.22;fault.append('brand saturation and cost pressure')
                    if aid=='A03' and name=='Search Local' and w>=6:
                        cvr_eff*=.72;fault.append('low-intent traffic / serviceability mismatch')
                    if aid=='A03' and name=='PMax' and w>=8:
                        match=.76;fault.append('offline conversion underreporting')
                    if product in ('YouTube','Demand Gen','Display'):
                        frequency=round(rng.uniform(1.5,3.0),2)
                    if aid=='A04' and name=='YouTube' and w>=7:
                        frequency=round(3.4+.24*(w-7)+rng.uniform(0,.6),2);ctr_eff*=.72;coverage=.49;fault.append('creative fatigue')
                    if aid=='A04' and w>=9:
                        cvr_eff*=.78;fault.append('trial-to-paid conversion loss')
                    clicks=max(1,round(spend/cpc_eff));imps=max(clicks,round(clicks/ctr_eff))
                    sessions=round(clicks*rng.uniform(.84,.96))
                    verified=min(sessions,round(clicks*cvr_eff))
                    intents=min(sessions,max(verified,round(sessions*max(.10,cvr_eff*3.2))))
                    if aid=='A04' and w>=9: intents=min(sessions,max(verified,round(intents/.78)))
                    new_count=min(verified,round(verified*min(1,new*rng.uniform(.94,1.06))))
                    if aid=='A04': new_count=verified
                    reported=round(verified*match)
                    unit_value=a['order_value']
                    eligible=lost_b=lost_r=None
                    if product in ('Search','Shopping'):
                        is_rate=.56 if name=='Search Generic' and aid=='A01' else rng.uniform(.60,.83)
                        eligible=math.ceil(imps/is_rate)
                        lost_b=round((eligible-imps)*(.80 if aid=='A01' and name=='Search Generic' else .46))
                        lost_r=eligible-imps-lost_b
                    gross=verified*unit_value;net=round(gross*a['revenue_share'],2)
                    rows.append(dict(account_id=aid,campaign_id=cid,week=w,week_start=(start+timedelta(weeks=w-1)).isoformat(),device=device,spend_inr=spend,impressions=imps,clicks=clicks,landing_sessions=sessions,intent_events=intents,verified_outcomes=verified,verified_new_customers=new_count,ads_reported_conversions=reported,ads_reported_value_inr=reported*unit_value,verified_gross_value_inr=gross,verified_attributed_net_revenue_inr=net,verified_attributed_contribution_pre_ads_inr=round(net*a['variable_margin'],2),eligible_impressions=eligible,lost_budget_impressions=lost_b,lost_rank_impressions=lost_r,feed_approval_rate=feed,creative_coverage=coverage,frequency=frequency))
                    if fault: truth.append(dict(account_id=aid,campaign_id=cid,week=w,device=device,injected_conditions='; '.join(fault)))
        for w in range(1,14):
            subset=[r for r in rows if r['account_id']==aid and r['week']==w]
            attributed=sum(r['verified_attributed_net_revenue_inr'] for r in subset)
            other=round(a['organic_weekly_revenue']*rng.uniform(.92,1.08))
            # Other revenue is an explicitly simulated residual bucket (not a causal baseline).
            weeks.append(dict(account_id=aid,week=w,week_start=(start+timedelta(weeks=w-1)).isoformat(),ads_spend_inr=sum(r['spend_inr'] for r in subset),verified_attributed_net_revenue_inr=round(attributed,2),other_net_revenue_inr=other,total_business_net_revenue_inr=round(attributed+other,2)))
    write('advertisers.csv',ACCOUNTS);write('campaigns.csv',campaigns);write('campaign_week_device.csv',rows);write('account_week.csv',weeks);write('injected_conditions.csv',truth)
    plans=[]
    for a in ACCOUNTS:
        aid=a['account_id'];r=[x for x in rows if x['account_id']==aid];s=[x for x in weeks if x['account_id']==aid]
        spend=sum(x['spend_inr'] for x in r);conv=sum(x['verified_outcomes'] for x in r);new=sum(x['verified_new_customers'] for x in r);net=sum(x['verified_attributed_net_revenue_inr'] for x in r);gross=sum(x['verified_gross_value_inr'] for x in r);rev=sum(x['total_business_net_revenue_inr'] for x in s);cont=sum(x['verified_attributed_contribution_pre_ads_inr'] for x in r)
        plans.append(dict(account_id=aid,historical_ad_spend_inr=spend,historical_verified_outcomes=conv,historical_new_customers=new,historical_attributed_net_revenue_inr=round(net,2),historical_gross_value_inr=round(gross,2),historical_total_business_net_revenue_inr=round(rev,2),historical_attributed_contribution_after_ads_inr=round(cont-spend,2),historical_cpa=round(spend/conv,2),historical_cac=round(spend/new,2),historical_net_roas=round(net/spend,4),historical_gross_roas=round(gross/spend,4),next_q_ads_revenue_target_inr=round(spend*1.12),next_q_budget_ceiling_inr=round(spend*1.20),next_q_new_customer_target=round(new*1.15),next_q_business_net_revenue_target_inr=round(rev*1.12)))
    write('quarterly_baseline_and_targets.csv',plans)
    print(f'{len(ACCOUNTS)} accounts | {len(campaigns)} campaigns | {len(rows)} observations | {len(weeks)} account weeks | {len(truth)} annotated diagnostic rows')
if __name__=='__main__':generate()
