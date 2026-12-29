"""Synthetic acquisition cohort contribution and payback sensitivity, not observed retention."""
import json
from diagnostics import ROOT,RESULTS,read
def project(account,cac):
    # Month 1 is average first invoice/order contribution; subsequent expected contribution decays.
    first=float(account['order_value'])*float(account['revenue_share'])*float(account['variable_margin'])
    ltv=float(account['ltv_12m_contribution']);remaining=max(0,ltv-first)
    retention_shape={'A01':.82,'A02':.88,'A03':.84,'A04':.90}[account['account_id']]
    weights=[retention_shape**i for i in range(11)];base=[first]+[remaining*w/sum(weights) for w in weights]
    out={}
    for name,factor in [('downside',.70),('base',1.),('upside',1.20)]:
        flows=[base[0]]+[x*factor for x in base[1:]];cum=0;monthly=[];payback=None
        for i,v in enumerate(flows,1):
            cum+=v
            if payback is None and cum>=cac:payback=i
            monthly.append(dict(month=i,expected_contribution=v,cumulative_contribution=cum,net_after_acquisition=cum-cac))
        out[name]=dict(monthly=monthly,contribution_ltv=sum(flows),ltv_cac=sum(flows)/cac if cac else None,payback_month=payback,net_12m_contribution=sum(flows)-cac)
    return out
def run():
    ac={x['account_id']:x for x in read('advertisers.csv')};plans={x['account_id']:x for x in read('quarterly_baseline_and_targets.csv')}
    rows=[dict(account_id=aid,historical_synthetic_cac=float(plans[aid]['historical_cac']),scenarios=project(a,float(plans[aid]['historical_cac'])),observed_retention=False) for aid,a in ac.items()]
    (RESULTS/'cohort_economics.json').write_text(json.dumps(rows,indent=2)+'\n');return rows
if __name__=='__main__':
    for r in run():print(r['account_id'],[(k,round(v['ltv_cac'],2),v['payback_month']) for k,v in r['scenarios'].items()])
