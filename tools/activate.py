"""Asistente de un solo proyecto. Se ejecuta únicamente por decisión de Esther en Colab."""
import hashlib, json, re
from tools.build import render

ASSETS=("index.html","manifest.json","icon-192.png","icon-512.png","apple-touch-icon.png","drive.html","drive.js","sw.js")
import gzip
import secrets
import time

CRM='https://cloudresourcemanager.googleapis.com/v1/'
FB='https://firebase.googleapis.com/v1beta1/'
DB='https://firestore.googleapis.com/v1/'
RULES='https://firebaserules.googleapis.com/v1/'
HOST='https://firebasehosting.googleapis.com/v1beta1/'
USAGE='https://serviceusage.googleapis.com/v1/'

class Preview:
    def __init__(self,session):
        self.session=session
        self.project='el51-'+secrets.token_hex(5)+'-preview'
        self.path='projects/'+self.project
        self.console='https://console.firebase.google.com/project/'+self.project
        self.number=None
        self.steps={}
        self.activated=False

    def api(self,url,body=None,method=None,missing=False):
        binary=isinstance(body,bytes)
        kwargs={'data':body,'headers':{'Content-Type':'application/octet-stream'}} if binary else {'json':body}
        r=self.session.request(method or ('GET' if body is None else 'POST'),url,
                               timeout=100,allow_redirects=False,**kwargs)
        if missing and r.status_code==404:
            return None
        if not 200<=r.status_code<300:
            raise RuntimeError(f'Google devolvió {r.status_code} en {url.split("?")[0]}. Detente y conserva el ID de la prueba.')
        return r.json() if r.content and not binary else {}

    def operation(self,key,base,url,body):
        if key not in self.steps:
            self.steps[key]=self.api(url,body)
        for _ in range(90):
            op=self.steps[key]
            if op.get('error'):
                raise RuntimeError('No se completó '+key+'. No repitas la creación.')
            if op.get('done'):
                return op.get('response',{})
            time.sleep(2)
            self.steps[key]=self.api(base+op['name'])
        raise RuntimeError('Google aún procesa '+key+'. Vuelve a pulsar el mismo botón.')

    def create(self):
        print('Nuevo proyecto de pruebas',self.project)
        # Never adopt a project when creation fails or returns a different identity.
        project=self.operation('crear',CRM,CRM+'projects',{'projectId':self.project,'name':'Essenthiam Preview'})
        if project.get('projectId')!=self.project or not str(project.get('projectNumber','')).isdigit():
            raise RuntimeError('No se pudo confirmar un proyecto nuevo.')
        self.number=str(project['projectNumber'])
        self.operation('firebase',FB,FB+self.path+':addFirebase',{})
        self.verify()
        print('Comprueba que figura Spark y activa Correo/contraseña en este proyecto.')
        print(self.console+'/overview')
        print(self.console+'/authentication/providers')
        print(self.console+'/authentication/users')

    def verify(self):
        if not self.number or self.path!='projects/'+self.project:
            raise RuntimeError('Primero crea el proyecto nuevo en esta sesión.')
        info=self.api(FB+self.path)
        if info['projectId']!=self.project or str(info['projectNumber'])!=self.number:
            raise RuntimeError('El proyecto no coincide con el recién creado.')

    def publish(self,files,region,uids,spark):
        if not spark or region not in ('us-east1','europe-west1','southamerica-east1'):
            raise ValueError('Confirma el plan Spark y la región.')
        if len(uids)!=2 or len(set(uids))!=2 or not all(re.fullmatch('[A-Za-z0-9_-]{20,128}',u) for u in uids):
            raise ValueError('Copia dos UID distintos de las cuentas de prueba.')
        self.verify()
        if self.activated:
            raise RuntimeError('La prueba ya se publicó.')
        project=self.path
        self.operation('servicios',USAGE,USAGE+'projects/'+self.number+'/services:batchEnable',
            {'serviceIds':['firestore.googleapis.com','firebaserules.googleapis.com','firebasehosting.googleapis.com']})
        app=self.operation('aplicación',FB,FB+project+'/webApps',{'displayName':'Preview 5.1'})
        config=self.api(FB+project+'/webApps/'+app['appId']+'/config')
        html=render(files['index.html'].decode(),self.project,app['appId'],config)
        self.operation('base de datos',DB,DB+project+'/databases?databaseId=(default)',
                       {'locationId':region,'type':'FIRESTORE_NATIVE','databaseEdition':'STANDARD'})
        rules=self.api(RULES+project+'/rulesets',{'source':{'files':[
            {'name':'firestore.rules','content':files['firestore.rules'].decode()}]}})
        release={'name':project+'/releases/cloud.firestore','rulesetName':rules['name']}
        if self.api(RULES+release['name'],missing=True) is None:
            self.api(RULES+project+'/releases',release)
        else:
            self.api(RULES+release['name'],{'release':release,'updateMask':'rulesetName'},'PATCH')
        if self.api(RULES+release['name'])['rulesetName']!=rules['name']:
            raise RuntimeError('No se confirmó la publicación de las reglas.')
        docs=project+'/databases/(default)/documents'
        self.api(DB+docs+':commit',{'writes':[{'update':{'name':docs+'/previewAccess/'+u,
            'fields':{'active':{'booleanValue':True}}}} for u in uids]})
        site='sites/'+self.project
        if self.api(HOST+project+'/'+site,missing=True) is None:
            self.api(HOST+project+'/sites?siteId='+self.project,{})
        headers=json.loads(files['firebase.json'])['hosting']['headers'][0]['headers']
        version=self.api(HOST+site+'/versions',{'config':{'headers':[{'glob':'**',
            'headers':{h['key']:h['value'] for h in headers}}]}})['name']
        if not version.startswith(site+'/versions/'):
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
