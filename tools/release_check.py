"""Say whether the unreleased work holds a result that calls for a release (run before every push).

usage: python3 tools/release_check.py [--since TAG]

Compares results/ledger.json at HEAD with the ledger of the last release tag (or TAG) and lists the
results that are new or whose statement changed since, with their novelty label. A result labelled
`new` or `extension` is a release milestone: it is what a dated, citable Zenodo version protects. A
`reproduction`, `known` or documentation-only change is not, though the owner may release anyway.
Prints a one-line verdict last; exit status is 0 either way (this is a report, not a gate on pushing).
"""
import argparse
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MILESTONE = ("new", "extension")


def _git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout.strip()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since")
    x = ap.parse_args(argv)
    tag = x.since or _git("describe", "--tags", "--abbrev=0", "--match", "v*")
    old = {r["id"]: r for r in json.loads(_git("show", f"{tag}:results/ledger.json"))["results"]}
    new = json.loads((REPO / "results/ledger.json").read_text(encoding="utf-8"))["results"]
    changed = [r for r in new if r["id"] not in old or r["statement"] != old[r["id"]]["statement"]
               or r["status"] != old[r["id"]]["status"]]
    print(f"since {tag}: {len(changed)} new or changed ledger result(s)")
    for r in changed:
        kind = "new" if r["id"] not in old else "changed"
        print(f"  {r['id']} ({kind}): novelty {r.get('novelty', '?')}, status {r['status']}: {r.get('plain', r['title'])}")
    # a milestone is a new result labelled new/extension, or an old one newly labelled so; a changed
    # wording (a moved file, a corrected count) is listed but is not a milestone by itself
    hits = [r["id"] for r in changed if r.get("novelty") in MILESTONE
            and (r["id"] not in old or old[r["id"]].get("novelty") not in MILESTONE)]
    if hits:
        print(f"verdict: release milestone ({', '.join(hits)} labelled new or extension)")
    else:
        print("verdict: no release milestone (nothing new or extension since the last release)")


if __name__ == "__main__":
    main()
