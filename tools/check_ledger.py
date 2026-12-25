"""Check results/ledger.json: schema, unique IDs, and that every evidence file
exists, matches its recorded SHA-256 and, in a Git checkout, is tracked by Git (a file that exists
only on this machine, for example one matched by .gitignore, would be missing from every clone).

Run from the repository root:  python3 tools/check_ledger.py
Exits with status 1 if anything is wrong.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ledger = json.loads((ROOT / "results/ledger.json").read_text(encoding="utf-8"))
schema = json.loads((ROOT / "schemas/result.schema.json").read_text(encoding="utf-8"))
problems = []

try:
    import jsonschema
    for r in ledger["results"]:
        for err in jsonschema.Draft202012Validator(schema).iter_errors(r):
            problems.append(f"{r.get('id', '?')}: schema: {err.message}")
except ImportError:
    print("note: jsonschema not installed; skipping schema check (pip install jsonschema)")

ids = [r["id"] for r in ledger["results"]]
for dup in {i for i in ids if ids.count(i) > 1}:
    problems.append(f"duplicate id {dup}")

tracked = None
if (ROOT / ".git").exists():
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True)
        tracked = set(out.stdout.decode("utf-8").split("\0"))
    except (OSError, subprocess.CalledProcessError):
        print("note: git ls-files failed; skipping the tracked-file check")

for r in ledger["results"]:
    for e in r["evidence"]:
        p = ROOT / e["path"]
        if not p.exists():
            problems.append(f"{r['id']}: missing file {e['path']}")
        elif "sha256" in e and hashlib.sha256(p.read_bytes()).hexdigest() != e["sha256"]:
            problems.append(f"{r['id']}: checksum changed for {e['path']}")
        if tracked is not None and p.exists() and e["path"] not in tracked:
            problems.append(f"{r['id']}: {e['path']} is not tracked by Git (check .gitignore; git add -f)")

for p in problems:
    print("PROBLEM:", p)
print(f"checked {len(ids)} results: {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
sys.exit(1 if problems else 0)
