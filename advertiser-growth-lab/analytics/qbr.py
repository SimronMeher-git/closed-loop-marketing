"""Produce executive QBR records and decision briefs from validated simulation sources."""
import json,math,hashlib,argparse
from datetime import date,timedelta
from diagnostics import ROOT,RESULTS,read,observations,aggregate
from advisor import run as run_advisor,digest
METRICS={'ads_spend_inr':('Media spend','spend'),'total_business_net_revenue_inr':('Business net revenue','total_business_net_revenue'),'new_customers':('New customers','new_customers')}
def compare(forecast,target):
    return dict(forecast=forecast,target=target,gap=forecast-target,attainment=forecast/target if target else None)
def build(advisor,growth,measurement,experiments,registry,rows,weekly):
    if not advisor['simulation'] or experiments['actual_experiments_executed']!=0:raise ValueError('invalid simulation provenance')
    if advisor['portfolio']['spend_authorized']:raise ValueError('unexpected authorized spend')
    out=[]
    for a in sorted(growth['accounts'],key=lambda a:a['prioritisation']['rank']):
        aid=a['account_id'];reg=registry[aid];q=a['next_quarter'];mm=next(x for x in measurement['accounts'] if x['account_id']==aid);aa=next(x for x in advisor['accounts'] if x['account_id']==aid)
        rr=[r for r in rows if r['account_id']==aid];h=aggregate(rr);week=[r for r in weekly if r['account_id']==aid]
        for k,v in [('ads_spend_inr',h['spend']),('new_customers',h['new_customers']),('total_business_net_revenue_inr',sum(float(r['total_business_net_revenue_inr']) for r in week))]:
            if not math.isclose(a['history'][k],v,abs_tol=.01):raise ValueError('history mismatch '+aid+' '+k)
        if any(q['actuals'][k]['actual'] is not None for k in METRICS):raise ValueError('next-quarter actual unavailable in simulation')
        f=q['forecast'];target=q['targets'];score={k:dict(label=label,historical=a['history'][k],**compare(f['base'][mk],target[k])) for k,(label,mk) in METRICS.items()}
        for scenario,z in f.items():
            if z['spend']>q['budget_ceiling'] or z['spend_authorized'] or not math.isclose(z['total_business_net_revenue'],z['attributed_net_revenue']+z['other_net_revenue_assumption'],abs_tol=.01):raise ValueError('scenario mismatch')
        recommendations=[r for r in advisor['recommendations'] if r['account_id']==aid]
        repair=[r for r in recommendations if r['kind']=='REPAIR'];products=[r for r in recommendations if r['kind']=='PRODUCT_DISCOVERY'];plans=[e for e in experiments['proposed_experiments'] if e['account_id']==aid]
        if any(r['spend_authorized'] for r in recommendations) or any(e['status']!='PROPOSED_NOT_EXECUTED' for e in plans):raise ValueError('unverified state')
        st=a['stakeholders'];road=a['roadmap_90_day']
        out.append(dict(account_id=aid,name=a['name'],vertical=reg['vertical'],objective=reg['objective'],historical_period={'start':min(r['week_start'] for r in week),'end':str(date.fromisoformat(max(r['week_start'] for r in week))+timedelta(days=6))},forecast_period='Illustrative next 13-week quarter (Q1 2027 planning)',priority=a['prioritisation']['rank'],health=a['health'],objective_scorecard=score,historical_metrics={k:h[k] for k in ('impressions','clicks','ctr','cpc','outcomes','cvr','cpa','cac','net_roas','net_revenue','new_customers','contribution_after_ads')},recent_metrics=a['health'],target_efficiency={k:float(reg[k]) for k in ('target_cpa','target_cac','target_net_roas')},scenarios=f,budget_ceiling=q['budget_ceiling'],strict_growth_status=q['strict_growth_status'],decision=aa['decision'],break_even_incremental_share=mm['attribution_sensitivity']['break_even_incremental_fraction'],repairs=repair,products=products,experiments=plans,stakeholders=st,roadmap=road,pipeline=a['opportunities'],incremental_media_requested_inr=0,spend_authorized=False,forecast_note='Unverified allocation scenarios, not recommended or committed spend. Other revenue extrapolated from recent four weeks. Causal incrementality unknown.'))
    p=growth['portfolio']; totals={k:dict(target=p['targets'][k],historical=sum(a['objective_scorecard'][k]['historical'] for a in out),**{'base':p['forecast']['base'][k],'downside':p['forecast']['downside'][k],'upside':p['forecast']['upside'][k]}) for k in METRICS}
    for k,z in totals.items():
        if not math.isclose(z['base'],sum(a['objective_scorecard'][k]['forecast'] for a in out),abs_tol=.01):raise ValueError('portfolio reconciliation')
    return dict(simulation=True,advisor_snapshot=advisor['snapshot_id'],accounts=out,portfolio=totals,proposed_spend_authorized=False,actual_experiments_executed=0,notes='Historical synthetic observations, future scenario forecasts, and proposed acceptance thresholds are distinct. No real advertiser relationship or recognized Google revenue.')
