let frozen=lock(base),shockNow={...shock}
function gate(a){
 let v=verdict(o,a),t=total(a),[, ,m,l,,cap]=offers[o.vendor]
 return '<aside class="'+(v.ok?'green':'red')+'"><small>SIMULATED DECISION · OPTIMIZED PROPOSAL ONLY</small><h3>'+v.status+'</h3>'+R(t.value)+' incremental − '+R(o.fee)+' launch fee = <b>'+R(v.profit)+'</b> if committed · must be positive and ≥ '+R(o.target)+'<br>'+R(t.spend)+' / '+R(o.budget*1000)+' · '+t.stock+'/'+cap+' units · MOQ '+m+' · GC floor '+o.minimum+'%<br>'+offers[o.vendor][0]+' · order D'+o.order+' + '+l+' transit + '+o.inspect+' QA = D'+v.end+' vs launch D'+o.launch+'<br><b>'+(v.reasons.join(' · ')||'Assumed gates clear. Human approval still required.')+'</b>'+(v.ok?'':'<br>No order recommended. Deferral avoids the uncommitted '+R(o.fee)+' fee. No loss booked.')+'</aside>'
}
function freezeBuy(){frozen=lock(o);shockNow={...shock};go(6)}
function postApply(f){
 let n=Object.fromEntries([...new FormData(f)].map(([k,v])=>[k,+v]))
 try{stress(frozen,n)}catch(e){document.querySelector('#warn').textContent=e.message;return}
 shockNow=n;render()
}
function downside(){
 let c=frozen.o,s=shockNow,r=stress(frozen,s),t=total(r),b=total(frozen.a),profit=t.value-c.fee
 let paths=[0,-20,-30,-40,-50].map(change=>[change,total(stress(frozen,{...s,change}))])
 let first=Array.from({length:101},(_,i)=>-i).find(change=>total(stress(frozen,{...s,change})).value<c.fee)
 return head('After the purchase order')+note('Locked simulation · '+offers[c.vendor][0]+' · '+b.stock+' units · '+R(b.spend)+' · original budget '+R(c.budget*1000)+'. Starts with the approved Base simulation. Finance edits never change this lot. Replace it only via Freeze in Finance.')+
 '<form onsubmit="event.preventDefault();postApply(this)"><div class=grid>'+Object.entries(limits).map(([k,[min,max]],i)=>'<label>'+['Demand Δ %','Ticket Δ %','Discount Δ pp','Age in days','Carry % / 30d','Demand captured %'][i]+'<input required type=number name="'+k+'" min="'+min+'" max="'+max+'" value="'+s[k]+'"></label>').join('')+'</div><p id=warn role=alert></p><button class=on>Stress fixed lot</button> <button type=button onclick="shockNow={...shock};render()">Reset shocks</button></form>'+
 cards([['Sold / left',t.sold+' / '+t.left],['Sell-through',P(t.st)],['Unsold at cost',R(r.reduce((v,x)=>v+x.left*x.cost,0))],['GC',R(t.contribution)],['After fee',R(profit)],['Break-even units',t.be]])+
 note('First loss in 1-point demand steps from zero, holding other edits fixed • '+(first===undefined?'none':first+'%')+'. Unit break-even assumes current mix and ending reserve.')+
 table('Demand|Sold|Left|Stock at cost|Sell-through|GC|After fee',paths.map(([d,v])=>[d+'%',v.sold,v.left,R(v.spend-v.revenue+v.gross),'<i style="width:'+Math.round(90*v.st)+'px"></i> '+P(v.st),R(v.contribution),R(v.value-c.fee)]))+
 note(profit<=0?'Stop repeat orders. Move slow lines to stores with waitlists. Test clearance only after checking unit GC. Cap paid marketing at incremental gains.':t.left?'Pause repeat buys on leftovers. Transfer to high-intent stores and test gift messaging before markdown.':'Check waitlists before replenishing. Protect full-price sales and avoid broad discounts.')+
 table('Committed SKU|Cost each|Opening|Sold|Aged units|GC/unit|After carry',r.filter(x=>x.stock).map(x=>[x.name,R(x.cost),x.stock,x.sold,x.left,R(x.gc),R(x.value)]))+'<p>Age scales the ending reserve only. Demand covers one sales period. Capture is applied to requests before the stock cap. Returns excluded. The launch fee is committed here.</p>'
}
function policies(a){
 return head('Buying policies')+table('Cap · rule|Styles|Spend|GC|GC / spend|Fill|Sell-through|Left at cost|After fee', [...new Set([o.budget,Math.min(554,o.budget)])].flatMap(budget=>[false,'greedy',true].map((p,i)=>{
 let r=budget==o.budget&&p===true?a:plan({...o,budget},p),t=total(r)
 return [budget+'k · '+['Equal','Greedy','Optimized'][i],r.filter(x=>x.stock).length,R(t.spend),R(t.contribution),P(t.contribution/t.spend||0),P(t.fill),P(t.st),R(t.spend-t.revenue+t.gross),R(t.value-o.fee)]
 })))+'<p>Greedy fills the highest incremental contribution per rupee first. All three use the same constraints within each cap. Values assume commitment. Only the optimized plan goes to the decision gate.</p>'
}
const motifs=['Soft kite','Offset stair','Wave fold','Split fan','Tapered blade','Slanted ridge','Crescent','Open eye','Pinched band','Bevelled ridge','Low wave','Flared crown']
function sketch(i){
 const j=i%4,f=Math.floor(i/4),path=[
 'M-35 0 Q-8 -14 10 -25 L36 0 10 23 Q-8 12 -35 0Z',
 'M-36 0 L-20 -18 H5 V-28 H33 V12 H10 V22 H-13 Z',
 'M-39 3 Q-18 -34 10 -14 Q24 -5 38 -15 Q17 24 -10 12 Q-26 4 -39 3Z',
 'M-35 0 L22 -30 36 -8 12 0 36 8 22 30 Z',
 'M-42 0 Q-6 -11 29 -15 L42 0 29 15 Q-6 11 -42 0Z',
 'M-42 0 L20 -21 40 -9 30 16 -20 13Z',
 'M-44 0 Q0 -48 44 0 Q2 -14 -44 0Z',
 'M-43 0 Q0 -52 43 0 Q0 52 -43 0Z M-19 0 Q0 17 20 0 Q0 -17 -19 0Z',
 'M-42 3 Q-10 1 0 -14 Q9 2 42 3 L39 12 Q0 19 -39 12Z',
 'M-42 2 L-20 -6 20 -12 42 3 34 11 -28 10Z',
 'M-42 1 Q-17 -20 3 -8 T42 2 L38 11 Q20 17 0 5 T-38 12Z',
 'M-42 4 L-17 -4 0 -22 17 -4 42 4 34 11 0 3 -34 11Z'][i]
 let gems=''
 for(let k=0;k<j;k++){
 let x=(k-(j-1)/2)*11,y=i==7?-17:i==6?-15:i==11?-5:0
 gems+='<g transform="translate('+x+' '+y+')"><circle r="4.5" fill="#fff" stroke="#a47536"/><path d="M-4 0L0 -4 4 0 0 4Z" fill="#bed4de"/><circle r="2" fill="#fff"/></g>'}
 const icon='<path fill-rule="evenodd" d="'+path+'" stroke="#996427" stroke-width=".8" fill="url(#au'+i+')"/><path d="'+(i==7?'M-42 0 Q0 -45 42 0':i==6?'M-41 -1 Q0 -37 41 -1':i==11?'M-39 5 L0 -11 39 5':'M-33 1 L9 -3 30 0')+'" stroke="#fff1c1" stroke-width="1.5" fill="none"/>'
 return '<svg class="piece" viewBox="0 0 240 132" role="img" aria-label="'+motifs[i]+' '+range[i][1]+'"><defs><linearGradient id="au'+i+'" x2=".25" y2="1"><stop stop-color="#8b511b"/><stop offset=".3" stop-color="#f6d68c"/><stop offset=".49" stop-color="#ffedb7"/><stop offset=".5" stop-color="#a4631e"/><stop offset=".86" stop-color="#fbd587"/><stop offset="1" stop-color="#bc8536"/></linearGradient></defs>'+
 (f===0?'<g transform="translate(66 63) rotate(-22)">'+icon+(j===2?gems.split('</g>')[0]+'</g>':'')+'</g><g transform="translate(174 63) scale(-1 1) rotate(-22)">'+icon+(j===2?gems.split('</g>')[1]+'</g>':gems)+'</g>':f===1?'<ellipse cx="120" cy="20" rx="7" ry="12" fill="none" stroke="url(#au'+i+')" stroke-width="5"/><g transform="translate(120 71) rotate(90)">'+icon+gems+'</g>':'<ellipse cx="120" cy="69" rx="53" ry="37" fill="none" stroke="url(#au'+i+')" stroke-width="'+(9+j*1.6)+'"/><g transform="translate(120 35)">'+icon+gems+'</g>')+'</svg>'
}
function board(a){
 return '<img class=hero src="COVER" alt="Concept mood study of a folded gold collection"><p>Proposed concepts · illustrative front views, not manufactured pieces or engineering drawings. Base reference economics. Stud prices and stones cover the pair. Step and Span use asymmetric accents. Pendants exclude chains. Rings show band width.</p><div class=pieces>'+a.map((x,i)=>'<section><small>0'+(1+Math.floor(i/4))+' / '+x.type+' · '+['First purchase','Office','Self-purchase','Occasion','First purchase','Gifting','Everyday','Occasion','Stacking','Workwear','Self-purchase','Milestone'][i]+'</small>'+sketch(i)+'<h3>'+x.name+' · '+R(x.ticket)+'</h3>'+motifs[i]+' · '+['5 × 4','5.5 × 4','6 × 4','7 × 5','9 × 3','10 × 4','11 × 4','12 × 6','1.6','1.8','2','2.2'][i]+' mm<br>14K yellow gold · '+x.g+' g<br>'+(x.stones?x.stones+' × 0.01 ct natural diamond':'Plain gold')+'<hr>Cost '+R(x.cost)+' · GC '+R(x.gc)+'<br>GC '+P(x.gc/x.net)+' · Gross margin '+P(x.gm/x.net)+'</section>').join('')+'</div>'
}
