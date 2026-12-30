import os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('evidence');out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
 log={'Chromium':b.version,'runs':[]}
 for w,h in [(1440,900),(1280,800),(390,844)]:
  t=b.new_page(viewport={'width':w,'height':h})
  errors=[]
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  t.set_default_timeout(4500)
  t.goto(Path('index.html').resolve().as_uri())
  def nav(i):t.locator('nav button').nth(i).click()
  def btn(x):t.get_by_role('button',name=x,exact=True).click()
  def see(x):assert x in t.inner_text('main'),x
  def edit(k,v):t.fill('[name='+k+']',str(v))
  def snap(n):
   t.evaluate('scrollTo(0,0)')
   t.screenshot(path=out/f'{w}-{n}.png',full_page=True)
  def fit():
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert t.evaluate("""[...document.querySelectorAll('button, h2, h3, label, .box, .pieces section, aside')].every(x=>x.scrollWidth<=x.clientWidth+1)""")
   assert t.evaluate("""[...document.querySelectorAll('.scroll')].every(x=>x.scrollWidth<=x.clientWidth||getComputedStyle(x).overflowX=='auto')""")
  for i in range(7):
   nav(i);fit();snap(i)
  nav(0)
  t.locator('select').nth(4).select_option(label='All')
  see('243 matching')
  t.locator('summary').click()
  assert t.locator('#screen a').count()==243
  assert t.evaluate("""[...document.querySelectorAll('#screen a')].every(x=>/^https:/.test(x.href)&&x.textContent.trim()&&['www.bluestone.com','www.miabytanishq.com'].includes(x.hostname))""")
  for i,v in [(4,'Extension'),(0,'earring'),(2,'Under 1g'),(3,'Diamond tagged')]:t.locator('select').nth(i).select_option(label=v)
  assert 0<t.locator('#screen a').count()<16
  nav(1);t.locator('select').first.select_option(label='1');see('Current ranking • Giftable')
  nav(2);btn('8');see('Review ·');assert t.locator('.piece').count()==12
  nav(3);see('APPROVE PILOT');see('₹70,904');see('₹1,76,084')
  btn('Upside');see('₹2,32,951');btn('Stress');see('DEFER LAUNCH')
  btn('Base')
  for k,v,expect in [('budget',100,'62,206'),('budget',300,'5,467'),('ready',0,'missing')]:
   edit(k,v);btn('Apply assumptions');see('DEFER LAUNCH');see(expect)
   assert not t.locator('button:has-text("Freeze this")').count()
  btn('Base');edit('proc',5);see('Unapplied changes');assert t.locator('button:has-text("Freeze this")').is_disabled();btn('Apply assumptions');nav(4);assert t.input_value('[name=proc]')=='5'
  btn('Base');see('₹65,680');nav(5);btn('Beryl');see('REVISE COMMERCIAL PLAN');see('Delay launch');snap('late')
  nav(3);edit('launch',95);btn('Apply assumptions');see('APPROVE PILOT')
  btn('Freeze this approved proposal');see('Locked simulation · Beryl')
  nav(3);btn('Base');btn('Freeze this approved proposal')
  nav(4);btn('Stress');nav(6);see('Locked simulation · Aster')
  for v,expected in [(-20,'43,048'),(-30,'27,960'),(-40,'9,674'),(-50,'-2,577')]:
   edit('change',v);btn('Stress fixed lot')
   assert expected in t.locator('.grid .box').nth(4).inner_text()
  snap('loss');edit('extra',-10);btn('Stress fixed lot');see('Total discount must')
  nav(0);assert t.locator('select').first.input_value()=='earring'
  t.goto(Path('Collection-V2.html').resolve().as_uri())
  assert t.locator('.piece').count()==12 and t.evaluate('document.images[0].naturalWidth>0')
  fit();snap('board')
  assert not errors,errors
  log['runs'].append(dict(width=w,height=h,modules=7,errors=errors,result='PASS'))
  print(w,'PASS',flush=True)
  t.close()
(out/'browser.json').write_text(json.dumps(log,indent=2))