def markdown(q):
    def lak(x):return f'₹{x/100000:,.2f}L'
    lines=['# Executive quarterly business reviews','Fictional advertiser case studies. No actual Google Ads activity or client decisions.','Historical: 28 Sep–27 Dec 2026. Outlook: illustrative next 13 weeks, Q1 2027 planning.']
    for a in q['accounts']:
        lines.extend([f"\n## {a['name']}","Objective: "+a['objective'],f"**Decision requested:** {a['decision']}. Review evidence and client profitability before any expansion. Health {a['health']['score']}/100, retention risk {a['health']['retention_risk']}; relationship unassessed.","","| KPI | Historical synthetic | Next quarter target | Base forecast | Gap |","|---|---:|---:|---:|---:|"])
        for k,r in a['objective_scorecard'].items():
            fmt=(lambda v:f'{v:,.0f}') if k=='new_customers' else lak
            lines.append('| '+' | '.join([r['label']]+[fmt(r[v]) for v in ('historical','target','forecast','gap')])+' |')
        h=a['historical_metrics'];lines+=['',f"Historical: {h['impressions']:,.0f} impressions, {h['clicks']:,.0f} clicks, CTR {h['ctr']:.2%}, CPC ₹{h['cpc']:.2f}, CVR {h['cvr']:.2%}, CPA ₹{h['cpa']:.0f}, CAC ₹{h['cac']:.0f}, net ROAS {h['net_roas']:.2f}x, attributed net revenue {lak(h['net_revenue'])}, contribution after ads {lak(h['contribution_after_ads'])}. Causal revenue remains unknown.","","| Unverified scenario | Ad spend | Business net revenue | New customers | Hypothetical incremental contribution |","|---|---:|---:|---:|---:|"]
        for k,s in a['scenarios'].items():lines.append(f"| {k} | {lak(s['spend'])} | {lak(s['total_business_net_revenue'])} | {s['new_customers']:,.0f} | {lak(s['hypothetical_incremental_contribution'])} |")
        lines.extend(['',f"Budget ceiling {lak(a['budget_ceiling'])}; strict status {a['strict_growth_status']}. No incremental media requested. {a['forecast_note']}","", "### Actions and product adoption"])
        for r in a['repairs']+a['products']:lines.append(f"- {r['title']} ({r['product']}, {r['product_readiness']}): {r['action']} Success: {r['expected_outcome']['criterion']} Owner: {r['owner']}.")
        lines+=['','### Proposed experiments']
        for e in a['experiments']:lines.append(f"- {e['title']}: {e['control']} vs {e['treatment']}; {e['primary']}; {e['sample_status']}; {e['guardrails']}. Not executed.")
        lines.extend(['','### 90-day joint plan']+[f"- {r['window']}: {r['owner']} — {r['deliverable']}. {r['success']}. Decision gate: {r['gate']}." for r in a['roadmap']])
        lines.extend(['','### Stakeholder cadence']+[f"- {r['meeting']}: {r['role']}; {r['ask']}." for r in a['stakeholders']['cadence']])
    return '\n'.join(lines)+'\n'
def run():
    adv=run_advisor();get=lambda n:json.loads((RESULTS/(n+'.json')).read_text())
    q=build(adv,get('account_growth'),get('measurement'),get('experiments'),{r['account_id']:r for r in read('advertisers.csv')},observations(),read('account_week.csv'))
    (RESULTS/'qbr.json').write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
    (ROOT/'docs/phase9-executive-qbr.md').write_text(markdown(q),encoding='utf-8')
    return q
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--account');args=p.parse_args();q=run();print(json.dumps(next(a for a in q['accounts'] if a['account_id']==args.account) if args.account else q['portfolio'],indent=2))
