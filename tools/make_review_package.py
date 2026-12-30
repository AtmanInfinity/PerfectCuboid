"""Build a review package for the given ledger ids at HEAD, as docs/conventions/reviews.md describes.

usage: QUESTIONS='[...]' [PREPARED_BY='{"product": ..., "model": ..., "reasoning": ...}'] [EXTRA_FILES=a,b] [ATTACH=x.mbox,NOTES.md] python3 tools/make_review_package.py OUT_DIR R-028 ...

Writes OUT_DIR/review-package-<UTC time>/ and its .zip: review-request.json (validated against
schemas/review-request.schema.json), PROMPT.txt (the prompt in reviews.md, filled in, with the versions read from the pin files), both schemas,
repository-<sha>.zip (git archive of HEAD), repository-<sha>.bundle (a Git bundle of HEAD with the tags and the main branch, so that
the reviewer can clone it, check the commit and run tools/check_all.py offline), the files named in ATTACH
(for a patch review, the patch as one .mbox and a note on it; reviews.md) and SHA256SUMS.txt. QUESTIONS is a
JSON list of the questions for the reviewer. EXTRA_FILES are repository paths listed in the request with their
SHA-256.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import tomllib
import zipfile
from pathlib import Path

import jsonschema

REPO = Path(__file__).resolve().parent.parent
URL = "https://github.com/AtmanInfinity/PerfectCuboid"


def sha256(p):
    return hashlib.sha256((REPO / p).read_bytes()).hexdigest()


def pinned_versions(repo):
    """The versions the repository pins, read from its pin files, for the prompt's placeholders.

    Python and PARI/GP from .github/workflows/checks.yml (the interpreter it installs and the PARI
    version it asserts), the Python packages from tools/requirements.txt, Lean from
    lean/lean-toolchain and Mathlib from lean/lakefile.toml.
    """
    repo = Path(repo)
    workflow = (repo / ".github/workflows/checks.yml").read_text(encoding="utf-8")
    python = re.search(r"\bpython=([0-9.]+)", workflow).group(1)
    pari = ".".join(re.search(r"assert tuple\(v\) == \((\d+), (\d+), (\d+)\)", workflow).groups())
    packages = []
    for line in (repo / "tools/requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            name, ver = line.split("==")
            packages.append(f"{name.strip()} {ver.strip()}")
    lean = (repo / "lean/lean-toolchain").read_text(encoding="utf-8").strip().split(":")[-1].lstrip("v")
    lake = tomllib.loads((repo / "lean/lakefile.toml").read_text(encoding="utf-8"))
    mathlib = next(r["rev"] for r in lake["require"] if r["name"] == "mathlib")
    lines = [""]
    for i, pkg in enumerate(packages):  # wrap between packages, never inside "name version"
        item = pkg + ("," if i < len(packages) - 1 else "")
        if lines[-1] and len(lines[-1]) + 1 + len(item) > 94:
            lines.append("")
        lines[-1] = f"{lines[-1]} {item}".strip()
    wrapped = "\n".join("  " + x for x in lines)
    return {"<python>": python, "<pari>": pari, "  <python packages>": wrapped,
            "<lean>": lean, "<mathlib>": mathlib}


def attach(out, paths):
    """Copy the files in paths into the package under their own names, never over a package file."""
    for p in map(Path, paths):
        if p.name == "SHA256SUMS.txt" or (out / p.name).exists():
            sys.exit(f"attached file would replace {p.name} in the package")
        (out / p.name).write_bytes(p.read_bytes())


def bundle_refs(repo):
    """Refs for the bundle: HEAD, every tag, and the main branch (or, in a detached clone, origin/main).

    A clone of the bundle then has the release tags (tools/check_census_sync.py skips the notes of a
    tagged release) and origin/main (tools/check_commits.py checks origin/main..HEAD).
    """
    def has(ref):
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "-q", "--verify", ref],
                              check=False, capture_output=True).returncode == 0
    if has("refs/heads/main"):
        return ["HEAD", "--tags", "main"]
    if has("refs/remotes/origin/main"):        # a detached clone: keep the remote-tracking base
        return ["HEAD", "--tags", "refs/remotes/origin/main"]
    return ["HEAD", "--tags"]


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
    req = {"repository": URL, "commit": sha, "date": time.strftime("%Y-%m-%d", time.gmtime()), "claims": claims,
           "files": [{"path": p, "sha256": sha256(p)} for p in sorted(files)],
           "questions": json.loads(os.environ["QUESTIONS"])}
    if os.environ.get("PREPARED_BY"):     # {"product", "model", "reasoning"} of the agent building the package
        req["prepared_by"] = json.loads(os.environ["PREPARED_BY"])
    jsonschema.validate(req, json.loads((REPO / "schemas/review-request.schema.json").read_text(encoding="utf-8")))
    (out / "review-request.json").write_text(json.dumps(req, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = (REPO / "docs/conventions/reviews.md").read_text(encoding="utf-8")
    prompt = re.search(r"## The prompt.*?```\n(.*?)```", md, re.DOTALL).group(1).replace("<url>", URL).replace("<sha>", sha)
    for key, value in pinned_versions(REPO).items():
        prompt = prompt.replace(key, value)
    if "<" in re.sub(r"<YYYY-MM-DD>T<HHMM><zone>-<your product>", "", prompt):
        sys.exit("unfilled placeholder in the prompt")
    (out / "PROMPT.txt").write_text(prompt, encoding="utf-8")
    for s in ("review-request.schema.json", "review-response.schema.json"):
        (out / s).write_bytes((REPO / "schemas" / s).read_bytes())
    subprocess.run(["git", "-C", str(REPO), "archive", "--format=zip", "-o", str(out / f"repository-{sha[:7]}.zip"), sha], check=True)
    subprocess.run(["git", "-C", str(REPO), "bundle", "create", "-q", str(out / f"repository-{sha[:7]}.bundle"),
                    *bundle_refs(REPO)], check=True)
    attach(out, [a for a in os.environ.get("ATTACH", "").split(",") if a])
    sums = [f"{hashlib.sha256((out / f).read_bytes()).hexdigest()}  {f}" for f in sorted(os.listdir(out))]
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    z = Path(str(out) + ".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(out)):
            zf.write(out / f, f"{out.name}/{f}")
    print(z)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
