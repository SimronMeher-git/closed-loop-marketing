import json,tempfile
from pathlib import Path
import generate_data as g
import diagnostics as d
from evaluate_diagnostics import evaluate
SEEDS=[11,42,101,2027,9999,20270101,20261230,20261231,884,185]
def run():
    old=(g.DATA,d.DATA,g.SEED);results=[]
    try:
        with tempfile.TemporaryDirectory() as td:
            for seed in SEEDS:
                g.DATA=d.DATA=Path(td);g.SEED=seed;g.generate()
                rs=d.observations();ac={r['account_id']:r for r in d.read('advertisers.csv')};cs={r['campaign_id']:r for r in d.read('campaigns.csv')}
                results.append(dict(seed=seed,**evaluate(d.row_findings(rs,cs,ac))['overall']))
    finally:g.DATA,d.DATA,g.SEED=old
    summary=dict(seeds=results,mean_precision=sum(x['precision'] for x in results)/len(results),mean_recall=sum(x['recall'] for x in results)/len(results),limitation='Same synthetic mechanisms, not out-of-distribution or independent external validation.')
    (d.RESULTS/'diagnostic_stress.json').write_text(json.dumps(summary,indent=2)+'\n');return summary
if __name__=='__main__':print(run())
