"""Audit saved predictions without importing the training pipeline."""
import json
import pandas as pd
import numpy as np
from scipy.stats import rankdata
from sklearn.metrics import average_precision_score,precision_recall_curve,auc
from pathlib import Path
p=Path('results')
best,locks=json.loads((p/'lock.json').read_text())
metrics=pd.read_csv(p/'metrics.csv')
cases=pd.read_csv(p/'scenarios.csv')
v=pd.read_csv(p/'validation.csv')
assert best==max(locks,key=lambda n:average_precision_score(v.actual,v[n]))
for m in metrics.itertuples():
    df=pd.read_csv(p/(m.split+'.csv'))
    q=df[m.model].values
    y=df.actual.values.astype(bool)
    assert len(q)==6000 and y.sum()==1327 and ((q>=0)&(q<=1)).all()
    hit=q>=m.cutoff
    assert m.cutoff==locks[m.model][1]
    assert [sum(mask) for mask in (~hit&~y,hit&~y,~hit&y,hit&y)]==[m.TN,m.FP,m.FN,m.TP]
    pos=y.sum()
    roc=(rankdata(q)[y].sum()-pos*(pos+1)/2)/(pos*(len(q)-pos))
    pr,re,_=precision_recall_curve(y,q)
    np.testing.assert_allclose([roc,average_precision_score(y,q),auc(re,pr),np.mean((q-y)**2),m.TP/hit.sum(),m.TP/pos],
        [m.ROC,m.AP,m.PR_trap,m.Brier,m.precision,m.recall])
    cal=pd.read_csv(p/(m.split+m.model+'.csv'))
    assert cal.N.sum()==6000
    np.testing.assert_allclose([cal.N@cal.observed,cal.N@cal.predicted],[pos,q.sum()])
    print('PASS',m.split,m.model,'metrics, matrix and calibration totals')
for n in locks:
    for i,c in cases.iterrows():
        miss=c.EAD*c.LGD*c.avoidable
        def cost(h):
            flagged=v[n]>=h
            return ((~flagged)*v.actual*miss+flagged*(1-v.actual)*c.FP_cost).sum()
        assert min([j/100 for j in range(102)],key=cost)==locks[n][i]
        if n==best:
            assert c.cutoff==locks[n][i]
            test=pd.read_csv(p/'test.csv')
            f=test[n]>=c.cutoff
            assert sum(f & test.actual.eq(0))==c.FP and sum(~f & test.actual.eq(1))==c.FN
            assert c.regret==miss*c.FN+c.FP_cost*c.FP
            assert c.none==1327*miss and c['all']==4673*c.FP_cost
    print('PASS',n,'four validation minima')
tiers=pd.read_csv(p/'tiers.csv')
assert tiers.N.sum()==6000 and tiers.defaults.sum()==1327
np.testing.assert_allclose(tiers.illustrative_loss.sum(),4000*test[best].sum())
print('PASS scenario costs and tier totals')
