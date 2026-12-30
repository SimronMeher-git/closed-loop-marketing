from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=__import__('os').getenv('CHROME'),args=['--no-sandbox'])
 for width in [375,1440]:
  t=b.new_page(viewport={'width':width,'height':850})
  errors=[]
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto(Path('index.html').resolve().as_uri())
  print(errors)
  for i in range(6):
   t.locator('nav button').nth(i).click(timeout=3000)
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'),i
   if i==0:
    t.locator('select').first.select_option(label='ring')
    assert '60 matching' in t.inner_text('main')
   if i==2:t.locator('main button').nth(7).click()
   if i==3:
    t.get_by_text('Stress',exact=True).first.click()
    assert 'Hold launch' in t.inner_text('main')
    t.get_by_text('Base',exact=True).first.click()
    t.fill('[name=gold]','99')
    assert not t.evaluate('document.querySelector("form").checkValidity()')
    t.fill('[name=gold]','4')
    t.locator('form button').click()
    assert t.evaluate('o.gold')==4
   if i==5:
    t.get_by_text('Beryl',exact=True).click()
    assert 'Delay launch' in t.inner_text('main')
  assert not errors,errors
  print(width,'PASS')
