"""Exercise notebook code locally with an in-memory Google API double and no credentials."""
import json
import gzip
import hashlib
from pathlib import Path
from types import SimpleNamespace

book=json.loads(Path('Activar-Preview.ipynb').read_text())
source=''.join(book['cells'][1]['source'])
ns={}
exec('import base64\n'+source[source.index('def hash_script'):source.index('files={}\n')],ns)
Preview=ns['Preview']
files={k:Path(k).read_bytes() for k in ns['HASHES']}
assert all(hashlib.sha256(v).hexdigest()==ns['HASHES'][k] for k,v in files.items())
uids=['A'*28,'B'*28]

class Google:
    def __init__(self,fail=''):
        self.fail=fail
        self.calls=[]
        self.paths={}
        self.uploads={}
        self.pid='el51-890a29e26a-preview'
        self.project='projects/'+self.pid
        self.site='sites/'+self.pid
        self.version=self.site+'/versions/1234'
        self.info={'projectId':self.pid,'projectNumber':'123456'}
        self.enabled=False
        self.headers={}
        self.release={'name':self.project+'/releases/cloud.firestore','rulesetName':self.project+'/rulesets/abc'} if fail=='resume' else None

    def request(self,method,url,**kw):
        self.calls.append((method,url))
        assert not kw['allow_redirects']
        assert not any(x in url.lower() for x in ['billing','members','founder','codes/','blaze'])
        body=kw.get('json')
        def reply(value,status=200):
            return SimpleNamespace(status_code=status,json=lambda:value,content=b'{}')
        def done(value):
            return reply({'done':True,'response':value})
        assert self.pid in url or 'projects/123456/services' in url
        assert not url.endswith(':addFirebase') and 'setIamPolicy' not in url
        assert self.headers['x-goog-user-project']==self.pid
        if url.endswith(':testIamPermissions'): return reply(body)
        if url==ns['CRM']+self.project:return reply(self.info)
        if url.endswith('firebase.googleapis.com:enable'):
            assert self.fail=='disabled'
            self.enabled=True
            return done({})
        if url==ns['FB']+self.project:
            if self.fail in ['disabled','foreign','scope','quota','iam','generic'] and not self.enabled:
                reason={'scope':'ACCESS_TOKEN_SCOPE_INSUFFICIENT','quota':'USER_PROJECT_DENIED',
                        'iam':'IAM_PERMISSION_DENIED'}.get(self.fail,'SERVICE_DISABLED')
                detail={'@type':'type.googleapis.com/google.rpc.ErrorInfo','reason':reason,
                        'metadata':{'service':'firebase.googleapis.com','permission':'firebase.projects.get',
                        'consumer':'projects/999' if self.fail=='foreign' else 'projects/123456'}}
                return reply({'error':{'message':'sensitive-message','status':'PERMISSION_DENIED',
                                       'details':[] if self.fail=='generic' else [detail]}},403)
            return reply(self.info if self.fail!='wrong' else {'projectId':'other'})
        if url.endswith(':batchEnable'):return done({})
        if '/services/' in url:return reply({'state':'ENABLED' if self.fail=='resume' else 'DISABLED'})
        if url.endswith('/webApps'):
            if method=='GET':
                return reply({'apps':[{'appId':'1:123456:web:abc'}]*({'resume':1,'multiple':2}.get(self.fail,0))})
            return done({'appId':'1:123456:web:abc'})
        if url.endswith('/databases/(default)'):
            if self.fail=='resume':return reply({'type':'FIRESTORE_NATIVE','locationId':'us-east1'})
            return reply({},404)
        if '/previewAccess/' in url:
            if self.fail in ['resume','suspended']:
                return reply({'fields':{'active':{'booleanValue':self.fail=='resume'}}})
            return reply({},404)
        if url.endswith('/rulesets/abc'):
            return reply({'source':{'files':[{'content':files['firestore.rules'].decode()}]}})
        if url.endswith('/config'):
            return reply(dict(projectId=self.pid,appId='1:123456:web:abc',
                         messagingSenderId='123456',apiKey='AIza'+'x'*35))
        if 'databaseId=' in url:
            assert body['type']=='FIRESTORE_NATIVE' and body['databaseEdition']=='STANDARD'
            return done({})
        if url.endswith('/rulesets'):
            assert body['source']['files'][0]['content']==files['firestore.rules'].decode()
            return reply({'name':self.project+'/rulesets/abc'})
        if url.endswith('/releases/cloud.firestore'):
            if not self.release:return reply({},404)
            return reply(self.release if self.fail!='rules' else {'rulesetName':'other'})
        if url==ns['RULES']+self.project+'/releases':
            self.release=body
            return reply(body)
        if url.endswith('documents:commit'):
            assert self.release and len(body['writes'])==2
            for i,w in enumerate(body['writes']):
                assert w['currentDocument']=={'exists':False}
                assert w['update']['name'].endswith('/previewAccess/'+uids[i])
            return reply({})
        if url.endswith(self.site):return reply({'name':self.site})
        if url.endswith('/versions'):return reply({'name':self.version})
        if url.endswith(':populateFiles'):
            self.paths=body['files']
            target='https://upload-firebasehosting.googleapis.com/upload/'+self.version+'/files'
            return reply({'uploadRequiredHashes':list(set(self.paths.values())),
                          'uploadUrl':target if self.fail!='redirect' else 'https://wrong.invalid'})
        if '/files/' in url:
            digest=url.split('/')[-1]
            assert hashlib.sha256(kw['data']).hexdigest()==digest
            self.uploads[digest]=gzip.decompress(kw['data'])
            return reply({})
        if url.endswith('updateMask=status'):return reply({})
        if '?versionName=' in url:
            assert self.pid.encode() in self.uploads[self.paths['/index.html']]
            assert set(self.paths)=={'/'+k for k in ns['ASSETS']}
            return reply({})
        raise AssertionError(url)

