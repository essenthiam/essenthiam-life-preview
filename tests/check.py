"""Run from repository root with Python Playwright and Chromium."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
import shutil, subprocess
from pathlib import Path

class Quiet(SimpleHTTPRequestHandler):
    legacy=True
    def do_GET(self):
        if self.legacy and self.path in ('/','/index.html','/sw.js'):
            name='sw.js' if self.path=='/sw.js' else 'index.html'
            raw=subprocess.check_output(['git','show','3fc9f2a:'+name])
            self.send_response(200)
            self.send_header('Content-Type','text/javascript' if name=='sw.js' else 'text/html; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(raw)
            return
        super().do_GET()
    def log_message(self,*args): pass

server=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://localhost:{server.server_port}/'
pw='Ficticio-2026-prueba'
with sync_playwright() as engine:
    browser=engine.chromium.launch(executable_path=shutil.which('chromium'))
    context=browser.new_context()
    context.route('**/*',lambda route: route.continue_() if route.request.url.startswith(url) else route.abort())
    p=context.new_page()
    p.set_default_timeout(5000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('console',lambda m:print(m.text[:160]) if m.type=='error' else None)
    p.on('dialog',lambda d: d.accept(pw) if d.type=='prompt' else print(d.message[:130]) or d.accept())
    p.goto(url)
    e=p.evaluate
    def until(condition):
        for _ in range(150):
            if e(condition): return
            p.wait_for_timeout(100)
        raise AssertionError(condition)
    def unlock():
        p.fill('#vp',pw)
        if p.query_selector('#vp2'): p.fill('#vp2',pw)
        p.click('#vaultform button')
        p.wait_for_selector('[data-page]')
    unlock()
    e("change(()=>S.name='Anterior');queue")
    e('navigator.serviceWorker.ready.then(()=>true)')
    until('!!navigator.serviceWorker.controller')
    e("caches.open('production-sentinel').then(()=>true)")
    e("caches.open('essenthiam-preview-51:other:rc1').then(()=>true)")
    Quiet.legacy=False
    e('navigator.serviceWorker.ready.then(r=>r.update()).then(()=>true)')
    until("async()=> (await caches.keys()).includes('essenthiam-preview-51:'+location.origin+'/:rc3') && !(await caches.keys()).includes('essenthiam-preview-51-rc1')")
    p.reload()
    p.fill('#vp','Incorrecta-2026')
    p.click('#vaultform button')
    until("!!$('#verror').textContent")
    unlock()
    assert e("S.name==='Anterior'&&!cloudReady()")
    assert e("async()=>await caches.has('production-sentinel')&&await caches.has('essenthiam-preview-51:other:rc1')")
    print('upgrade OK')
    e("go('Diario')")
    for title in ['Prueba','Cambio']:
        if title=='Cambio': p.click('[data-edit]')
        p.fill('#title',title)
        p.fill('#body','Ejemplo')
        e("$('#entry').requestSubmit();queue")
        assert e("S.journal.length===1 && S.journal[0].title") == title
    p.click('[data-del]')
    assert e("!S.journal.length")
    print('journal OK')
    for w in [360,768,1366]:
        p.set_viewport_size(dict(width=w,height=850))
        issues=e("""()=>[...pages,...extras].map(x=>{
          go(x);return [x,document.documentElement.scrollWidth,!!$('#main').textContent,validPayload({state:S,drafts})]
        }).filter(([,width,content,valid])=>width>innerWidth||!content||!valid)""")
        assert not issues, issues
    colors=e("""()=>{go('Ajustes');return [flPal.length,...flPal.map((_,palette)=>{
      S.flourish={palette};flApply();return getComputedStyle($('header')).backgroundColor
    })]}""")
    assert colors[0]==len(set(colors[1:]))==24
    e("go('Ajustes')")
    e('''()=>{document.querySelector('[data-custom="--banner"]').value='#321234';
      document.querySelector('[data-custom="--bannerInk"]').value='#ffefdc';
      $('#flSaveCustom').click()}''')
    assert e("getComputedStyle($('header h1')).color==='rgb(255, 239, 220)'")
    reports=e(Path('tests/forms.js').read_text())
    assert len(reports)>=52 and all(r[1] and not r[2] and not r[3] for r in reports), [r for r in reports if r[1:]!=[True,[],[]]]
    assert e('''async()=>{await queue;const copy=await unseal(lastVault,'Ficticio-2026-prueba');
      return JSON.stringify(copy.data)===JSON.stringify({state:S,drafts})}''')
    print(len(reports),'forms OK')
    e(Path('tests/resilience.js').read_text())
    print('quota, recovery and conflicts OK')
    state=e(Path('tests/modules.js').read_text())
    print('modules OK')
    e(Path('tests/sync.js').read_text(),state)
    print('sync OK')
    e("go('Ajustes')")
    cdp=context.new_cdp_session(p)
    cdp.send('WebAuthn.enable')
    cdp.send('WebAuthn.addVirtualAuthenticator',dict(options=dict(protocol='ctap2',ctap2Version='ctap2_1',transport='internal',hasResidentKey=True,hasUserVerification=True,isUserVerified=True,hasPrf=True,automaticPresenceSimulation=True)))
    e('bioEnable()')
    assert e('!!localStorage.getItem(bioId)')
    e("change(()=>S.name='Prueba');queue")
    e('lock()')
    assert p.query_selector('#biounlock')
    e('bioUnlock()')
    assert e("S.name==='Prueba'")
    e('navigator.serviceWorker.ready.then(()=>true)')
    context.set_offline(True)
    p.reload()
    unlock()
    assert e("S.name==='Prueba'")
    print('offline OK',errors)
    assert not errors
    # A stored binding without a matching authenticator must leave password entry usable.
    cdp.send('WebAuthn.disable')
    e('lock()')
    e("""async()=>{
      const original=bioGet;
      try{bioGet=async()=>{throw Error('Sin PRF')};await bioUnlock()}
      finally{bioGet=original}
    }""")
    assert e("!vaultKey&&!$('#vp').disabled&&!!$('#verror').textContent")
    unlock()
    # Simulate a newer write from another tab while the unlock form is open.
    e("change(()=>S.name='Otra pestaña');queue")
    newer=e("lastVault")
    e("lock()")
    other=context.new_page()
    other.goto(url)
    other.evaluate("""async()=>{const old=localStorage.getItem(vaultId);
      const {k,salt,data}=await unseal(old,'Ficticio-2026-prueba');
      data.state.name='Última versión';localStorage.setItem(vaultId,await seal(k,salt,data))
    }""")
    other.close()
    p.bring_to_front()
    p.fill('#vp',pw)
    p.click('#vaultform button')
    until("$('#verror')?.textContent.includes('otra pestaña')")
    assert e('!vaultKey') and e('localStorage.getItem(vaultId)') != newer
    unlock()
    assert e("S.name==='Última versión'")
    assert not errors, errors
    print('fallback and stale tab OK')
