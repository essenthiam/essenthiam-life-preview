"""Offline smoke test for an exported Firestore rules file. Requires a local emulator JAR and Java."""
import base64,hashlib,json,socket,subprocess,sys,tempfile,time,urllib.request,urllib.error
from pathlib import Path

def run(port):
    project='demo-life-migration'
    base=f'http://127.0.0.1:{port}/v1/projects/{project}/databases/(default)/documents/'
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def encode(d):
        return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
    def identity(uid):
        now=int(time.time())
        return encode({'alg':'none'})+'.'+encode(dict(sub=uid,user_id=uid,aud=project,
            iss='https://securetoken.google.com/'+project,iat=now,exp=now+3600,
            firebase={'sign_in_provider':'password'}))+'.'
    def request(uid,path,fields=None,status=200):
        headers={'Content-Type':'application/json'}
        if uid:
            headers['Authorization']='Bearer '+('owner' if uid=='seed' else identity(uid))
        data=json.dumps({'fields':fields}).encode() if fields else None
        req=urllib.request.Request(base+path,data,headers,method='PATCH' if fields else 'GET')
        try:
            res=opener.open(req,timeout=20)
        except urllib.error.HTTPError as err:
            res=err
        if res.code!=status:
            raise ValueError(f'{path} · {req.method} · esperado {status}, recibido {res.code}')
        return json.load(res)
    member={'active':{'booleanValue':True},'role':{'stringValue':'founder'},
            'started':{'timestampValue':'2001-01-01T00:00:00Z'}}
    users=['fixture'+str(i).zfill(21) for i in range(15)]
    for uid in users:
        request('seed','members/'+uid,member)
        request(uid,'admins/'+uid,status=404)
        result=request(uid,'members/'+uid)['fields']
        if result!=member:raise ValueError('Membresía no conservada')
    me,other=users[:2]
    path='vaults/'+me
    fragment=path+'/chunks/'+'a'*32+'-0'
    payload={'payload':{'stringValue':'{"format":2,"wrap":{},"data":"fixture"}'}}
    for key in (path,fragment):
        request('seed',key,payload)
        request(me,key)
        request(None,key,status=403)
        request(other,key,status=403)
        request(other,key,payload,403)
    request(me,'members/'+other,status=403)
    request(me,'members/'+me,{'role':{'stringValue':'admin'}},403)
    request(me,'founderBatches/initial',member,403)
    print('Lecturas y aislamiento mínimos comprobados con 15 identidades ficticias. No certifica reglas completas ni cuentas reales.')

if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('Uso: python reglas.py REGLAS_EXPORTADAS EMULADOR_JAR')
    rules,jar=[Path(a).resolve(strict=True) for a in sys.argv[1:]]
    if hashlib.sha256(jar.read_bytes()).hexdigest()!='9d43599ed6151199e8d604dc87fac51218e49e5f3a48519b1ae560bbe5e3382d':
        sys.exit('Se requiere el emulador oficial 1.19.8 verificado')
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.Popen(['java','-jar',str(jar),'--host','127.0.0.1','--port',str(port),
            '--project_id','demo-life-migration','--rules',str(rules)],cwd=tmp,
            stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
        try:
            for _ in range(200):
                if proc.poll() is not None:sys.exit('El emulador no pudo iniciar')
                try:
                    socket.create_connection(('127.0.0.1',port),timeout=1).close()
                    break
                except OSError:
                    time.sleep(.2)
            else:sys.exit('El emulador no respondió')
            run(port)
        finally:
            proc.terminate()
            proc.wait(timeout=30)
