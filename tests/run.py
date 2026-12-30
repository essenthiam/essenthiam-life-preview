"""Run from the repository root. Use only an isolated, short-lived emulator."""
import hashlib
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

subprocess.run([sys.executable,'tests/build.py'],check=True)
subprocess.run([sys.executable,'tests/activation.py'],check=True)
version='1.19.8'
digest='9d43599ed6151199e8d604dc87fac51218e49e5f3a48519b1ae560bbe5e3382d'
url=f'https://storage.googleapis.com/firebase-preview-drop/emulator/cloud-firestore-emulator-v{version}.jar'
with tempfile.TemporaryDirectory() as temp:
    jar=Path(temp)/'emulator.jar'
    if os.getenv('FIRESTORE_JAR'):
        jar=Path(os.environ['FIRESTORE_JAR'])
    else:
        urllib.request.urlretrieve(url,jar)
    if hashlib.sha256(jar.read_bytes()).hexdigest()!=digest:
        raise RuntimeError('Unexpected emulator checksum')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    with open(Path(temp)/'emulator.log','w') as log:
        process=subprocess.Popen(['java','-jar',str(jar.resolve()),'--host','127.0.0.1',
            '--port',str(port),'--project_id','demo-essenthiam-preview','--rules',
            str(Path('firestore.rules').resolve())],cwd=temp,stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(150):
                if process.poll() is not None:
                    raise RuntimeError('Emulator startup failed')
                try:
                    socket.create_connection(('127.0.0.1',port),timeout=1).close()
                    break
                except OSError:
                    time.sleep(.2)
            else:
                raise RuntimeError('Emulator timeout')
            subprocess.run([sys.executable,'tests/integration.py'],check=True,
                           env={**os.environ,'PREVIEW_TEST_PORT':str(port)})
        finally:
            process.terminate()
            process.wait(timeout=30)
for script in ['check','performance']:
    subprocess.run([sys.executable,'-u','tests/'+script+'.py'],check=True)
subprocess.run([sys.executable,'-u','tests/migration.py'],check=True)
