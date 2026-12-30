"""Separate binary quantity-choice formulation using exported unit costs and simulated requests."""
import scipy.optimize as so, numpy as np, json, math,csv
rows=[]
for i,c in enumerate(json.load(open('crosscheck.json'))):
 a,o=c['a'],c['o']
 m,cap=c['supplier'][2],c['supplier'][5]
 matrix=[];profit=[]
 for j,x in enumerate(a):
  gc=x['net']*(1-o['sell']/100)-o['ship']-x['cost']
  inc=gc-o['loss']*22
  if inc<=0 or gc<o['minimum']*.01*x['net']: continue
  for n in range(m,max(x['want'],m)+1):
   matrix.append([int(j==k) for k in range(12)]+[math.ceil(x['cost']*n/1000),n])
   profit.append(min(n,x['want'])*inc-max(0,n-x['want'])*.02*x['cost'])
 if matrix:
  sol=so.milp(-np.array(profit),integrality=1,bounds=so.Bounds(0,1),constraints=so.LinearConstraint(np.array(matrix).T,0,[1]*12+[o['budget'],cap]),options={'mip_rel_gap':0})
  assert sol.success
  optimum=-sol.fun
 else: optimum=0
 actual=sum(x['value'] for x in a)
 assert abs(actual-optimum)<1e-5,(actual,optimum)
 rows.append([i,o['budget'],o['vendor'],actual,optimum,abs(optimum-actual)])
with open('milp.csv','w') as f:
 w=csv.writer(f);w.writerow(['case','cap_k','supplier_index','DP','MILP','difference']);w.writerows(rows)
print('PASS',len(rows),'MILP comparisons including empty feasible buys')
