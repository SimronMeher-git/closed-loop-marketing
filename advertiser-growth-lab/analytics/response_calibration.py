"""Controlled synthetic dose-response fixture with disjoint holdout budgets.
Calibration is a simulation-method check, not empirical curve estimation.
"""
import json,math,random
from scipy.optimize import least_squares
from diagnostics import RESULTS
from optimise import generate,SCENARIOS
TRAIN=(.35,.60,.85,1.15,1.40)
HOLDOUT=(.45,.75,1.25,1.50)
def shape(k,x):return -math.expm1(-k*x)/(-math.expm1(-k))
def fit_fixture(specs,seed=781):
    rng=random.Random(seed);out=[]
    for s in specs:
        # New, separately designed curve and random noise, not observed company experiment.
        truth=s['curvature']*rng.uniform(.80,1.20)
        train=[dict(multiplier=x,outcome_ratio=shape(truth,x)*rng.uniform(.97,1.03)) for x in TRAIN]
        hold=[dict(multiplier=x,outcome_ratio=shape(truth,x)*rng.uniform(.97,1.03)) for x in HOLDOUT]
        fit=least_squares(lambda p:[shape(float(p[0]),z['multiplier'])-z['outcome_ratio'] for z in train],x0=[.8],bounds=([.1],[3.]))
        k=float(fit.x[0]);pred=[shape(k,z['multiplier']) for z in hold];mape=sum(abs(p-z['outcome_ratio'])/z['outcome_ratio'] for p,z in zip(pred,hold))/len(hold)
        out.append(dict(campaign_id=s['campaign_id'],assumed_prior_curvature=s['curvature'],fixture_true_curvature=truth,fit_curvature=k,train=train,holdout=[dict(z,predicted_ratio=p) for z,p in zip(hold,pred)],holdout_mape=mape,real_experiment=False))
    return out
def run():
    specs=[s for c in generate() if c['mode']=='readiness' for s in c['specs']]
    data=fit_fixture(specs)
    (RESULTS/'response_calibration.json').write_text(json.dumps(data,indent=2)+'\n')
    print('curves',len(data),'mean holdout MAPE',sum(x['holdout_mape'] for x in data)/len(data))
    return data
if __name__=='__main__':run()
