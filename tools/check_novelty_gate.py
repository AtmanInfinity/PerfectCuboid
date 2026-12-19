"""Novelty gate: block publication of results whose novelty has not been reviewed.

Every result in results/ledger.json with novelty "extension" or "new" must have a
novelty_review pointing to an existing file in reports/literature/ whose verdict agrees with
the label (a review verdict of "known" or "partly-known" cannot support the label "new").
Nothing about such a result may be published (repository, website, release, paper,
formal-conjectures) until this check passes.

Run from the repository root:  python3 tools/check_novelty_gate.py
Exits with status 1 if any result fails the gate.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ledger = json.loads((ROOT / "results/ledger.json").read_text(encoding="utf-8"))
problems = []
for r in ledger["results"]:
    if r["novelty"] not in ("extension", "new"):
        continue
    rev = r.get("novelty_review")
    if not rev:
        problems.append(f"{r['id']}: novelty '{r['novelty']}' has no novelty review")
        continue
    if not rev["path"].startswith("reports/literature/"):
        problems.append(f"{r['id']}: novelty_review path must be under reports/literature/: {rev['path']}")
    if not (ROOT / rev["path"]).exists():
        problems.append(f"{r['id']}: review file missing: {rev['path']}")
    if r["novelty"] == "new" and rev["verdict"] != "new":
        problems.append(f"{r['id']}: labelled 'new' but the review says '{rev['verdict']}'")
for p in problems:
    print("GATE:", p)
print(f"novelty gate: {'OK' if not problems else str(len(problems)) + ' result(s) blocked'}")
sys.exit(1 if problems else 0)
