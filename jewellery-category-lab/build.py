import json,csv,base64
a=[dict(x,cohort=k,identifier=x.get('id') or x['name'],limitation='Category-level diamond tag, weight basis and grade unverified' if x['brand']=='BlueStone' else 'Indexed product page, availability unconfirmed') for k,file in [('Original','market.jsonl'),('Extension','additions.jsonl')] for x in map(json.loads,open(file))]
with open('Benchmark-V2.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
s=open('page').read().replace('DATA',json.dumps(a).replace('<','\\u003c')).replace('MODEL',open('model.js').read()).replace('EXTRA',open('extra.js').read()).replace('COVER','./concept.png')
open('index.html','w').write(s)
open('Collection-V2.html','w').write(s.split('<nav')[0]+'<main><a href="./">← Foldlight</a> · <a href="../">Portfolio</a><p>Independent concept study. No affiliation with Titan, Mia or BlueStone.</p><div id="art"></div></main><script>'+s.split('<script>')[1].rsplit('render()',1)[0]+"""document.querySelector('#art').innerHTML=head('Collection study / twelve concepts')+board(plan(base,false))+'</br>All economics simulated at 5% discount. GC deducts variable expenses from gross profit.';</script></html>""")
