"""Local Firestore Emulator REST tests. Never accepts an external host."""
import base64
import hashlib
import os
import json
import time
import urllib.request
import urllib.error

PROJECT = 'demo-essenthiam-preview'
HOST = 'http://127.0.0.1:'+str(int(os.environ['PREVIEW_TEST_PORT']))
ROOT = f'{HOST}/v1/projects/{PROJECT}/databases/(default)/documents/'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
count = 0

def encode(value):
    return base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip('=')

def token(uid):
    # Emulator's documented unsigned test identity, accepted only on loopback.
    now = int(time.time())
    claims = dict(sub=uid, user_id=uid, aud=PROJECT, iat=now, exp=now+3600,
                  iss='https://securetoken.google.com/'+PROJECT,
                  firebase={'sign_in_provider':'password'})
    return encode({'alg':'none'})+'.'+encode(claims)+'.'

def check(uid, path, status, fields=None, method=None):
    global count
    headers = {'Content-Type':'application/json'}
    if uid:
        headers['Authorization'] = 'Bearer '+('owner' if uid=='seed' else token(uid))
    data = json.dumps({'fields':fields}).encode() if fields else None
    req = urllib.request.Request(ROOT+path, data, headers, method=method or ('PATCH' if fields else 'GET'))
    try:
        response = opener.open(req,timeout=20)
    except urllib.error.HTTPError as err:
        response = err
    assert response.code == status, (uid,path,status,response.code,response.read()[:250])
    count += 1
    return json.load(response)

access='previewAccess/'
vault='preview/v51/vaults/'
name=ROOT.split('/v1/')[1]
def fields(**values):
    return {k:({'integerValue':str(v)} if isinstance(v,int) else {'stringValue':v}) for k,v in values.items()}

def plan(uid,rev=1,size=32,old=0):
    root=name+vault+uid
    meta=fields(schema=4,revision=rev,previous=f'{rev-1:032x}' if rev>1 else '',nonce=f'{rev:032x}',
                password='a'*22+'=='+'a'*80,recovery='b'*22+'=='+'b'*80,
                salt='a'*22+'==',iv='b'*16,length=size,digest='a'*43+'=')
    writes=[{'update':{'name':root,'fields':meta}}]
    for i,start in enumerate(range(0,size,900000)):
        data=bytes(min(900000,size-start)*3//4)
        part={**fields(revision=rev),'payload':{'bytesValue':base64.b64encode(data).decode()},
              'digest':{'bytesValue':base64.b64encode(hashlib.sha256(data).digest()).decode()}}
        writes.append({'update':{'name':root+'/chunks/'+str(i),'fields':part}})
    for i in range(len(writes)-1,old):
        writes.append({'delete':root+'/chunks/'+str(i)})
    return writes

def commit(user,writes,status):
    global count
    req=urllib.request.Request(ROOT[:-1]+':commit',json.dumps({'writes':writes}).encode(),
        {'Authorization':'Bearer '+token(user),'Content-Type':'application/json'})
    try:
        response=opener.open(req,timeout=60)
    except urllib.error.HTTPError as err:
        response=err
    assert response.code==status,(status,response.code,response.read()[:350])
    count+=1

for user in ['alice','bob']:
    check('seed',access+user,200,{'active':{'booleanValue':True}})
    check(user,access+user,200)
    commit(user,plan(user),200)
    check(user,vault+user,200)
    check(user,vault+user+'/chunks/0',200)
for user in ['alice','bob']:
    other='alice' if user=='bob' else 'bob'
    check(user,access+other,403)
    check(user,access+user,403,{'active':{'booleanValue':True}})
    check(user,vault[:-1],403)
    commit(user,plan(other,2),403)
    for path in [vault+other,vault+other+'/chunks/0']:
        check(user,path,403)
        check(user,path,403,fields(payload='plain'))
        check(user,path,403,method='DELETE')
for path in ['members/alice','admins/alice','codes/test','founderBatches/initial','vaults/alice']:
    check('alice',path,403)
    check('alice',path,403,fields(payload='plain'))
root=vault+'alice'
part=root+'/chunks/0'
check(None,root,403)
check(None,root,403,fields(payload='plain'))
commit('unknown',plan('unknown'),403)
check('alice',root,403,method='DELETE')
check('alice',part,403,method='DELETE')
check('alice',part,403,fields(revision=1,payload='B'*32))
check('alice',root+'/chunks/6',403,fields(revision=1,payload='A'*32))
for k,v in [('previous','f'*32),('nonce','x'),('schema',3),('length',5400004),('length',33),
            ('password','x'),('recovery','x'),('salt',''),('iv','x'),('digest','x'),('extra','x')]:
    writes=plan('alice',2)
    writes[0]['update']['fields'].update(fields(**{k:v}))
    commit('alice',writes,403)
for k,v in [('revision',1),('payload','A'*31),('payload','!'*32),('extra','x')]:
    writes=plan('alice',2)
    writes[1]['update']['fields'].update(fields(**{k:v}))
    commit('alice',writes,403)
bad=plan('alice',2)
bad[1]['update']['fields']['digest']['bytesValue']=base64.b64encode(bytes(32)).decode()
commit('alice',bad,403)
bad=plan('alice',2)
bad[0]['update']['fields']['length']['integerValue']='64'
commit('alice',bad,403)
commit('alice',plan('alice',2)[:1],403)
commit('alice',plan('alice',2)[1:],403)
commit('alice',plan('alice',3),403)
commit('alice',plan('alice',2,5400000),200)
commit('alice',plan('alice',2,32,6),403)
commit('alice',plan('alice',3),403)
for i in range(6):
    check('alice',root+'/chunks/'+str(i),200)
commit('alice',plan('alice',3,32,6),200)
for i in range(1,6):
    check('alice',root+'/chunks/'+str(i),404)
check('alice',part,200)
check('seed',access+'alice',200,{'active':{'booleanValue':False}})
check('alice',root,403)
commit('alice',plan('alice',4),403)
check('alice',part,403)
check('alice',part,403,method='DELETE')
print(count,'emulator assertions OK',flush=True)
