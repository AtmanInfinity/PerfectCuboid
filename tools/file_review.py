"""File a returned review ZIP into reports/reviews/ the way the project does it, and report what to check.

usage: python3 tools/file_review.py <review.zip> <topic-slug>

Steps: unzip into a new temporary folder; refuse if a private word appears (one per line in the
untracked file named by $PC_PRIVATE_WORDS, default ~/.config/perfect-cuboid/private-words.txt; the
script refuses to run without it, so the words themselves never enter the repository); verify the
reviewer's SHA256SUMS; validate review-response.json against the schema; copy unchanged into
reports/reviews/<start time>-<reviewer>-review-<topic>/ (start time from review-response.json, in
the reviewer's zone); rename any *.bib to *.bib.txt (one bibliography); print the verdicts, the
started time, the model and a response.md skeleton. It does not write response.md or the ledger:
those need reading the review.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORDS = Path(os.environ.get("PC_PRIVATE_WORDS", Path.home() / ".config/perfect-cuboid/private-words.txt"))


def private_words():
    """The words that must not appear in a filed review (fails closed without the file)."""
    if not WORDS.is_file():
        sys.exit(f"STOP: no private-word list at {WORDS} (one word per line, kept outside the repository)")
    words = [w.strip() for w in WORDS.read_text(encoding="utf-8").splitlines() if w.strip()]
    if not words:
        sys.exit(f"STOP: {WORDS} is empty")
    return re.compile("|".join(map(re.escape, words)), re.IGNORECASE)


def broken_links(folder):
    """Relative Markdown links in the filed review that point to nothing (after the .bib rename).

    The files are kept as received, so these are not fixed; any not covered by the link check's
    exclusions in .github/workflows/checks.yml must be added there, or the links job fails."""
    out = []
    for md in sorted(folder.rglob("*.md")):
        text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8", errors="replace"), flags=re.DOTALL)
        for target in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"`[^`]*`", "", text)):
            path = target.partition("#")[0]
            if path and not re.match(r"[a-z]+:", path) and not (md.parent / path).exists():
                out.append(f"{md.relative_to(folder)} -> {target}")
    return out


def main(zpath, topic):
    forbidden = private_words()
    zpath = Path(zpath)
    tmp = Path(tempfile.mkdtemp(prefix="review-"))
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            if n.startswith("/") or ".." in Path(n).parts:
                sys.exit(f"unsafe path in zip: {n}")
        z.extractall(tmp)
    roots = [p for p in tmp.iterdir()]
    root = roots[0] if len(roots) == 1 and roots[0].is_dir() else tmp
    hits = []
    for f in root.rglob("*"):
        if f.is_file() and f.stat().st_size < 50_000_000:
            try:
                if forbidden.search(f.read_bytes().decode("utf-8", "ignore")):
                    hits.append(str(f.relative_to(root)))
            except OSError:
                pass
    if hits:
        sys.exit(f"STOP: a private name appears in {hits[:5]}")
    sums = root / "SHA256SUMS.txt"
    bad = []
    n_sums = 0
    if sums.exists():
        for line in sums.read_text().splitlines():
            if not line.strip():
                continue
            h, name = line.split(None, 1)
            n_sums += 1
            f = root / name.strip().lstrip("*")
            if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != h:
                bad.append(name)
    import jsonschema
    resp = json.loads((root / "review-response.json").read_text())
    schema = json.loads((REPO / "schemas/review-response.schema.json").read_text())
    try:
        jsonschema.validate(resp, schema)
        valid = True
    except jsonschema.ValidationError as e:
        valid = f"no: {e.message[:200]}"
    start = datetime.datetime.fromisoformat(resp["started"])
    reviewer = "chatgpt" if "ChatGPT" in resp.get("reviewer", "") else re.sub(r"\W+", "-", resp.get("reviewer", "x").lower())
    dest = REPO / "reports/reviews" / f"{start:%Y-%m-%dT%H%M}-{reviewer}-review-{topic}"
    if dest.exists():
        sys.exit(f"exists: {dest}")
    shutil.copytree(root, dest)
    renamed = []
    for b in dest.rglob("*.bib"):
        b.rename(b.with_name(b.name + ".txt"))
        renamed.append(str(b.relative_to(dest)))
    broken = broken_links(dest)
    print(json.dumps({
        "folder": str(dest.relative_to(REPO)), "checksums": f"{n_sums - len(bad)} of {n_sums} match",
        "broken_relative_links": broken,
        "checksum_mismatches": bad, "schema_valid": valid, "renamed_bib": renamed,
        "started": resp["started"], "model": resp.get("model"), "reasoning": resp.get("reasoning_setting"),
        "interface": resp.get("interface"), "commit": resp.get("commit"),
        "verdicts": [(v["id"], v["verdict"]) for v in resp.get("verdicts", [])],
        "report": next((str(p.relative_to(dest)) for p in dest.glob("*") if p.name.lower() == "report.md"), None),
    }, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
