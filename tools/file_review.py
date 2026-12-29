"""File a returned review ZIP into reports/reviews/ the way the project does it, and report what to check.

usage: python3 tools/file_review.py <review.zip> <topic-slug>

Steps: unzip into a new temporary folder; refuse if a private word appears (one per line in the
untracked file named by $PC_PRIVATE_WORDS, default ~/.config/perfect-cuboid/private-words.txt; the
script refuses to run without it, so the words themselves never enter the repository); verify the
reviewer's SHA256SUMS; validate review-response.json against the schema; file it in
reports/reviews/<start time>-<reviewer>-review-<topic>/ (start time from review-response.json, in
the reviewer's zone) as the ZIP it arrived in (received.zip, byte for byte) plus, for reading, the
reviewer's top-level report, response JSON and SHA256SUMS.txt taken out of it unchanged (KEEP);
print the verdicts, the started time and the model. It does not write response.md or the ledger:
those need reading the review. Keeping the ZIP whole keeps each release archive under the
1,000 files that Zenodo's preview lists.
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
# Top-level files of a returned review kept unpacked for reading; everything else stays in the ZIP.
KEEP = ("SHA256SUMS.txt", "review-response.json", "response.json", "REPORT.md", "report.md",
        "README.md", "README.txt", "REPRODUCE.md", "NOVELTY_AUDIT.md", "results.md")
WORDS = Path(os.environ.get("PC_PRIVATE_WORDS", Path.home() / ".config/perfect-cuboid/private-words.txt"))


PUBLIC_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com\b|example\.(?:org|com|net)\b)"
    r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)


def private_words(regex_only=False):
    """The words that must not appear in a filed review (fails closed without the file or --regex-only)."""
    if regex_only:
        return PUBLIC_EMAIL_RE
    if not WORDS.is_file():
        sys.exit(f"STOP: no private-word list at {WORDS} (one word per line, kept outside the repository; or pass --regex-only)")
    words = [w.strip() for w in WORDS.read_text(encoding="utf-8").splitlines() if w.strip()]
    if not words:
        sys.exit(f"STOP: {WORDS} is empty")
    return re.compile("|".join(map(re.escape, words)), re.IGNORECASE)


def broken_links(folder):
    """Relative Markdown links in the unpacked files of a filed review that point to nothing.

    The reviewer's files are kept as received, so these are not fixed: the link check in
    .github/workflows/checks.yml skips the reviewer's own report files (KEEP) and checks our
    response.md, so a broken link here matters only in response.md."""
    out = []
    for md in sorted(folder.rglob("*.md")):
        text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8", errors="replace"), flags=re.DOTALL)
        for target in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"`[^`]*`", "", text)):
            path = target.partition("#")[0]
            if path and not re.match(r"[a-z]+:", path) and not (md.parent / path).exists():
                out.append(f"{md.relative_to(folder)} -> {target}")
    return out


def main(zpath, topic, regex_only=False):
    forbidden = private_words(regex_only=regex_only)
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
        sys.exit(f"STOP: a private name or email appears in {hits[:5]}")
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
    resp_file = root / "review-response.json"
    if not resp_file.is_file():
        resp_file = root / "review.json"
    resp = json.loads(resp_file.read_text())
    schema = json.loads((REPO / "schemas/review-response.schema.json").read_text())
    try:
        jsonschema.validate(resp, schema)
        valid = True
    except jsonschema.ValidationError as e:
        valid = f"no: {e.message[:200]}"
    start = datetime.datetime.fromisoformat(resp["started"])
    # the product's first word ("ChatGPT (OpenAI)" -> chatgpt, "Antigravity (Google)" -> antigravity)
    reviewer = re.sub(r"\W+", "-", resp.get("reviewer", "x").split("(")[0].strip().lower()).strip("-") or "x"
    dest = REPO / "reports/reviews" / f"{start:%Y-%m-%dT%H%M}-{reviewer}-review-{topic}"
    if dest.exists():
        sys.exit(f"exists: {dest}")
    dest.mkdir(parents=True)
    shutil.copy2(zpath, dest / "received.zip")
    for name in (*KEEP, "review.json"):
        if (root / name).is_file():
            shutil.copy2(root / name, dest / name)
    broken = broken_links(dest)
    print(json.dumps({
        "folder": str(dest.relative_to(REPO)), "checksums": f"{n_sums - len(bad)} of {n_sums} match",
        "broken_relative_links": broken,
        "checksum_mismatches": bad, "schema_valid": valid,
        "started": resp["started"], "model": resp.get("model"), "reasoning": resp.get("reasoning_setting"),
        "interface": resp.get("interface"), "commit": resp.get("commit"),
        "verdicts": [(v["id"], v["verdict"]) for v in resp.get("verdicts", [])],
        "report": next((str(p.relative_to(dest)) for p in dest.glob("*") if p.name.lower() == "report.md"), None),
    }, indent=1))


if __name__ == "__main__":
    argv = sys.argv[1:]
    ro = "--regex-only" in argv
    pos = [a for a in argv if a != "--regex-only"]
    main(pos[0], pos[1], regex_only=ro)
