"""Offline fixture score. Truth labels are used here, never by diagnostics."""
import json
from collections import Counter
from diagnostics import ROOT,RESULTS,read,observations,row_findings
MAP={'mobile checkout conversion loss':'mobile_funnel','budget suppressed eligible search demand':'budget_limited','product feed degradation':'feed_quality','brand saturation and cost pressure':'brand_cost','low-intent traffic / serviceability mismatch':'targeting_risk','offline conversion underreporting':'tracking_gap','creative fatigue':'creative_fatigue','trial-to-paid conversion loss':'trial_conversion'}
def key(r,rule):return (r['campaign_id'],int(r['week']),r['device'],rule)
def evaluate(predictions):
    truth={key(r,MAP[label]) for r in read('injected_conditions.csv') for label in r['injected_conditions'].split('; ')}
    pred={key(r,r['rule']) for r in predictions}
    def score(t,p):
        tp=len(t&p);fp=len(p-t);fn=len(t-p)
        return dict(tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)
    return dict(overall=score(truth,pred),by_rule={r:score({x for x in truth if x[-1]==r},{x for x in pred if x[-1]==r}) for r in sorted(MAP.values())},false_positives=sorted(pred-truth),false_negatives=sorted(truth-pred),limitation='Synthetic fixture match, not a real-world accuracy estimate or independent held-out validation; hypotheses require corroboration.')
if __name__=='__main__':
    ac={r['account_id']:r for r in read('advertisers.csv')};cs={r['campaign_id']:r for r in read('campaigns.csv')}
    result=evaluate(row_findings(observations(),cs,ac));(RESULTS/'diagnostic_evaluation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['overall','by_rule']},indent=2))
