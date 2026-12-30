"""Assemble the original-origin release offline. No APIs, accounts or deployment."""
from pathlib import Path
from hashlib import sha256
import json, subprocess, sys, zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.build import hash_script

BASE='4e85dc4bb7e7854e2b2762e6acacd70f3af349d5'
RC='a96d4bb3ff73e883d42cd33b03fbc7da2289910d'
FILES=('index.html','manifest.json','icon-192.png','icon-512.png','apple-touch-icon.png','drive.html','drive.js','sw.js')

def source(rev,name):
    return subprocess.check_output(['git','show',rev+':'+name],cwd=ROOT)

def original():
    return {n:source(BASE,n) for n in FILES}

def digest(b):
    return sha256(b).hexdigest()

def assemble_html():
    # Keep authentication, licence flow, storage and wire protocol from the baseline.
    html=source(BASE,'index.html').decode()
    rc=source(RC,'index.html').decode()
    def section(s,a,b):
        i=s.index(a)
        return s[i:s.index(b,i)]
    def replace(old,new):
        nonlocal html
        if html.count(old)!=1:
            raise ValueError('Unexpected baseline: '+old[:45])
        html=html.replace(old,new)
    def transplant(a,b):
        replace(section(html,a,b),section(rc,a,b))
    replace('</style></head>',section(rc,'body[data-flourish] header{','</style></head>')+'</style></head>')
    replace(' · Candidata conectada','')
    replace("b.querySelector('#hOcc').onsubmit=","""const occasional=b.querySelector('#hOcc');
if(!occasional.querySelector('option')){
 const note=document.createElement('p');
 note.textContent='Para registrar una toma ocasional, añade primero un medicamento activo con frecuencia Ocasional.';
 occasional.replaceWith(note);return
}
occasional.onsubmit=""")
    replace(section(html,'const bytes=x=>','async function derive'),
            section(rc,'function bytes(x)','async function derive'))
    transplant('async function unseal','function resetTimer')
    transplant('async function lock()','function downloadVault')
    transplant('async function bioGet','function finishUnlock')
    html=html.replace('Essenthiam Life Preview','Essenthiam Life')
    transplant('function checkEnvelope','function validPayload')
    transplant('async function secureRestore',"document.addEventListener('visibilitychange'")
    transplant('const flFields=','function flHome')
    transplant('async function oneSync','function oneStatus')
    transplant('function effortSchedule','async function effortReset')
    replace("let v=await unseal(exists,p);vaultKey",section(rc,'let v=await unseal(exists,p);','vaultKey=v.k')+'vaultKey')
    replace("localStorage.setItem(vaultId,sealed);await unseal(localStorage.getItem(vaultId),p);",
            section(rc,'await unseal(sealed,p);','/* Legacy data'))
    replace('async function oneUpload(payload,remote,token){','async function oneUpload(payload,remote,token,check=()=>{}){')
    replace(" if(session!==oneSession)throw Error('Sesión cerrada');\n await oneRequest",
            " if(session!==oneSession||locking)throw Error('Sesión cerrada');\n check();\n await oneRequest")
    replace('if(payload.length>oneMaxPayload)',"if(remote&&!remote.updateTime)throw Error('Falta la versión remota');\n if(payload.length>oneMaxPayload)")
    replace("if(typeof raw!=='string')throw Error('Respaldo remoto inválido');",
            "if(typeof raw!=='string'||!doc.updateTime||session!==oneSession)throw Error('Respaldo remoto inválido');")
    replace('if(!Array.isArray(v.ids)||',"if(!Array.isArray(v.ids)||v.ids.length!==Math.ceil(v.length/oneChunkSize)||")
    replace("if(!r.ok||oneSession!==s)throw Error('Sesión vencida')",
            "if(!r.ok||oneSession!==s||j.user_id!==s.localId)throw Error('Sesión vencida')")
    replace("if(!d.session?.localId||","if((d.project&&d.project!==oneConfig.projectId)||!d.session?.localId||")
    replace("if(!raw||!k)return;try{let v=JSON.parse(raw);","if(!raw||!k||oneBusy||oneSession)return;try{let v=JSON.parse(raw);")
    # Existing members are never enrolled again when membership metadata is absent.
    replace('async function licenseAdmit(code){','async function licenseAdmit(code,newAccount=false){')
    replace('oneRole=await licenseAdmit(founderCode);',"oneRole=await licenseAdmit(founderCode,mode==='signUp');")
    replace(" await licenseCommit([{update:{name:licenseName('members/'+uid),fields:{role:licenseStr('trial')",
            " if(!newAccount)throw Error('No se confirmó la membresía existente. Conserva tu copia local y contacta a soporte.');\n await licenseCommit([{update:{name:licenseName('members/'+uid),fields:{role:licenseStr('trial')")
    replace("}else{let recovery=b64(randomBytes(32));","}else{if(bound&&mode!=='signUp')throw Error('No se encontró la copia vinculada. No se ha cambiado la clave de recuperación.');let recovery=b64(randomBytes(32));")
    replace("$('#effortReset').onclick=", """if(localStorage.getItem(vaultId+'-account')){
 for(let field of ['effortNew','effortCode']){$('#'+field).disabled=true;$('#'+field).closest('label').hidden=true}
}
$('#effortReset').onclick=""")
    replace('m.append(d);licensePanel(m);',"""m.append(d);licensePanel(m);
if(oneRole==='founder'){
 $('#oneCode').closest('label').hidden=true;
 const redeem=m.querySelector('[data-lic="redeem"]');if(redeem)redeem.hidden=true
}
""")
    replace(section(html,' if(!founderCodeBatch)founderCodeBatch=saved;','async function licenseRedeem'),
            " throw Error('No se pudo verificar el lote original. No se generaron códigos.');\n}\n")
    replace('Generar los 15 códigos fundadores (una sola vez)','Recuperar el lote original de fundadoras')
    replace('Beta: tus datos nuevos se cifran localmente.', 'Tus datos nuevos se cifran localmente.')
    replace('Las copias anteriores sin cifrar no se eliminan en esta prueba.', 'Conserva tus respaldos anteriores en un lugar seguro.')
    replace('Beta: las rutas del mismo dominio comparten origen. No uses datos reales hasta completar la auditoría.',
            'Las rutas del mismo dominio comparten almacenamiento. Usa únicamente la dirección oficial de tu aplicación.')
    replace('if(r)await r.update();location.reload()',"""if(r){
 await r.update();
 const next=r.installing||r.waiting;
 if(next&&next.state!=='activated')await new Promise((ok,no)=>{
  const timeout=setTimeout(no,30000);
  next.addEventListener('statechange',()=>{
   if(['activated','redundant'].includes(next.state)){
    clearTimeout(timeout);if(next.state==='activated')ok();else no()
   }
  })
 })
}
await queue;if(!failed&&!oneBusy&&confirm('¿Volver a abrir la aplicación? Guarda antes los formularios pendientes.'))location.reload()""")
    for marker in ['previewAccess','essenthiam-preview','/preview/v51/','cloudReady(','SOLO CUENTA','while(codes.size<15)']:
        if marker in html:raise ValueError(marker)
    return hash_script(html).encode()

