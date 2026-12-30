"""Generate a Colab notebook with inline logic and hash-pinned static assets."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.activate import ASSETS

revision='a96d4bb3ff73e883d42cd33b03fbc7da2289910d'
base='https://raw.githubusercontent.com/essenthiam/essenthiam-life-preview/'+revision+'/'
hashes={}
for name in (*ASSETS,'firestore.rules','firebase.json'):
    raw=subprocess.check_output(['git','show',revision+':'+name])
    if raw!=Path(name).read_bytes():
        raise ValueError('Revisar la versión de '+name)
    hashes[name]=hashlib.sha256(raw).hexdigest()

build=Path('tools/build.py').read_text()
logic=Path('tools/activate.py').read_text().replace('from tools.build import render','')
start="""#@title 1 · Crear un proyecto de prueba nuevo
crear = False #@param {type:"boolean"}
if not crear:
    raise ValueError('Marca crear para autorizar un proyecto nuevo sin facturación.')
import base64
import requests
import google.auth
from google.colab import auth
from google.auth.transport.requests import AuthorizedSession
"""
start+=build[build.index('def hash_script'):build.index('def main')]+logic
start+='\nBASE='+repr(base)+'\nHASHES='+repr(hashes)+'\n'
start+="""
files={}
for name,digest in HASHES.items():
    response=requests.get(BASE+name,timeout=60)
    response.raise_for_status()
    if hashlib.sha256(response.content).hexdigest()!=digest:
        raise RuntimeError('El paquete ha cambiado. Detente.')
    files[name]=response.content
if 'preview' not in globals():
    auth.authenticate_user()
    credentials,_=google.auth.default()
    preview=Preview(AuthorizedSession(credentials))
preview.create()
"""
finish="""#@title 2 · Publicar la candidata en el nuevo proyecto
Spark_confirmado = False #@param {type:"boolean"}
Region = "us-east1" #@param ["us-east1","europe-west1","southamerica-east1"]
UID_1 = "" #@param {type:"string"}
UID_2 = "" #@param {type:"string"}
if 'preview' not in globals():
    raise RuntimeError('La sesión anterior terminó. No crees otro proyecto. Consulta la guía.')
preview.publish(files,Region,[UID_1.strip(),UID_2.strip()],Spark_confirmado)
"""
def cell(kind,text):
    data={'cell_type':kind,'metadata':{},'source':text.splitlines(True)}
    if kind=='code':
        data.update(execution_count=None,outputs=[],metadata={'cellView':'form'})
        compile(text,'cell','exec')
    return data

book={'nbformat':4,'nbformat_minor':0,'metadata':{'kernelspec':{'name':'python3','display_name':'Python 3'},
      'colab':{'name':'Essenthiam Preview · Activación gratuita','provenance':[]}},
      'cells':[cell('markdown','''# Essenthiam Life · Activar Preview
Usa solo el entorno gratuito de Colab. No selecciones “Ejecutar todas”. Marca **crear** y pulsa ▶ en el primer bloque. Google te pedirá autorización. El asistente genera un proyecto nuevo y no acepta el ID de otro proyecto. No escribas contraseñas ni claves aquí.'''),
      cell('code',start),cell('markdown','''## Antes del segundo botón
Usa los enlaces que aparecen arriba. Verifica **Spark**, activa Correo/contraseña y crea dos cuentas ficticias. Copia sus UID públicos abajo. Selecciona la región definitiva y marca Spark confirmado. Pulsa ▶ una sola vez. No compartas la copia del cuaderno con resultados.'''),cell('code',finish)]}
Path('Activar-Preview.ipynb').write_text(json.dumps(book,ensure_ascii=False,indent=1)+'\n')
