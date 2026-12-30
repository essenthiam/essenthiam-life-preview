"""Exercise web client + Firestore emulator using a disposable test origin and mock Auth."""
from pathlib import Path
import json
import shutil
import sys
import urllib.error
import urllib.request
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.build import render, hash_script
from rules import HOST, PROJECT, token, check, opener, access

project='el51-demo51-preview'
origin='https://'+project+'.web.app'
app='1:123456789:web:abcdef'
config=dict(apiKey='AIza'+'x'*35,projectId=project,messagingSenderId='123456789',appId=app)
src=Path('index.html').read_text()
assert hash_script(src)==src
for bad in ('other','el51-test-prod','el51-other9-preview'):
    try:
        render(src,bad,app,config)
    except ValueError:
        continue
    raise AssertionError(bad)
html=render(src,project,app,config)
check('seed',access+'client',200,{'active':{'booleanValue':True}})
prefix='https://firestore.googleapis.com/v1/projects/'+project+'/'
commits=[]
def route_request(route):
    req=route.request
    if req.url in [origin+'/','https://wrong.invalid/']:
        return route.fulfill(content_type='text/html; charset=utf-8',body=html)
    headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'Authorization, Content-Type',
             'Access-Control-Allow-Methods':'POST, GET, OPTIONS','Content-Type':'application/json'}
    if req.method=='OPTIONS':
        return route.fulfill(status=204,headers=headers)
    if req.url.startswith('https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?'):
        return route.fulfill(headers=headers,body=json.dumps(dict(localId='client',idToken=token('client'),
                                  refreshToken='mock',expiresIn='3600')))
    if not req.url.startswith(prefix):
        return route.abort()
    url=HOST+'/v1/projects/'+PROJECT+'/'+req.url[len(prefix):]
    body=req.post_data_buffer
    if body:
        body=body.replace(('projects/'+project+'/').encode(),('projects/'+PROJECT+'/').encode())
    local=urllib.request.Request(url,body,{'Authorization':req.headers['authorization'],
                                         'Content-Type':'application/json'},method=req.method)
    try:
        response=opener.open(local,timeout=20)
    except urllib.error.HTTPError as err:
        response=err
    if url.endswith(':commit'):
        commits.append(response.code)
    route.fulfill(status=response.code,headers=headers,body=response.read())

with sync_playwright() as engine:
    browser=engine.chromium.launch(executable_path=shutil.which('chromium'))
    def device():
        ctx=browser.new_context(service_workers='block')
        ctx.route('**/*',route_request)
        p=ctx.new_page()
        p.on('dialog',lambda d:d.accept())
        p.goto(origin)
        p.evaluate("""async()=>{
          if(!cloudReady()||!vaultId.includes(location.hostname))throw Error('origin');
          $('#vp').value=$('#vp2').value='fixture-2026-secret';
          $('#vaultform').requestSubmit();
        }""")
        p.wait_for_selector('[data-page]')
        return p
    login="""async()=>{await oneConnect('signInWithPassword','test@example.invalid','fixture-2026-secret');
        clearTimeout(effortTimer);await oneSync(true);return effortStatus}"""
    a=device()
    a.evaluate("change(()=>{S.name='Alice';drafts.test={body:'x'.repeat(720000)}});queue")
    status=a.evaluate(login)
    assert status.startswith('Sincronizado'),status
    b=device()
    status=b.evaluate(login)
    assert status.startswith('Sincronizado') and b.evaluate("S.name==='Alice'&&drafts.test.body.length===720000"),status
    b.evaluate("async()=>{window.previous=await oneRemote(await oneToken())}")
    a.evaluate("change(()=>{S.name='Cambio';drafts={}});queue")
    status=a.evaluate("async()=>{clearTimeout(effortTimer);await oneSync(true);return effortStatus}")
    assert status.startswith('Sincronizado'),status
    before=len(commits)
    assert b.evaluate("""async()=>{
      try{
        await oneUpload(previous.fields.payload.stringValue,previous,await oneToken());
        return false
      }catch(err){return true}
    }""")
    assert commits[before:] in ([403],[409],[400]),commits
    assert b.evaluate("async()=>{await oneSync(true);return S.name==='Cambio'&&!drafts.test}")
    a.goto('https://wrong.invalid/')
    assert a.evaluate("!cloudReady()&&!localStorage.getItem(vaultId)")
    a.wait_for_load_state('networkidle')
    for ctx in browser.contexts:
        ctx.unroute_all(behavior='wait')
        ctx.close()
    browser.close()
    print('Hosting guard, two devices, encrypted chunks and replacement OK')