def build():
    files=original()
    files['index.html']=assemble_html()
    hashes={n:digest(b) for n,b in files.items() if n!='sw.js'}
    worker=(ROOT/'release/worker.js').read_text().replace('__HASHES__',json.dumps(hashes,sort_keys=True))
    files['sw.js']=worker.replace('__VERSION__',digest(worker.encode())[:16]).encode()
    return files

def archive(path,files):
    with zipfile.ZipFile(path,'w') as z:
        for name,data in sorted(files.items()):
            item=zipfile.ZipInfo(name,(2026,1,1,0,0,0))
            item.external_attr=0o100644<<16
            z.writestr(item,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(path) as z:
        if z.testzip() or {n:z.read(n) for n in z.namelist()}!=files:
            raise ValueError('ZIP inválido')

def package(out):
    out.mkdir(exist_ok=True,parents=True)
    packs={'Actualizar-5.1.zip':build(),'Reversion-4e85dc4.zip':original()}
    for name,files in packs.items():archive(out/name,files)
    audit={n:{f:digest(b) for f,b in data.items()} for n,data in packs.items()}
    (out/'archivos.json').write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n')
    (out/'SHA256SUMS').write_text(''.join(digest((out/n).read_bytes())+'  '+n+'\n' for n in [*packs,'archivos.json']))

if __name__=='__main__':
    package(Path(sys.argv[1]))
