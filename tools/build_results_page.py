"""Render site/results.md from results/ledger.json.

Run from the repository root:  python3 tools/build_results_page.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/AtmanInfinity/PerfectCuboid/blob/main/"

ledger = json.loads((ROOT / "results/ledger.json").read_text(encoding="utf-8"))

def esc(s: str) -> str:
    return s.replace("|", "\\|")

lines = [
    "---",
    "layout: page",
    "title: Results",
    "permalink: /results.html",
    "---",
    "",
    ("Every result of the project, with its status. Generated from "
     f"[`results/ledger.json`]({REPO}results/ledger.json); updated {ledger['updated']}."),
    "",
    ("Status tags are explained in "
     f"[docs/program.md]({REPO}docs/program.md#status-tags)."),
    "",
    "| ID | Result | Status | New? |",
    "| --- | --- | --- | --- |",
]
for r in ledger["results"]:
    lines.append(f"| {r['id']} | {esc(r['title'])} | `{r['status']}` | {r.get('novelty', '')} |")
lines.append("")
for r in ledger["results"]:
    lines += [f"## {r['id']}: {r['title']}", "", r["plain"], "", f"**Statement.** {r['statement']}", ""]
    lines.append(f"**Status:** `{r['status']}`")
    if r.get("depends_on"):
        deps = "; ".join(f"{d['ref']} ({d['status']})" for d in r["depends_on"])
        lines.append(f"  \n**Depends on:** {deps}")
    if r.get("sources"):
        lines.append(f"  \n**Sources:** {'; '.join(r['sources'])}")
    lines.append(f"  \n**Produced by:** {', '.join(r['produced_by'])}")
    for c in r.get("checked_by", []):
        lines.append(f"  \n**Checked by:** {c['by']}: {c['method']}. Outcome: {c['outcome']}.")
    if r.get("scope_note"):
        lines.append(f"  \n**Scope:** {r['scope_note']}")
    files = ", ".join(f"[`{e['path']}`]({REPO}{e['path']})" for e in r["evidence"])
    lines.append(f"  \n**Files:** {files}")
    if r.get("published_in"):
        lines.append("  \n**Published in:** " + ", ".join(f"<{u}>" for u in r["published_in"]))
    if r.get("submitted_in"):
        lines.append("  \n**Submitted to:** " + ", ".join(f"<{u}>" for u in r["submitted_in"]))
    lines.append("")

(ROOT / "site/results.md").write_text("\n".join(lines), encoding="utf-8")
print(f"wrote site/results.md ({len(ledger['results'])} results)")
