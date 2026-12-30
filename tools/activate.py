"""Asistente de un solo proyecto. Se ejecuta únicamente por decisión de Esther en Colab."""
import hashlib, json, re
from tools.build import render

ASSETS=("index.html","manifest.json","icon-192.png","icon-512.png","apple-touch-icon.png","drive.html","drive.js","sw.js")
import gzip
TARGET='el51-890a29e26a-preview'
SCOPE='https://www.googleapis.com/auth/cloud-platform'
IAM='https://console.cloud.google.com/iam-admin/iam?project='+TARGET
LIBRARY='https://console.cloud.google.com/apis/library/'
SERVICES=('firebase.googleapis.com','firestore.googleapis.com','firebaserules.googleapis.com',
          'firebasehosting.googleapis.com','serviceusage.googleapis.com','cloudresourcemanager.googleapis.com')

import time

CRM='https://cloudresourcemanager.googleapis.com/v1/'
FB='https://firebase.googleapis.com/v1beta1/'
DB='https://firestore.googleapis.com/v1/'
RULES='https://firebaserules.googleapis.com/v1/'
HOST='https://firebasehosting.googleapis.com/v1beta1/'
USAGE='https://serviceusage.googleapis.com/v1/'

class GoogleError(RuntimeError):
    """Expose only diagnostic codes, never raw responses, credentials or account identifiers."""
    def __init__(self,status,error,service):
        details=next((x for x in error.get('details',[]) if x.get('@type','').endswith('google.rpc.ErrorInfo')),{})
        metadata=details.get('metadata',{})
        reason=details.get('reason') or error.get('status','UNKNOWN')
        self.reason=reason if re.fullmatch('[A-Z_]{2,70}',str(reason)) else 'UNKNOWN'
        self.service=metadata.get('service',service)
        if self.service not in SERVICES:
            self.service=service if service in SERVICES else 'Google'
        self.consumer=metadata.get('consumer','')
        permission=metadata.get('permission','')
        self.permission=permission if re.fullmatch('[a-zA-Z]+[.][a-zA-Z]+[.][a-zA-Z]+',permission) else ''
        action='Comprueba la cuenta de Google y el acceso del proyecto en '+IAM
        if self.reason=='SERVICE_DISABLED' and self.service in SERVICES:
            action='Revisa esta API solo en el proyecto de prueba: '+LIBRARY+self.service+'?project='+TARGET
        elif status==401 or self.reason in ('ACCESS_TOKEN_SCOPE_INSUFFICIENT','CREDENTIALS_MISSING','UNAUTHENTICATED'):
            action='Desconecta y elimina el entorno de Colab. Vuelve a autorizar la cuenta administradora en el bloque 1.'
        elif self.reason in ('USER_PROJECT_DENIED','CONSUMER_INVALID','SERVICE_USAGE_DENIED'):
            action='Comprueba serviceusage.services.use y la cuenta en '+IAM
        elif status==429 or self.reason in ('QUOTA_EXCEEDED','RATE_LIMIT_EXCEEDED'):
            action='Espera a que se restablezca la cuota gratuita. No actives facturación.'
        elif status==409:
            action='Ya existe el recurso. Vuelve a comprobar el estado desde el bloque 1.'
        elif self.reason in ('SECURITY_POLICY_VIOLATED','ORG_RESTRICTION_VIOLATION'):
            action='Una política de la organización restringe el acceso. Consulta a su administrador.'
        super().__init__(f'Google {status} · {self.service} · {self.reason} {self.permission}\n{action}')

def connect(auth,google_auth,session_factory):
    auth.authenticate_user(project_id=TARGET)
    credentials,_=google_auth.default(scopes=[SCOPE],quota_project_id=TARGET)
    session=session_factory(credentials)
    session.headers['x-goog-user-project']=TARGET
    return Preview(session)

