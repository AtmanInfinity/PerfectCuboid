"""Refresh the SHA-256 recorded in results/ledger.json for the files named on the command line.

Use it after a deliberate change to an evidence file (and after re-checking the results that
cite it); check_ledger.py keeps flagging every other change.

    python3 tools/update_checksums.py docs/math/face-exclusion.md src/pair_census.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "results/ledger.json"
paths = set(sys.argv[1:])
ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
count = 0
for r in ledger["results"]:
    for e in r["evidence"]:
        if e["path"] in paths:
            e["sha256"] = hashlib.sha256((ROOT / e["path"]).read_bytes()).hexdigest()
            count += 1
LEDGER.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")   # keep the final newline
print(f"updated {count} evidence entries")
