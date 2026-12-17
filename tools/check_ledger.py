"""Check results/ledger.json: schema, unique IDs, and that every evidence file
exists and matches its recorded SHA-256.

Run from the repository root:  python3 tools/check_ledger.py
Exits with status 1 if anything is wrong.
"""
import hashlib
import json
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

for r in ledger["results"]:
    for e in r["evidence"]:
        p = ROOT / e["path"]
        if not p.exists():
            problems.append(f"{r['id']}: missing file {e['path']}")
        elif "sha256" in e and hashlib.sha256(p.read_bytes()).hexdigest() != e["sha256"]:
            problems.append(f"{r['id']}: checksum changed for {e['path']}")

for p in problems:
    print("PROBLEM:", p)
print(f"checked {len(ids)} results: {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
sys.exit(1 if problems else 0)
