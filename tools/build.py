"""Generate a dedicated Firebase Hosting bundle without changing the local-only source."""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]

def hash_script(html):
    script = html.split('<script>')[1].split('</script>')[0]
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    return re.sub("script-src 'sha256-[^']+", "script-src 'sha256-"+digest, html)

def check_target(project, app):
    if not re.fullmatch(r'el51-[a-z0-9]{6,16}-preview',project):
        raise ValueError('Se requiere un ID exclusivo el51-…-preview')
    if not re.fullmatch(r'1:[0-9]+:web:[a-f0-9]+',app):
        raise ValueError('ID de aplicación web inválido')

def render(html, project, app, config):
    check_target(project,app)
    number = app.split(':')[1]
    if (config.get('projectId')!=project or config.get('appId')!=app or
        str(config.get('messagingSenderId'))!=number or
        not re.fullmatch(r'AIza[A-Za-z0-9_-]{35}',config.get('apiKey',''))):
        raise ValueError('Configuración web incompatible con el proyecto de prueba')
    settings = dict(apiKey=config['apiKey'],projectId=project,projectNumber=number)
    marker = "Object.freeze({apiKey:'',projectId:''})"
    if html.count(marker)!=1 or html.count("connect-src 'self'")!=1:
        raise ValueError('Revisar plantilla')
    html = html.replace(marker,'Object.freeze('+json.dumps(settings)+')')
    html = html.replace("connect-src 'self'", "connect-src 'self' https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://firestore.googleapis.com")
    return hash_script(html)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project',required=True)
    parser.add_argument('--app',required=True)
    parser.add_argument('--publish',action='store_true',help='Publicar únicamente en el proyecto autorizado de Preview')
    args = parser.parse_args()
    if args.publish and args.project!='el51-890a29e26a-preview':
        raise ValueError('Publicación bloqueada fuera del proyecto autorizado')
    if (ROOT/'.firebaserc').exists():
        raise ValueError('Usa una copia limpia sin alias de proyectos')
    check_target(args.project,args.app)
    result = subprocess.check_output(['firebase','apps:sdkconfig','WEB',args.app,
                                      '--project',args.project,'--json'],cwd=ROOT)
    cfg = json.loads(result)['result']
    cfg = cfg.get('sdkConfig',cfg)
    if isinstance(cfg,str):
        cfg = json.loads(cfg)
    html = render((ROOT/'index.html').read_text(),args.project,args.app,cfg)
    out = ROOT/'dist'
    out.mkdir(exist_ok=True)
    assets = ['manifest.json','icon-192.png','icon-512.png','apple-touch-icon.png',
              'drive.html','drive.js','sw.js']
    if out.is_symlink() or any(f.is_symlink() or f.name not in assets+['index.html'] for f in out.iterdir()):
        raise ValueError('dist contiene archivos inesperados')
    for name in assets:
        shutil.copyfile(ROOT/name,out/name)
    (out/'index.html').write_text(html)
    print('Paquete listo para https://'+args.project+'.web.app')
    if args.publish:
        subprocess.run(['firebase','deploy','--project',args.project,'--config','firebase.json',
                        '--only','firestore:rules,hosting','--non-interactive'],cwd=ROOT,check=True)

if __name__=='__main__':
    main()
