"""Build a review package for the given ledger ids at HEAD, as docs/conventions/reviews.md describes.

usage: QUESTIONS='[...]' [EXTRA_FILES=a,b] python3 tools/make_review_package.py OUT_DIR R-028 R-029 ...

Writes OUT_DIR/review-package-<UTC time>/ and its .zip: review-request.json (validated against
schemas/review-request.schema.json), PROMPT.txt (the prompt in reviews.md, filled in), both schemas,
repository-<sha>.zip (git archive of HEAD), repository-<sha>.bundle (a Git bundle of HEAD with the tags and the main branch, so that
the reviewer can clone it, check the commit and run tools/check_all.py offline) and SHA256SUMS.txt. QUESTIONS is a JSON list of the
questions for the reviewer.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import jsonschema

REPO = Path(__file__).resolve().parent.parent
URL = "https://github.com/AtmanInfinity/PerfectCuboid"


def sha256(p):
    return hashlib.sha256((REPO / p).read_bytes()).hexdigest()


def bundle_refs(repo):
    """Refs for the bundle: HEAD, every tag, and the main branch if there is one.

    A clone of the bundle then has the release tags (tools/check_census_sync.py skips the notes of a
    tagged release) and origin/main (tools/check_commits.py checks origin/main..HEAD).
    """
    has_main = subprocess.run(["git", "-C", str(repo), "rev-parse", "-q", "--verify", "refs/heads/main"],
                              check=False, capture_output=True).returncode == 0
    return ["HEAD", "--tags"] + (["main"] if has_main else [])


def main(out_dir, ids):
    sha = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    stamp = time.strftime("%Y-%m-%dT%H%MZ", time.gmtime())
    out = Path(out_dir) / f"review-package-{stamp}"
    out.mkdir(parents=True, exist_ok=False)
    ledger = json.loads((REPO / "results/ledger.json").read_text(encoding="utf-8"))
    claims, files = [], set()
    for r in ledger["results"]:
        if r["id"] in ids:
            ev = [e["path"] for e in r["evidence"]]
            claims.append({"id": r["id"], "statement": r["statement"], "status": r["status"], "evidence": ev})
            files.update(ev)
    missing = set(ids) - {c["id"] for c in claims}
    if missing:
        sys.exit(f"unknown ledger ids: {sorted(missing)}")
    files.update(a for a in os.environ.get("EXTRA_FILES", "").split(",") if a)
    req = {"repository": URL, "commit": sha, "date": time.strftime("%Y-%m-%d"), "claims": claims,
           "files": [{"path": p, "sha256": sha256(p)} for p in sorted(files)],
           "questions": json.loads(os.environ["QUESTIONS"])}
    jsonschema.validate(req, json.loads((REPO / "schemas/review-request.schema.json").read_text(encoding="utf-8")))
    (out / "review-request.json").write_text(json.dumps(req, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = (REPO / "docs/conventions/reviews.md").read_text(encoding="utf-8")
    prompt = re.search(r"## The prompt.*?```\n(.*?)```", md, re.DOTALL).group(1).replace("<url>", URL).replace("<sha>", sha)
    if "<" in re.sub(r"<YYYY-MM-DD>T<HHMM><zone>-<your product>", "", prompt):
        sys.exit("unfilled placeholder in the prompt")
    (out / "PROMPT.txt").write_text(prompt, encoding="utf-8")
    for s in ("review-request.schema.json", "review-response.schema.json"):
        (out / s).write_bytes((REPO / "schemas" / s).read_bytes())
    subprocess.run(["git", "-C", str(REPO), "archive", "--format=zip", "-o", str(out / f"repository-{sha[:7]}.zip"), sha], check=True)
    subprocess.run(["git", "-C", str(REPO), "bundle", "create", "-q", str(out / f"repository-{sha[:7]}.bundle"),
                    *bundle_refs(REPO)], check=True)
    sums = [f"{hashlib.sha256((out / f).read_bytes()).hexdigest()}  {f}" for f in sorted(os.listdir(out))]
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    z = Path(str(out) + ".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(out)):
            zf.write(out / f, f"{out.name}/{f}")
    print(z)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
