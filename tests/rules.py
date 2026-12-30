"""Local Firestore Emulator REST tests. Never accepts an external host."""
import base64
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

def payload(value):
    return {'payload':{'stringValue':value}}

access = 'previewAccess/'
vault = 'preview/v51/vaults/'
body = payload('{"format":2,"wrap":{},"data":"test"}')
for user in ['alice','bob']:
    check('seed',access+user,200,{'active':{'booleanValue':True}})
    check(user,access+user,200)
    check(user,vault+user,200,body)
    check(user,vault+user,200)
    check(user,vault+user+'/chunks/'+'a'*32+'-0',200,payload('part'))
for user in ['alice','bob']:
    other = 'alice' if user=='bob' else 'bob'
    check(user,access+other,403)
    check(user,access+user,403,{'active':{'booleanValue':True}})
    check(user,vault[:-1],403)
    for path in [vault+other,vault+other+'/chunks/'+'a'*32+'-0']:
        check(user,path,403)
        check(user,path,403,body)
        check(user,path,403,method='DELETE')
for path in ['members/alice','admins/alice','codes/test','founderBatches/initial','vaults/alice']:
    check('alice',path,403)
    check('alice',path,403,body)
root = vault+'alice'
part = root+'/chunks/'+'a'*32+'-0'
check(None,root,403)
check(None,root,403,body)
check('unknown',vault+'unknown',403,body)
check('alice',root,403,method='DELETE')
check('alice',root,403,payload('plaintext'))
check('alice',root,403,{**body,'extra':{'booleanValue':True}})
check('alice',root+'/chunks/bad',403,payload('part'))
check('alice',part,403,payload('overwrite'))
check('alice',part,200,method='DELETE')
check('alice',part,403,payload('z'*600001))
check('alice',part,200,payload('z'*600000))
check('alice',root,200,payload('{"format":3,"ids":[]}'))
check('seed',access+'alice',200,{'active':{'booleanValue':False}})
check('alice',root,403)
check('alice',root,403,body)
check('alice',part,403)
check('alice',part,403,method='DELETE')
print(count, 'emulator assertions OK')
