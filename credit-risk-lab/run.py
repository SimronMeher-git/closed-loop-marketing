"""Run from this directory with Python 3.12."""
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import hashlib, io, json, urllib.request, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (average_precision_score,roc_auc_score,auc,precision_recall_curve,
    brier_score_loss,confusion_matrix,precision_score,recall_score)

seed=41
out=Path('results')
out.mkdir(exist_ok=True)
url='https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip'
file=Path('uci.zip')
if not file.exists():
    urllib.request.urlretrieve(url,file)
assert hashlib.sha256(file.read_bytes()).hexdigest()=='56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602'
with zipfile.ZipFile(file) as z:
    d=pd.read_excel(io.BytesIO(z.read(z.namelist()[0])),header=1,index_col='ID')
y=d.pop('default payment next month')
cat=['PAY_'+i for i in '023456']
num=['LIMIT_BAL']+[a+str(i) for a in ('BILL_AMT','PAY_AMT') for i in range(1,7)]
X=d[cat+num]
assert d.shape==(30000,23) and d.index.is_unique and not d.isna().any().any()
assert y.isin([0,1]).all()
a,t=train_test_split(d.index,test_size=.2,stratify=y,random_state=seed)
r,v=train_test_split(a,test_size=.25,stratify=y.loc[a],random_state=seed)
assert len(set(r)|set(v)|set(t))==30000==len(r)+len(v)+len(t)
train=d.loc[r].assign(defaulted=y.loc[r])
train.describe().T.to_csv(out/'summary.csv')
train[num+['defaulted']].corr(method='spearman').to_csv(out/'spearman.csv')
for c in cat+['MARRIAGE','EDUCATION','SEX']:
    train[c].value_counts().sort_index().to_csv(out/(c+'.csv'))
late=train.PAY_0.ge(2)
table=pd.crosstab(late,train.defaulted)
chi,p,_,expected=chi2_contingency(table,correction=False)
assert expected.min()>5
print(table,chi,p,expected.min(),train.groupby(late).defaulted.mean())
print(train[num+['defaulted']].corr(method='spearman').defaulted)
print(train.LIMIT_BAL.describe(),train.BILL_AMT1.corr(train.BILL_AMT2,method='spearman'))
models={
'Logistic':make_pipeline(ColumnTransformer([('codes',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cat),
    ('money',StandardScaler(),num)]),LogisticRegression(max_iter=1500,C=1)),
'Boosting':HistGradientBoostingClassifier(categorical_features=cat,max_iter=120,learning_rate=.06,
    max_leaf_nodes=15,min_samples_leaf=50,l2_regularization=2,early_stopping=False,random_state=seed)}
# Encode status as nominal categories including negative codes, using train vocabulary only.
for c in cat:
    X=X.assign(**{c:pd.Categorical(X[c],categories=sorted(train[c].unique()))})
def score(model,ids):
    return model.predict_proba(X.loc[ids])[:,1]
val={}
for name,m in models.items():
    m.fit(X.loc[r],y.loc[r])
    val[name]=score(m,v)
best=max(val,key=lambda n:average_precision_score(y.loc[v],val[n]))
grid=np.arange(102)/100
def counts(labels,probs,h):
    return confusion_matrix(labels,probs>=h,labels=[0,1]).ravel().tolist()
def policy(probs,miss,false):
    costs=[]
    for h in grid:
        tn,fp,fn,tp=counts(y.loc[v],probs,h)
        costs.append(fn*miss+fp*false)
    return float(grid[np.argmin(costs)])
cases=[(10000,.2,.25,500),(10000,.4,.5,500),(10000,.6,.75,500),(10000,.4,.5,1000)]
locked={n:[policy(q,e*l*b,f) for e,l,b,f in cases] for n,q in val.items()}
(out/'lock.json').write_text(json.dumps([best,locked]))
imp=permutation_importance(models[best],X.loc[v],y.loc[v],scoring='average_precision',n_repeats=3,random_state=seed)
pd.DataFrame(dict(feature=X.columns,drop=imp.importances_mean,sd=imp.importances_std)).sort_values('drop',ascending=False).to_csv(out/'importance.csv',index=False)
print(best,locked)
test={n:score(m,t) for n,m in models.items()}
rows=[]
for split,ids,preds in [('validation',v,val),('test',t,test)]:
    labels=y.loc[ids]
    audit=pd.DataFrame({'actual':labels,**preds})
    audit.to_csv(out/(split+'.csv'),index=False)
    for n,q in preds.items():
        h=locked[n][1]
        pr,re,_=precision_recall_curve(labels,q)
        rows.append([split,n,roc_auc_score(labels,q),average_precision_score(labels,q),auc(re,pr),
            brier_score_loss(labels,q),h,precision_score(labels,q>=h,zero_division=0),recall_score(labels,q>=h),*counts(labels,q,h)])
        audit.groupby(pd.cut(q,np.linspace(0,1,11),include_lowest=True),observed=True).agg(
            N=('actual','size'),predicted=(n,'mean'),observed=('actual','mean')).to_csv(out/(split+n+'.csv'))
metrics=pd.DataFrame(rows,columns='split model ROC AP PR_trap Brier cutoff precision recall TN FP FN TP'.split())
metrics.to_csv(out/'metrics.csv',index=False)
print(metrics.to_string(index=False))
q=test[best]
s=[]
for h,(e,l,b,f) in zip(locked[best],cases):
    tn,fp,fn,tp=counts(y.loc[t],q,h)
    s.append([e,l,b,f,h,fp,fn,tp,fn*e*l*b+fp*f,(fn+tp)*e*l*b,(tn+fp)*f])
sc=pd.DataFrame(s,columns='EAD LGD avoidable FP_cost cutoff FP FN TP regret none all'.split())
sc.to_csv(out/'scenarios.csv',index=False)
print(sc.to_string(index=False))
tiers=pd.DataFrame(dict(pd_est=q,actual=y.loc[t])).groupby(pd.cut(q,[0,.1,.3,.6,1.01],right=False),observed=True).agg(
    N=('actual','size'),PD=('pd_est','mean'),defaults=('actual','sum'),rate=('actual','mean'),illustrative_loss=('pd_est',lambda x:x.sum()*4000))
tiers.to_csv(out/'tiers.csv')
print(tiers)
for ids in (r,v,t):
    print(len(ids),y.loc[ids].sum())
for g in [1,2]:
    mask=d.loc[t].SEX.eq(g)
    print('SEX',g,counts(y.loc[t][mask],q[mask],locked[best][1]))
