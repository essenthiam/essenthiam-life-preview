"""Offline-only upgrade and rollback using the actual ZIPs and synthetic records."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from pathlib import Path
import json,shutil,sys,tempfile,zipfile
from playwright.sync_api import sync_playwright

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from release.package import package, FILES, original
from tools.build import hash_script

def unpack(path):
    with zipfile.ZipFile(path) as z:
        assert set(z.namelist())==set(FILES)
        return {n:z.read(n) for n in FILES}

with tempfile.TemporaryDirectory() as d:
    out=Path(d)
    package(out)
    old=unpack(out/'Reversion-4e85dc4.zip')
    new=unpack(out/'Actualizar-5.1.zip')
assert old==original()
assert all(old[f]==new[f] for f in FILES if f not in ['index.html','sw.js'])
for data in (old,new):
    html=data['index.html'].decode()
    assert hash_script(html)==html
    assert 'essenthiam-life-v1' in html and 'essenthiam-preview' not in html
    assert 'documents/vaults/' in html and 'previewAccess' not in html
    assert 'iterations:600000' in html and 'AES-GCM' in html
    assert 'firebase.json' not in data
print('ZIPs, CSP, manifest identity, Drive and assets OK')

class App(BaseHTTPRequestHandler):
    files=old
    def do_GET(self):
        key=self.path.split('?')[0].removeprefix('/life/') or 'index.html'
        if key not in self.files:
            return self.send_error(404)
        content=self.files[key]
        self.send_response(200)
        self.send_header('Content-Type',{'html':'text/html; charset=utf-8','js':'text/javascript','png':'image/png','json':'application/json'}[key.split('.')[-1]])
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        self.wfile.write(content)
    def log_message(self,*args): pass

server=ThreadingHTTPServer(('127.0.0.1',0),App)
Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://localhost:{server.server_port}/life/'
pw='Ficticio-2026-prueba'
with sync_playwright() as engine:
    browser=engine.chromium.launch(executable_path=shutil.which('chromium'),
        args=['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost','--no-proxy-server'])
    ctx=browser.new_context()
    blocked=[]
    def allow_local(route):
        if route.request.url.startswith(origin):return route.continue_()
        blocked.append(route.request.url.split('?')[0])
        route.abort()
    ctx.route('**/*',allow_local)
    p=ctx.new_page()
    p.set_default_timeout(15000)
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('dialog',lambda d:d.accept(pw) if d.type=='prompt' else d.accept())
    cdp=ctx.new_cdp_session(p)
    cdp.send('WebAuthn.enable')
    cdp.send('WebAuthn.addVirtualAuthenticator',dict(options=dict(protocol='ctap2',ctap2Version='ctap2_1',
        transport='internal',hasResidentKey=True,hasUserVerification=True,isUserVerified=True,
        hasPrf=True,automaticPresenceSimulation=True)))
    e=p.evaluate
    def until(expr):
        for _ in range(200):
            if e(expr):return
            p.wait_for_timeout(100)
        raise AssertionError(expr)
    def unlock():
        p.fill('#vp',pw)
        if p.query_selector('#vp2'):p.fill('#vp2',pw)
        p.click('#vaultform button')
        p.wait_for_selector('[data-page]')
    def upgrade(files):
        App.files=files
        return e("""async()=>{const reg=await navigator.serviceWorker.ready;
            const prev=reg.active;
            await reg.update();
            const w=reg.installing||reg.waiting||reg.active;
            if(w===prev)throw Error('Worker did not change');
            if(!['activated','redundant'].includes(w.state))
              await new Promise(ok=>w.addEventListener('statechange',()=>{
                if(['activated','redundant'].includes(w.state))ok()
              }));
            return w.state
        }""")
    p.goto(origin)
    unlock()
    until('!!navigator.serviceWorker.controller')
    fixture=e(Path('tests/modules.js').read_text())
    e("""async data=>{
      S=data; S.name='Migración'; S.flourish={...S.flourish,palette:11,finish:'pearl'};
      drafts={draft:{body:'Ficticio'}};await save();go('Ajustes');
      await bioEnable();
      if(!localStorage.getItem(bioId))throw Error('Old PRF');
      const id='founder-test-01';
      localStorage.setItem(vaultId+'-account',id);
      oneSession={localId:id,refreshToken:'mock',idToken:'mock',until:Date.now()+600000};
      oneRole='founder';oneKeyPhrase=b64(randomBytes());
      oneWrap={format:2,wrap:{password:await oneWrapSecret(oneKeyPhrase,'Ficticio-2026-prueba',id),
           recovery:await oneWrapSecret(oneKeyPhrase,'old-fixture-recovery',id)}};
      oneLocal=JSON.parse(JSON.stringify({state:S,drafts}));oneBase=await oneHash(oneLocal);
      await effortPersist();await lock();
      localStorage.setItem('essenthiam-preview-51-v1-faith-beta-41','test-other');
      await caches.open('foreign-sentinel')
    }""",fixture)
    before=e("({...localStorage})")
    print('Original encrypted vault, active founder session, recovery and PRF seeded')
    assert upgrade({**new,'drive.js':b'wrong release'})=='redundant'
    assert before==e("({...localStorage})")
    print('Incomplete update rejected')
    assert upgrade(new)=='activated'
    ctx.set_offline(True)
    p.reload()
    assert before==e("({...localStorage})")
    assert e("typeof readableInk==='function'&&flPal.length===24&&$('#effortCode').closest('label').hidden")
    e('bioUnlock()')
    until("oneRole==='founder'")
    assert e("""async()=>S.name==='Migración'&&S.flourish.finish==='pearl'&&
        await oneHash({state:S,drafts})===oneBase&&
        await oneOpenSecret(oneWrap.wrap.recovery,'old-fixture-recovery',oneSession.localId)===oneKeyPhrase""")
    assert e("async()=>await caches.has('foreign-sentinel')")
    assert before==e("({...localStorage})")
    print('Upgrade offline without reinstall, original session, PRF, recovery and data OK')
    e("go('Ajustes')")
    assert e("!$('#oneCode').getClientRects().length&&!!$('.driveLink')")
    e("clearTimeout(effortTimer);oneSession=null")
    ctx.set_offline(False)
    e(Path('tests/original-sync.js').read_text())
    print('15 simulated founder memberships, legacy v2/v3 and CAS OK')
    e("oneClear();go('Inicio')")
    assert e("go('Salud familiar');!$('#hOcc')&&$('#main').textContent.includes('toma ocasional')")
    reports=e(Path('tests/forms.js').read_text())
    assert len(reports)>=52 and all(r[1:] == [True,[],[]] for r in reports),[r for r in reports if r[1:]!=[True,[],[]]]
    print(len(reports),'production form submissions OK')
    e("""async()=>{change(()=>{S.name='Actualizada';S.flourish={...S.flourish,palette:23,
       custom:{'--banner':'#382244','--bannerInk':'#ffffff'}}});await queue;await lock()}""")
    after=e('({...localStorage})')
    assert after['essenthiam-preview-51-v1-faith-beta-41']=='test-other'
    assert upgrade(old)=='activated'
    ctx.set_offline(True)
    p.reload()
    assert e("typeof readableInk==='undefined'")
    unlock()
    assert e("S.name==='Actualizada'&&S.flourish.palette===23&&S.flourish.custom['--banner']==='#382244'")
    assert e("({...localStorage})")==after
    assert not errors and not blocked,(errors,blocked)
    print('Rollback opens post-upgrade data with original password. No external requests.')
    browser.close()
server.shutdown()
