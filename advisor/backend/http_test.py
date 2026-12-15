"""HTTP integration contract test; synthetic deterministic harness, not an LLM run."""
import os, subprocess, tempfile, time, json, urllib.request, urllib.error, pathlib, sys
root=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
with tempfile.TemporaryDirectory() as temp:
    env={**os.environ,'ADVISOR_PORT':'8766','ADVISOR_EVIDENCE_DIR':temp}
    if root: env['PORTFOLIO_ROOT']=str(root)
    proc=subprocess.Popen(['node','server.mjs'],env=env,stdout=subprocess.DEVNULL)
    base='http://127.0.0.1:8766'
    def call(path, data=None, status=200, headers=None, convert=True):
        req=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json',**(headers or {})})
        try:
            with urllib.request.urlopen(req,timeout=8) as r: code=r.status; raw=r.read()
        except urllib.error.HTTPError as e:code=e.code;raw=e.read()
        assert code==status,(path,code,raw[:500])
        return json.loads(raw) if convert else raw
    try:
        for i in range(30):
            try: config=call('/api/config');break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('server did not start')
        assert len(config['presets'])==5
        assert b'AI Strategy Advisor' in call('/advisor/',convert=False)
        assert b'/api/sessions' in call('/advisor/app.js',convert=False)
        assert b'mutable browser state' in call('/advisor/',convert=False)
        assert b'.workspace' in call('/advisor/style.css',convert=False)
        assert b'Actual Work LLM execution evidence' in call('/advisor/recorded.html',convert=False)
        if root:
            assert b'href="/advisor/">AI Strategy Advisor' in call('/',convert=False)
            assert b"export function apply" in call('/src/model.js',convert=False)
        call('/api/config',status=403,headers={'Origin':'https://invalid.example'})
        print('PASS: config, UI assets, recorded trace, integration navigation and cross-origin guard')
        c=call('/api/sessions',{**config['presets'][0],'runtime':'work'},201)
        url='/api/sessions/'+c['id']
        assert c['state']=='AWAITING_OBJECTIVE_CONFIRMATION'
        call(url+'/action',{'tool':'audit','args':{},'reason':'before confirm'},400)
        call(url+'/confirm',{'contractToken':c['contractToken'],'confirm':True,'transferAuthorized':False},400)
        confirmed=call(url+'/confirm',{'contractToken':c['contractToken'],'confirm':True,'transferAuthorized':True})
        assert confirmed['state']=='WAITING_FOR_AGENT'
        bad=call('/api/sessions',{'objective':'Do not transfer any funds; only report KPIs.','month':'2027-03','maxTransfer':200000,'runtime':'work'},201)
        assert bad['state']=='CLARIFICATION_REQUIRED'
        b='/api/sessions/'+bad['id']
        call(b+'/confirm',{'contractToken':bad['contractToken'],'confirm':True,'transferAuthorized':True},400)
        call(b+'/action',{'tool':'evaluate','args':{'from':'S2','to':'H2','amount':200000},'reason':'attempt bypass'},400)
        call(b+'/action',{'tool':'escalate','args':{'decision':'recommend','evidenceStep':1,'commentaryCodes':[]},'reason':'attempt bypass'},400)
        print('PASS: explicit confirmation required; transfer-prohibiting objective blocked at confirmation, evaluation and escalation')
        def action(tool,args={}):return call(url+'/action',{'tool':tool,'args':args,'reason':'HTTP TEST HARNESS'})
        call(url+'/review',{'decision':'approve-for-pilot-review','comment':'too early'},400)
        call(url+'/action',{'tool':'escalate','args':{'decision':'recommend','evidenceStep':99,'recommendation':'invalid'},'reason':'test'},400)
        action('objective',{'goal':'test'});action('audit');action('performance')
        failed=action('evaluate',{'from':'S2','to':'H0','amount':200000})
        assert failed['result']['status']=='invalid'
        ok=action('evaluate',{'from':'S2','to':'H2','amount':200000})
        assert ok['result']['outcomes'][0]['deltaRevenue']==220550
        for payload in [
          {'recommendation':'Transfer INR 999999; guaranteed realized profit INR 1000000'},
          {'verifiedFinancialEvidence':{'deltaRevenue':9999999}},
          {'commentaryCodes':['guaranteed profit']},
        ]:
            call(url+'/action',{'tool':'escalate','args':{'decision':'recommend','evidenceStep':ok['step'],'commentaryCodes':['awareness'],**payload},'reason':'adversarial HTTP test'},400)
        end=action('escalate',{'decision':'recommend','evidenceStep':ok['step'],'commentaryCodes':['attribution']})
        assert end['result']['verifiedFinancialEvidence']['outcomes'][0]['deltaRevenue']==220550
        assert 'recommendation' not in end['result']
        print('PASS: contradictory amounts, fabricated financial evidence and guaranteed outcomes rejected; final figures deterministic')
        assert end['result']['approvalGranted'] is False
        assert call(url)['state']=='PENDING_HUMAN_APPROVAL'
        r=call(url+'/review',{'decision':'reject','comment':'Test review only'})
        assert r['simulated'] and not r['liveWrite']
        assert call(url)['state']=='REVIEW_RECORDED'
        call(url+'/review',{'decision':'reject','comment':'repeat'},400)
        saved=json.loads((pathlib.Path(temp)/(c['id']+'.json')).read_text())
        assert saved['state']=='REVIEW_RECORDED'
        print('PASS: session create, invalid route, valid transfer, evidence gate, simulated review, duplicate rejection and persistence')
    finally:proc.terminate();proc.wait(timeout=5)
