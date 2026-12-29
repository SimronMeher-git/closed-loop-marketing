"""Reconciled synthetic campaign sub-segments. No real geo/keyword/asset records."""
import csv,random
from collections import defaultdict
from diagnostics import ROOT,RESULTS,observations
SEGMENTS=[('Metro','Core intent'),('Metro','Exploration'),('Tier 2/3','Core intent'),('Tier 2/3','Exploration')]
# Integer largest remainder allocation; assigns funnel layers independently while respecting nesting.
def split(total,weights):
    total=int(round(total));s=sum(weights)
    if total==0:return [0]*len(weights)
    if s<=0:raise ValueError('nonpositive weights')
    raw=[total*w/s for w in weights];v=[int(x) for x in raw]
    for j in sorted(range(len(v)),key=lambda i:raw[i]-v[i],reverse=True)[:total-sum(v)]:v[j]+=1
    return v
def make(rows,seed=645):
    rng=random.Random(seed);out=[]
    for r in rows:
        weights=[.36,.24,.24,.16];weights=[x*rng.uniform(.8,1.2) for x in weights]
        new=split(r['verified_new_customers'],[w*x for w,x in zip(weights,[1.2,1.1,.9,.85])])
        returning=split(r['verified_outcomes']-r['verified_new_customers'],weights)
        outcomes=[a+b for a,b in zip(new,returning)]
        prev=outcomes;funnel={'verified_outcomes':outcomes,'verified_new_customers':new}
        for name,parent in [('intent_events','verified_outcomes'),('landing_sessions','intent_events'),('clicks','landing_sessions'),('impressions','clicks')]:
            v=split(r[name]-r[parent],weights);v=[a+b for a,b in zip(prev,v)];funnel[name]=v;prev=v
        spend=split(r['spend_inr'],weights)
        # allocate varying gross value using outcome weights with fixed original sum
        value=split(r['verified_gross_value_inr'],[n*rng.uniform(.75,1.25) for n in outcomes]) if r['verified_gross_value_inr'] else [0]*4
        for i,(geo,segment) in enumerate(SEGMENTS):
            out.append(dict(account_id=r['account_id'],campaign_id=r['campaign_id'],week=int(r['week']),device=r['device'],geo=geo,intent_segment=segment,spend_inr=spend[i],**{k:v[i] for k,v in funnel.items()},gross_value_inr=value[i],source='synthetic reconciled subdivision'))
    return out
def run():
    rows=make(observations());p=ROOT/'data'/'synthetic_segment_breakdown.csv'
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(len(rows),'synthetic segment rows');return rows
if __name__=='__main__':run()
