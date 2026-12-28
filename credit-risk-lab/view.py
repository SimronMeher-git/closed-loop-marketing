from pathlib import Path
import pandas as pd
data=pd.read_csv('results/scenarios.csv').to_json(orient='records')
Path('index.html').write_text('''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Credit Risk Analytics Lab</title>
<style>body{background:#f3f5ef;color:#122f39;font:17px/1.5 system-ui;margin:5% auto;padding:0 5%;max-width:820px}header{color:#126457;font-weight:bold;letter-spacing:2px}h1{line-height:1.08;font-size:clamp(32px,6vw,58px)}section{background:#123943;color:white;padding:5%;border-radius:16px}select{padding:10px;max-width:100%;font:inherit}article{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:16px;margin:24px 0}b{display:block;font-size:27px;color:#91e6cd}small{display:block}progress{width:100%;accent-color:#159779}</style>
<p><a href="../">← Portfolio</a> · <a href="https://github.com/SimronMeher-git/closed-loop-marketing/tree/main/credit-risk-lab">Methods and source</a></p><header>UCI / TAIWAN &nbsp; 2005</header><h1>Credit Risk Analytics Lab</h1>
<p>Gradient boosting ranked next-month default risk on 6,000 held-out clients. Test ROC-AUC was 0.782 and average precision was 0.553. Logistic regression scored 0.770 and 0.532.</p>
<section><label for=s>Illustrative review economics</label><br><select id=s><option>Lower avoidable loss</option><option selected>Base assumptions</option><option>Higher avoidable loss</option><option>Double false-alert cost</option></select>
<p id=assume></p><div aria-live=polite><article id=cards></article><span id=label></span><progress aria-label="Default recall" id=bar max=1327></progress><p id=cost></p></div></section>
<h2>How to read the trade-off</h2><p>Each scenario uses its own validation-selected cutoff. Lower cutoffs catch more defaults and send more non-defaulting clients to review. Avoidable cost combines missed preventable losses and false alerts. Exposure is fixed at NT$10,000 per client.</p>
<small>Educational simulation • No observed savings or fraud outcomes • Human review required<br>Yeh, I. (2009). <a href="https://doi.org/10.24432/C55S3H">Default of Credit Card Clients</a>, UCI, CC BY 4.0. Derived results.</small>
<script>const rows='''+data+''';
const el=id=>document.getElementById(id),fmt=x=>x.toLocaleString('en-US');
function draw(){const r=rows[el('s').selectedIndex];
el('assume').textContent=Math.round(r.LGD*100)+'% loss given default · '+r.avoidable*100+'% preventable · NT$'+fmt(r.FP_cost)+' per false alert';
el('cards').innerHTML=[['Cutoff',Math.round(r.cutoff*100)+'%'],['Flagged',fmt(r.TP+r.FP)],['Missed defaults',r.FN],['False alerts',fmt(r.FP)]].map(([k,v])=>'<div>'+k+'<b>'+v+'</b></div>').join('');
el('bar').value=r.TP;el('label').textContent=fmt(r.TP)+' of 1,327 defaults flagged';
el('cost').textContent='Illustrative avoidable cost NT$'+fmt(r.regret)+' vs NT$'+fmt(r.none)+' with no flags.'}
el('s').onchange=draw;draw()</script></html>''')
