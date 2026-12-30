"""Local comparison. Pass a directory containing the eight static files from the current site."""
from pathlib import Path
import hashlib,json,sys,zipfile

def check(root,installed):
    inventory=json.loads((root/'archivos.json').read_text())
    expected=inventory['Reversion-4e85dc4.zip']
    for line in (root/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ')
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Paquete alterado: '+name)
    for archive,contents in inventory.items():
        with zipfile.ZipFile(root/archive) as z:
            if len(z.namelist())!=len(contents) or set(z.namelist())!=set(contents):
                raise ValueError('Contenido inesperado en '+archive)
            for name,sha in contents.items():
                if hashlib.sha256(z.read(name)).hexdigest()!=sha:
                    raise ValueError('Archivo alterado: '+name)
    changes=[]
    for name,sha in expected.items():
        path=installed/name
        if not path.is_file() or path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            changes.append(name)
    return changes

if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('Uso: python verificar.py CARPETA_DE_LA_VERSION_ACTUAL')
    changes=check(Path(__file__).resolve().parent,Path(sys.argv[1]))
    if changes:
        sys.exit('PUBLICACIÓN BLOQUEADA. La referencia difiere en '+', '.join(changes))
    print('Archivos coincidentes. Aún requieren revisión el origen, las rutas, las reglas y los permisos.')
