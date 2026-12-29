"""tools/append_review_package.py: appends chain onto a sealed package and are verified in order."""
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import append_review_package as arp


def _git(repo, *a):
    return subprocess.check_output(["git", "-C", str(repo), *a], text=True).strip()


def _commit(repo, name, text):
    (repo / name).write_text(text)
    _git(repo, "add", name)
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", f"docs: add {name}")
    return _git(repo, "rev-parse", "HEAD")


def _package(tmp, commit):
    req = json.dumps({"commit": commit}).encode()
    z = tmp / "review-package-2026-01-01T0000Z.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("review-package-2026-01-01T0000Z/review-request.json", req)
        zf.writestr("review-package-2026-01-01T0000Z/SHA256SUMS.txt",
                    f"{hashlib.sha256(req).hexdigest()}  review-request.json\n")
    return z


def test_appends_chain_and_detect_tampering(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    c1 = _commit(repo, "a.md", "a\n")
    z = _package(tmp_path, c1)
    root = tmp_path / "run"
    root.mkdir()
    (root / "r.csv").write_text("m,n\n1,2\n")
    lst = tmp_path / "list.txt"
    lst.write_text(str(root / "r.csv") + "\n")
    f1, m1 = arp.append(z, root, lst, repo=repo)
    assert m1["seq"] == 1 and m1["from_commit"] == m1["to_commit"] == c1 and m1["files_new_or_changed"] == 1
    c2 = _commit(repo, "b.md", "b\n")
    (root / "s.csv").write_text("x\n")
    lst.write_text(str(root / "r.csv") + "\n" + str(root / "s.csv") + "\n")
    f2, m2 = arp.append(z, root, lst, repo=repo)
    assert m2["seq"] == 2 and m2["from_commit"] == c1 and m2["to_commit"] == c2
    assert m2["files"] == 2 and m2["files_new_or_changed"] == 1      # r.csv unchanged, not copied again
    assert arp.verify(z, repo) == []
    with zipfile.ZipFile(z) as zf:
        names = zf.namelist()
    assert f"review-package-2026-01-01T0000Z/appends/{f2}/commits.mbox" in names
    with zipfile.ZipFile(z, "a") as zf:                               # a stray file in an append is reported
        zf.writestr(f"review-package-2026-01-01T0000Z/appends/{f1}/extra.txt", b"x")
    assert any("not in SHA256SUMS" in p for p in arp.verify(z))