class Preview:
    def __init__(self,session):
        self.session=session
        self.project=TARGET
        self.path='projects/'+self.project
        self.console='https://console.firebase.google.com/project/'+self.project
        self.number=None
        self.steps={}
        self.activated=False

    def api(self,url,body=None,method=None,missing=False):
        if self.project!=TARGET or self.path!='projects/'+TARGET:
            raise RuntimeError('Destino ajeno a Preview.')
        binary=isinstance(body,bytes)
        kwargs={'data':body,'headers':{'Content-Type':'application/octet-stream'}} if binary else {'json':body}
        r=self.session.request(method or ('GET' if body is None else 'POST'),url,
                               timeout=100,allow_redirects=False,**kwargs)
        if missing and r.status_code==404:
            return None
        if not 200<=r.status_code<300:
            try:
                error=r.json().get('error',{})
            except (ValueError,AttributeError):
                error={}
            raise GoogleError(r.status_code,error if isinstance(error,dict) else {},url.split('/')[2])
        return r.json() if r.content and not binary else {}

    def operation(self,key,base,url,body):
        if key not in self.steps:
            self.steps[key]=self.api(url,body)
        for _ in range(90):
            op=self.steps[key]
            if op.get('error'):
                del self.steps[key]
                raise GoogleError(op['error'].get('code',0),op['error'],base.split('/')[2])
            if op.get('done'):
                return op.get('response',{})
            time.sleep(2)
            self.steps[key]=self.api(base+op['name'])
        raise RuntimeError('Google aún procesa '+key+'. Vuelve a pulsar el mismo botón.')

    def verify(self):
        info=self.api(FB+self.path)
        number=str(info.get('projectNumber',''))
        if (info.get('projectId')!=TARGET or not number.isdigit() or
            info.get('state','ACTIVE')!='ACTIVE' or self.number not in (None,number)):
            raise RuntimeError('La identidad o el estado del proyecto no coincide. Publicación detenida.')
        self.number=number

    def diagnose(self):
        print('Comprobando el acceso a',TARGET)
        permissions=['firebase.projects.get','serviceusage.services.use']
        try:
            found=self.api(CRM+self.path+':testIamPermissions',{'permissions':permissions})
        except GoogleError as exc:
            print('Comprobación IAM no disponible.',exc)
        else:
            missing=set(permissions)-set(found.get('permissions',[]))
            if missing:
                print('IAM no confirmó estos permisos:',', '.join(sorted(missing)),IAM)
        try:
            self.verify()
        except GoogleError as exc:
            if exc.reason!='SERVICE_DISABLED' or exc.service!='firebase.googleapis.com':
                raise
            # Only enable the requested management API after confirming the consumer.
            info=self.api(CRM+self.path)
            number=str(info.get('projectNumber',''))
            if (info.get('projectId')!=TARGET or not number.isdigit() or
                exc.consumer not in (self.path,'projects/'+number)):
                raise RuntimeError('No se pudo verificar el proyecto de cuota. No se habilitó ninguna API.') from None
            print('Habilitando Firebase Management API únicamente en',TARGET)
            self.operation('management',USAGE,USAGE+'projects/'+number+'/services/firebase.googleapis.com:enable',{})
            self.number=number
            for attempt in range(4):
                try:
                    self.verify()
                    break
                except GoogleError as retry:
                    if retry.reason!='SERVICE_DISABLED' or attempt==3:
                        raise
                    time.sleep(5)
        print('Acceso a Firebase confirmado para',TARGET)
        print('Copia los dos UID de prueba desde',self.console+'/authentication/users')

    def web_config(self):
        url=FB+self.path+'/webApps'
        listing=self.api(url)
        apps=listing.get('apps',[])
        if listing.get('nextPageToken') or len(apps)>1:
            raise RuntimeError('Hay varias aplicaciones web. Detente para verificar el destino.')
        app=apps[0] if apps else self.operation('aplicación',FB,url,{'displayName':'Preview 5.1'})
        app_id=app.get('appId','')
        if not re.fullmatch('1:'+self.number+':web:[a-f0-9]+',app_id):
            raise RuntimeError('La aplicación web no pertenece al proyecto confirmado.')
        return app_id,self.api(url+'/'+app_id+'/config')

    def database(self,region):
        url=DB+self.path+'/databases'
        existing=self.api(url+'/(default)',missing=True)
        if existing is None:
            self.operation('base de datos',DB,url+'?databaseId=(default)',
                           {'locationId':region,'type':'FIRESTORE_NATIVE','databaseEdition':'STANDARD'})
        elif existing.get('type')!='FIRESTORE_NATIVE' or existing.get('databaseEdition','STANDARD')!='STANDARD':
            raise RuntimeError('La base existente no es compatible. No se reemplazará.')
        else:
            print('Se conserva la base existente en',existing.get('locationId','su región original'))

    def access(self,uids):
        docs=self.path+'/databases/(default)/documents'
        writes=[]
        for uid in uids:
            name=docs+'/previewAccess/'+uid
            entry=self.api(DB+name,missing=True)
            if entry is not None:
                if entry.get('fields',{}).get('active',{}).get('booleanValue') is not True:
                    raise RuntimeError('Un acceso existente está suspendido. Se conserva su estado.')
                continue
            writes.append({'update':{'name':name,'fields':{'active':{'booleanValue':True}}},
                           'currentDocument':{'exists':False}})
        if writes:
            self.api(DB+docs+':commit',{'writes':writes})

    def publish(self,files,region,uids,spark):
        if not spark or region not in ('us-east1','europe-west1','southamerica-east1'):
            raise ValueError('Confirma el plan Spark y la región.')
        if len(uids)!=2 or len(set(uids))!=2 or not all(re.fullmatch('[A-Za-z0-9_-]{20,128}',u) for u in uids):
            raise ValueError('Copia dos UID distintos de las cuentas de prueba.')
        self.verify()
        if self.activated:
            raise RuntimeError('La prueba ya se publicó.')
        project=self.path
        managed=USAGE+'projects/'+self.number+'/services'
        needed=[svc for svc in SERVICES[1:4] if self.api(managed+'/'+svc).get('state')!='ENABLED']
        if needed:
            self.operation('servicios',USAGE,managed+':batchEnable',{'serviceIds':needed})
        app_id,config=self.web_config()
        html=render(files['index.html'].decode(),self.project,app_id,config)
        self.database(region)
        release_name=project+'/releases/cloud.firestore'
        current=self.api(RULES+release_name,missing=True)
        source={'files':[{'name':'firestore.rules','content':files['firestore.rules'].decode()}]}
        existing=[]
        if current:
            rule_name=current['rulesetName']
            if not re.fullmatch('projects/('+TARGET+'|'+self.number+')/rulesets/[a-zA-Z0-9_-]+',rule_name):
                raise RuntimeError('El destino de las reglas no coincide.')
            existing=self.api(RULES+rule_name)['source']['files']
        if len(existing)!=1 or existing[0].get('content')!=source['files'][0]['content']:
            rules=self.api(RULES+project+'/rulesets',{'source':source})
            release={'name':release_name,'rulesetName':rules['name']}
            if current is None:
                self.api(RULES+project+'/releases',release)
            else:
                self.api(RULES+release_name,{'release':release,'updateMask':'rulesetName'},'PATCH')
            if self.api(RULES+release_name)['rulesetName']!=rules['name']:
                raise RuntimeError('No se confirmó la publicación de las reglas.')
        self.access(uids)
        site='sites/'+self.project
        if self.api(HOST+project+'/'+site,missing=True) is None:
            self.api(HOST+project+'/sites?siteId='+self.project,{})
        headers=json.loads(files['firebase.json'])['hosting']['headers'][0]['headers']
        version=self.api(HOST+site+'/versions',{'config':{'headers':[{'glob':'**',
            'headers':{h['key']:h['value'] for h in headers}}]}})['name']
        if not re.fullmatch(site+'/versions/[a-zA-Z0-9_-]+',version):
            raise RuntimeError('Destino de Hosting incorrecto.')
        bundle={**files,'index.html':html.encode()}
        blobs={}; paths={}
        for name in ASSETS:
            data=gzip.compress(bundle[name],mtime=0)
            digest=hashlib.sha256(data).hexdigest()
            blobs[digest]=data
            paths['/'+name]=digest
        upload=self.api(HOST+version+':populateFiles',{'files':paths})
        for digest in upload.get('uploadRequiredHashes',[]):
            url=upload['uploadUrl']
            if not url.startswith('https://upload-firebasehosting.googleapis.com/upload/'+version+'/'):
                raise RuntimeError('Destino de archivos desconocido.')
            self.api(url+'/'+digest,blobs[digest])
        self.api(HOST+version+'?updateMask=status',{'status':'FINALIZED'},'PATCH')
        self.api(HOST+site+'/releases?versionName='+version,{})
        self.activated=True
        print('Abre tu candidata en https://'+self.project+'.web.app')
        print('Gestiona las cuentas en',self.console+'/firestore/data/~2FpreviewAccess')