cases=['disabled','foreign','scope','quota','iam','generic','wrong','rules','redirect',
       'spark','users','resume','multiple','suspended','']
for fault in cases:
    google=Google(fault)
    from unittest.mock import Mock
    auth=Mock()
    default=Mock(return_value=(object(),'irrelevant'))
    p=ns['connect'](auth,SimpleNamespace(default=default),lambda _:google)
    auth.authenticate_user.assert_called_once_with(project_id=google.pid)
    default.assert_called_once_with(scopes=['https://www.googleapis.com/auth/cloud-platform'],quota_project_id=google.pid)
    success=fault in ['disabled','resume','']
    try:
        p.diagnose()
        p.publish(files,'us-east1',uids if fault!='users' else [uids[0]]*2,fault!='spark')
    except (RuntimeError,ValueError) as exc:
        if success:raise
        assert 'sensitive-message' not in str(exc)
        if fault in ['scope','quota','iam','generic']:
            assert {'scope':'ACCESS_TOKEN_SCOPE_INSUFFICIENT','quota':'USER_PROJECT_DENIED',
                    'iam':'IAM_PERMISSION_DENIED','generic':'PERMISSION_DENIED'}[fault] in str(exc)
    assert p.activated==success, fault
    assert sum('versionName=' in u for m,u in google.calls)==int(success)
    assert google.enabled==(fault=='disabled')
    if fault in ['foreign','scope','quota','iam','generic','wrong','spark','users']:
        assert all(m=='GET' or u.endswith(':testIamPermissions') for m,u in google.calls)
    if fault=='resume':
        assert all(m=='GET' or u.endswith(':testIamPermissions') or 'firebasehosting.googleapis.com' in u for m,u in google.calls)
    if fault in ['rules','suspended']:assert not any('documents:commit' in u for m,u in google.calls)
assert 'addFirebase' not in source and 'def create(' not in source
print(len(cases),'resume scenarios OK (simulated Google APIs)')

# Run both notebook cells with fake Colab modules. Never contact Google or GitHub.
from unittest.mock import patch
from types import ModuleType
import sys
import contextlib
import io

mods={k:ModuleType(k) for k in ('google','google.auth','google.auth.transport',
      'google.auth.transport.requests','google.colab','requests')}
mods['google'].auth=mods['google.auth']
mods['google.colab'].auth=Mock()
mods['google.auth'].default=Mock(return_value=(object(),'unrelated'))
mods['requests'].get=lambda url,timeout:SimpleNamespace(
    content=files[url.rsplit('/',1)[1]],raise_for_status=lambda:None)
finish=''.join(book['cells'][3]['source']).replace('Spark_confirmado = False','Spark_confirmado = True')
for i,uid in enumerate(uids,1):
    finish=finish.replace(f'UID_{i} = ""',f'UID_{i} = "{uid}"')
context={}
with patch.dict(sys.modules,mods),contextlib.redirect_stdout(io.StringIO()) as captured:
    for fault in ['resume','quota']:
        fake=Google(fault)
        mods['google.auth.transport.requests'].AuthorizedSession=lambda _:fake
        exec(source,context)
        exec(finish,context)
        assert ('preview' in context and context['preview'] is not None)==(fault=='resume')
        if fault=='quota':
            assert 'USER_PROJECT_DENIED' in captured.getvalue()
            assert 'sensitive-message' not in captured.getvalue()
            assert all(m=='GET' or u.endswith(':testIamPermissions') for m,u in fake.calls)
print('Full notebook restart and failed session invalidation OK')
