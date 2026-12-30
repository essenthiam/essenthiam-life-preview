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
start="""#@title 1 · Conectar y diagnosticar el proyecto existente
preview=None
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
try:
    candidate=connect(auth,google.auth,AuthorizedSession)
    candidate.diagnose()
    preview=candidate
except (GoogleError,RuntimeError) as exc:
    print('DETENIDO ·',exc)
except Exception as exc:
    print('DETENIDO ·',type(exc).__name__,'· Vuelve a autorizar Google en un entorno nuevo de Colab. No compartas credenciales.')
"""
finish="""#@title 2 · Reanudar la publicación de el51-890a29e26a-preview
Spark_confirmado = False #@param {type:"boolean"}
Region = "us-east1" #@param ["us-east1","europe-west1","southamerica-east1"]
UID_1 = "" #@param {type:"string"}
UID_2 = "" #@param {type:"string"}
if globals().get('preview') is None or getattr(preview,'project',None)!='el51-890a29e26a-preview':
    print('DETENIDO · Completa primero el diagnóstico del bloque 1.')
else:
    try:
        preview.publish(files,Region,[UID_1.strip(),UID_2.strip()],Spark_confirmado)
    except (GoogleError,RuntimeError,ValueError) as exc:
        print('DETENIDO ·',exc)
    except Exception as exc:
        print('DETENIDO ·',type(exc).__name__,'· Vuelve a conectar en el bloque 1. No compartas credenciales.')
"""
def cell(kind,text):
    data={'cell_type':kind,'metadata':{},'source':text.splitlines(True)}
    if kind=='code':
        data.update(execution_count=None,outputs=[],metadata={'cellView':'form'})
        compile(text,'cell','exec')
    return data

book={'nbformat':4,'nbformat_minor':0,'metadata':{'kernelspec':{'name':'python3','display_name':'Python 3'},
      'colab':{'name':'Essenthiam Preview · Reanudar publicación','provenance':[]}},
      'cells':[cell('markdown','''# Reanudar Essenthiam Life 5.1
**Destino único: el51-890a29e26a-preview.** No se crean proyectos, usuarios ni cuentas de facturación. En el entorno gratuito, pulsa ▶ en el bloque 1 y elige la misma cuenta de Google con la que administras este proyecto. El asistente comprueba el acceso y puede habilitar Firebase Management API si Google confirma que está desactivada en este proyecto. No concede roles.'''),
      cell('code',start),cell('markdown','''## Antes del segundo botón
Continúa solo si aparece **Acceso a Firebase confirmado**. Verifica [Spark](https://console.firebase.google.com/project/el51-890a29e26a-preview/overview) y copia los UID de las [dos cuentas ficticias existentes](https://console.firebase.google.com/project/el51-890a29e26a-preview/authentication/users). No introduzcas contraseñas. Selecciona la región si aún no hay base, marca Spark confirmado y pulsa ▶ para publicar las reglas y la PWA de prueba. Si aparece DETENIDO, revisa la guía. No compartas el cuaderno con resultados.'''),cell('code',finish)]}
Path('Activar-Preview.ipynb').write_text(json.dumps(book,ensure_ascii=False,indent=1)+'\n')
