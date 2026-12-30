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
        self.release=None

    def request(self,method,url,**kw):
        self.calls.append((method,url))
        assert not kw['allow_redirects']
        assert not any(x in url.lower() for x in ['billing','members','founder','codes/','blaze'])
        body=kw.get('json')
        def reply(value,status=200):
            return SimpleNamespace(status_code=status,json=lambda:value,content=b'{}')
        def done(value):
            return reply({'done':True,'response':value})
        if url==ns['CRM']+'projects':
            self.pid=body['projectId']
            self.project='projects/'+self.pid
            self.site='sites/'+self.pid
            self.version=self.site+'/versions/1234'
            self.info={'projectId':self.pid,'projectNumber':'123456'}
            if self.fail=='collision':return reply({},409)
            return done(self.info)
        assert self.pid in url or 'projects/123456/services:' in url
        if url.endswith(':addFirebase'):return done(self.info)
        if url==ns['FB']+self.project:
            return reply(self.info if self.fail!='wrong' else {'projectId':'other'})
        if url.endswith(':batchEnable'):return done({})
        if url.endswith('/webApps'):return done({'appId':'1:123456:web:abc'})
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

for fault in ['collision','wrong','rules','redirect','spark','users','']:
    google=Google(fault)
    p=Preview(google)
    try:
        p.create()
        p.publish(files,'us-east1',uids if fault!='users' else [uids[0]]*2,fault!='spark')
    except (RuntimeError,ValueError):
        if not fault:raise
    assert p.activated==(not fault)
    assert sum('versionName=' in u for m,u in google.calls)==(0 if fault else 1)
    if fault=='collision':assert len(google.calls)==1
    if fault in ('wrong','spark','users'):assert not any(':batchEnable' in u for m,u in google.calls)
    if fault=='rules':assert not any('documents:commit' in u for m,u in google.calls)
print('7 notebook scenarios OK (simulated Google APIs)')
