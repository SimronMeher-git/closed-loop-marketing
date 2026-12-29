"""Recompute statistics from published, aggregate Criteo visit experiment counts.
Not row-level import; not a Google Ads campaign, and not used to calibrate simulated advertiser models.
"""
import json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE='https://www.uplift-modeling.com/en/stable/tutorials/criteo-uplift-data-analysis.html'
def analyse(control_n,control_visits,treatment_n,treatment_visits):
    if not (0<=control_visits<=control_n and 0<=treatment_visits<=treatment_n and control_n>0 and treatment_n>0):raise ValueError('invalid arm counts')
    c=control_visits/control_n;t=treatment_visits/treatment_n;diff=t-c
    se=math.sqrt(c*(1-c)/control_n+t*(1-t)/treatment_n)
    return dict(control_rate=c,treatment_rate=t,absolute_visit_lift=diff,relative_visit_lift=diff/c if c else None,naive_unpooled_95_ci=[diff-1.96*se,diff+1.96*se],interpretation='Assignment to bidding eligibility, not exposure or purchase conversion. Approximate row-independent interval only; clustered/pooled test design may invalidate it.')
def run():
    counts=dict(control_n=2096937,control_visits=80105,treatment_n=11882655,treatment_visits=576824)
    result=dict(source=SOURCE,source_type='third-party published aggregate analysis of anonymized public Criteo dataset',data_version='full release reported in scikit-uplift 0.8 tutorial',counts=counts,**analyse(**counts),raw_data_ingested=False,calibrates_advertisers=False)
    (ROOT/'results/public_benchmark.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result
if __name__=='__main__':run()
