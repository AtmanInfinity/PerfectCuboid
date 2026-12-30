"""Returned reviews are kept unchanged: every entry of a reviewer's SHA256SUMS.txt must match a file
of the review folder, unpacked or inside received.zip (docs/conventions/reviews.md)."""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REVIEWS = ROOT / "reports/reviews"
# Listed in the reviewer's sums but not filed back when the review arrived: copies of the request
# package the project sent (its repository snapshot, prompt and schemas) and three data files of
# the first audit. Nothing else may be missing.
NOT_FILED = {
    "2026-12-16-chatgpt-novelty-audit": {"census.json", "excluded.csv", "prior.csv"},
    "2026-12-17T2349-chatgpt-independent-review": {
        "input/PROMPT.txt", "input/repository-snapshot.zip", "input/review-request.json",
        "input/review-request.schema.json", "input/review-response.schema.json"},
    "2026-12-22T0003-chatgpt-review-r020-r023": {
        "inputs/repository-02af237.zip", "inputs/review-request.schema.json",
        "inputs/review-response.schema.json"},
    "2026-12-22T0046-chatgpt-review-r023-magma": {"inputs/repository-3e73b9c.zip"},
    "2026-12-22T0145-chatgpt-review-r021-lvalues": {"inputs/repository-e4de306.zip"},
    "2026-12-22T1401-chatgpt-review-r024-r025": {"inputs/repository-1e66470.zip"},
}


def _sums(folder):
    out = {}
    for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            out[name.strip().lstrip("*").removeprefix("./")] = h
    return out


def _lookup(folder, zf, name):
    for candidate in (name, name + ".txt"):              # a .bib filed before 2026-12-24 as .bib.txt
        if (folder / candidate).is_file():
            return (folder / candidate).read_bytes()
    if zf is not None:
        names = zf.namelist()
        # a ZIP whose files sit in one top-level folder (as file_review.py unpacks it)
        tops = {n.split("/", 1)[0] for n in names}
        prefix = next(iter(tops)) + "/" if len(tops) == 1 and all("/" in n for n in names) else ""
        for candidate in (name, prefix + name):
            if candidate in names:
                return zf.read(candidate)
    return None


def test_every_checksum_matches():
    checked = 0
    for folder in sorted(p for p in REVIEWS.iterdir() if (p / "SHA256SUMS.txt").is_file()):
        zf = zipfile.ZipFile(folder / "received.zip") if (folder / "received.zip").is_file() else None
        for name, h in _sums(folder).items():
            if name in NOT_FILED.get(folder.name, ()):
                continue
            data = _lookup(folder, zf, name)
            assert data is not None, f"{folder.name}: {name} missing"
            assert hashlib.sha256(data).hexdigest() == h, f"{folder.name}: {name} differs"
            checked += 1
    assert checked > 500


def test_packed_folders_hold_only_the_reading_files():
    for folder in REVIEWS.iterdir():
        if (folder / "received.zip").is_file():
            assert all(p.is_file() for p in folder.iterdir()), folder.name
