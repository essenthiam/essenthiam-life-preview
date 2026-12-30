"""Package both static archives with review materials. Offline only."""
from pathlib import Path
import sys
import tempfile
from package import archive, package, ROOT

with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    package(folder)
    files={file.name:file.read_bytes() for file in folder.iterdir()}
    for src,name in [('DANTE.md','DANTE.md'),('verify.py','verificar.py'),('rules_check.py','reglas.py')]:
        files[name]=(ROOT/'release'/src).read_bytes()
    archive(Path(sys.argv[1]),files)
