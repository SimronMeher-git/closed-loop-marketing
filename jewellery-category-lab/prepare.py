import json,csv,statistics as st
a=[json.loads(x) for x in open('market.jsonl')]
with open('benchmark.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
print(len(a),len(set(x.get('id',x['name']) for x in a)))
for c in ['earring','pendant','ring']:
 for b in ['Mia','BlueStone']:
  d=[x for x in a if x['brand']==b and x['category']==c]
  p=[x['price'] for x in d if x['stone'].startswith('Diamond') and x['grams']<1]
  print(c,b,len(d),len(p),st.median(p) if p else '-',sum(v<15000 for v in p))
print(sum('workwear' in x.get('occasion','').lower() for x in a))
