"""Fetch Denis Simon's GP scripts for ranks over number fields (ell.gp, ellcommon.gp, qfsolve.gp).

The scripts (Copyright 2011, 2014 Denis Simon, with code adapted by Peter Bruin in 2014; GPL) are taken from the free passagemath-pari wheel on PyPI,
no account needed. Copies are kept, unmodified, in src/vendor/simon. This tool re-downloads them into DEST (default: a
temporary check folder) and prints their SHA-256, so the vendored copies can be verified against the
source.

    python3 tools/fetch_simon.py [DEST]
"""
import hashlib
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

VERSION = "10.8.17"
FILES = ("ell.gp", "ellcommon.gp", "qfsolve.gp")
dest = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="simon-check-"))
dest.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, "-m", "pip", "download", f"passagemath-pari=={VERSION}", "--no-deps",
                    "-d", tmp, "-q"], check=True)
    wheel = next(Path(tmp).glob("*.whl"))
    with zipfile.ZipFile(wheel) as z:
        for name in FILES:
            data = z.read(f"sage/ext_data/pari/simon/{name}")
            (dest / name).write_bytes(data)
            print(hashlib.sha256(data).hexdigest(), dest / name)
