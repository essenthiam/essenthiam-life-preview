"""Report medians for a synthetic vault on the same Chromium instance."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from statistics import median
import shutil
import subprocess

with sync_playwright() as engine:
    browser=engine.chromium.launch(executable_path=shutil.which('chromium'))
    ctx=browser.new_context(service_workers='block')
    ctx.route('**/*',lambda route:route.abort())
    p=ctx.new_page()
    print(browser.version)
    for ref in ('3fc9f2a','d142c0f','working'):
        html=(Path('index.html').read_text() if ref=='working' else
              subprocess.check_output(['git','show',ref+':index.html']).decode())
        assert 'iterations:600000' in html and "name:'AES-GCM',length:256" in html
        p.route('https://benchmark.invalid/',lambda r:r.fulfill(body=html,content_type='text/html; charset=utf-8'))
        p.goto('https://benchmark.invalid/')
        values=p.evaluate("""async()=>{
          const salt=crypto.getRandomValues(new Uint8Array(16)),pw='benchmark-only',
            key=await derive(pw,salt),raw=await seal(key,salt,{state:defaults(),drafts:{a:{body:'x'.repeat(500000)}}});
          const samples=[];
          for(let i=0;i<6;i++){
            const start=performance.now();
            const v=await unseal(raw,pw);
            const middle=performance.now();
            await seal(v.k,v.salt,v.data);
            samples.push([middle-start,performance.now()-middle]);
          }
          return samples.slice(1)
        }""")
        print(ref,'unseal / seal ms',*[round(median(s),1) for s in zip(*values)])
        p.unroute('https://benchmark.invalid/')
