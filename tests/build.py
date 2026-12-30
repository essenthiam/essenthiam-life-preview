"""No cloud calls. Verify the CLI boundaries and the contents of the publish directory."""
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import build

project='el51-test51-preview'
app='1:12345:web:abcdef'
cfg=dict(projectId=project,appId=app,apiKey='AIza'+'a'*35,messagingSenderId='12345')
assets={'index.html','manifest.json','icon-192.png','icon-512.png','apple-touch-icon.png',
        'drive.html','drive.js','sw.js'}
with TemporaryDirectory() as tmp:
    build.ROOT=Path(tmp)
    for name in assets:
        shutil.copyfile(name,build.ROOT/name)
    sys.argv=['build.py','--project',project,'--app',app]
    with patch.object(build.subprocess,'check_output',return_value=json.dumps({'result':{'sdkConfig':cfg}})), \
         patch.object(build.subprocess,'run') as deploy:
        build.main()
        deploy.assert_not_called()
        out=build.ROOT/'dist'
        assert {p.name for p in out.iterdir()}==assets
        assert build.hash_script((out/'index.html').read_text())==(out/'index.html').read_text()
        sys.argv.append('--publish')
        build.main()
        deploy.assert_called_once_with(['firebase','deploy','--project',project,'--config','firebase.json',
                                        '--only','firestore:rules,hosting','--non-interactive'],cwd=build.ROOT,check=True)
        deploy.reset_mock()
        (out/'unrelated.txt').touch()
        try:
            build.main()
        except ValueError:
            pass
        else:
            raise AssertionError('unexpected file')
        deploy.assert_not_called()
print('Build boundaries OK (CLI mocked)')
