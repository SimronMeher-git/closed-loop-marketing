"""Build browser snapshot from validated Python/SQL outputs, including actual MILP solves.
No external API or live campaign. Browser controls select discrete precomputed solutions.
"""
import json,hashlib,argparse
from pathlib import Path
from diagnostics import ROOT,RESULTS,read
from qbr import run as qbr_run
from remediation_plans import run as remediation_run
from optimise import run_case
def build():
    q=qbr_run()
    cases=remediation_run()
    accounts={a['account_id']:a for a in read('advertisers.csv')}
    targets={a['account_id']:a for a in read('quarterly_baseline_and_targets.csv')}
    presets={}
    for cap in (.8,.9,1.0):
        presets[str(cap)]=[]
        for c in cases:
            a=c['account_id']
            out=c if cap==1 else dict(account_id=a,mode=c['mode'],gates=c['gates'],**run_case(c['specs'],accounts[a],targets[a],float(targets[a]['next_q_budget_ceiling_inr'])*cap))
            presets[str(cap)].append(out)
    names=['metrics','campaign_review','row_findings','troubleshooting_playbook','product_decisions','measurement','experiments','advisor','account_growth']
    data={k:json.loads((RESULTS/(k+'.json')).read_text()) for k in names}
    data.update(schema_version=1,simulation=True,registry=accounts,qbr=q,optimizer_presets=presets)
    data['source_sha256']={k:hashlib.sha256((RESULTS/(k+'.json')).read_bytes()).hexdigest() for k in names+['qbr','cost_adjusted_plans']}
    return data
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'app/data.json');args=p.parse_args()
    data=build();args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(data,allow_nan=False,separators=(',',':'))+'\n')
    print(f'{args.output}: {args.output.stat().st_size:,} bytes; {sum(map(len,data["optimizer_presets"].values()))} validated solver cases')
