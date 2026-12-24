"""Pack a review folder filed before 2026-12-24 into the current layout (docs/conventions/reviews.md).

usage: python3 tools/pack_review.py reports/reviews/<folder> [...]

Every tracked file of the folder except our response.md and the reviewer's top-level files in
file_review.KEEP moves into received.zip, unchanged, under its path in the folder. A file renamed
on filing from *.bib to *.bib.txt goes back to its received name inside the ZIP. The ZIP is
deterministic (sorted names, fixed timestamps), so packing the same files gives the same bytes,
and tests/test_review_archives.py checks every entry of the reviewer's SHA256SUMS.txt against it.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from file_review import KEEP

REPO = Path(__file__).resolve().parent.parent
OURS = ("response.md", "received.zip")


def pack(folder):
    folder = Path(folder)
    tracked = subprocess.run(["git", "ls-files", "-z", "--", str(folder)], cwd=REPO,
                             capture_output=True, check=True).stdout.decode().split("\0")
    files = sorted(Path(f).relative_to(folder.relative_to(REPO) if folder.is_absolute() else folder)
                   for f in tracked if f)
    move = [f for f in files if not (len(f.parts) == 1 and f.name in KEEP + OURS)]
    if not move:
        return 0
    target = folder / "received.zip"
    if target.exists():
        sys.exit(f"exists: {target}")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in move:
            name = f.as_posix()
            if name.endswith(".bib.txt"):
                name = name[:-4]
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (folder / f).read_bytes())
    for f in move:
        (folder / f).unlink()
    for d in sorted({p for f in move for p in (folder / f).parents if folder in p.parents},
                    key=lambda p: -len(p.parts)):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    return len(move)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        print(arg, pack(REPO / arg if not Path(arg).is_absolute() else Path(arg)))
