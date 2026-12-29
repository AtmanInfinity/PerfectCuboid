"""Add to a sealed review or handoff package without rewriting it (docs/conventions/reviews.md, "Appendable packages").

usage:
    python3 tools/append_review_package.py append ZIP --root ROOT --files LIST [--state STATE.md] [--checks CHECKS.txt]
    python3 tools/append_review_package.py verify ZIP [--repo REPO]

A package built by tools/make_review_package.py is sealed once zipped: its files never change. Each append
is a new folder <package>/appends/NNNN-<YYYY-MM-DD>T<HHMMSS>Z/ holding
  - APPEND.json: sequence number, time, the SHA-256 of the predecessor's SHA256SUMS.txt (the base package's for
    0001), the commit range from_commit..to_commit, and the number of files;
  - repository-<from>-<to>.bundle (git bundle of from..to, ref HEAD) and commits.mbox (git format-patch --stdout
    from..to), when the repository moved;
  - files/<path relative to ROOT>: every file in LIST (one absolute path per line, under ROOT) that is new or whose
    SHA-256 differs from its copy in the latest earlier append; files.tsv lists all of LIST with their SHA-256;
  - STATE.md and CHECKS.txt when given, MANIFEST.md (what is in the append) and SHA256SUMS.txt (every other file
    of the append).
The chain of predecessor checksums makes the appends verifiable in order; `verify` checks the base sums, every
append's sums, the chain, the sequence and the commit ranges, and with --repo that each bundle applies.
The ZIP is copied, appended to with zipfile's append mode (earlier entries are not rewritten), verified, and only
then moved over the original, so an interrupted append leaves the previous ZIP intact.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _top(zf):
    tops = {n.split("/", 1)[0] for n in zf.namelist()}
    if len(tops) != 1:
        sys.exit(f"package must have one top folder, found {sorted(tops)}")
    return tops.pop()


def _appends(zf, top):
    seqs = sorted({n.split("/")[2] for n in zf.namelist() if n.startswith(f"{top}/appends/") and n.count("/") >= 3})
    return [(s, json.loads(zf.read(f"{top}/appends/{s}/APPEND.json"))) for s in seqs]


def _sums(text):
    out = {}
    for line in text.splitlines():
        if line.strip():
            h, name = line.split("  ", 1)
            out[name] = h
    return out


def verify(zpath, repo=None):
    problems = []
    with zipfile.ZipFile(zpath) as zf:
        top = _top(zf)
        names = set(zf.namelist())
        base = zf.read(f"{top}/SHA256SUMS.txt")
        for name, h in _sums(base.decode()).items():
            if sha(zf.read(f"{top}/{name}")) != h:
                problems.append(f"base: {name} does not match SHA256SUMS.txt")
        prev_sums = sha(base)
        prev_commit = json.loads(zf.read(f"{top}/review-request.json"))["commit"]
        for i, (folder, meta) in enumerate(_appends(zf, top), start=1):
            d = f"{top}/appends/{folder}"
            if meta["seq"] != i or not folder.startswith(f"{i:04d}-"):
                problems.append(f"{folder}: sequence {meta['seq']} out of order (expected {i})")
            if meta["previous_sha256sums"] != prev_sums:
                problems.append(f"{folder}: predecessor checksum does not match")
            if meta["from_commit"] != prev_commit:
                problems.append(f"{folder}: from_commit {meta['from_commit'][:7]} is not the previous head {prev_commit[:7]}")
            raw = zf.read(f"{d}/SHA256SUMS.txt")
            listed = _sums(raw.decode())
            for name, h in listed.items():
                if sha(zf.read(f"{d}/{name}")) != h:
                    problems.append(f"{folder}: {name} does not match SHA256SUMS.txt")
            extra = {n[len(d) + 1:] for n in names if n.startswith(d + "/") and not n.endswith("/")} - set(listed) - {"SHA256SUMS.txt"}
            if extra:
                problems.append(f"{folder}: files not in SHA256SUMS.txt: {sorted(extra)[:5]}")
            if repo and meta["from_commit"] != meta["to_commit"]:
                b = f"{d}/repository-{meta['from_commit'][:7]}-{meta['to_commit'][:7]}.bundle"
                with tempfile.NamedTemporaryFile(suffix=".bundle") as t:
                    t.write(zf.read(b))
                    t.flush()
                    r = subprocess.run(["git", "-C", str(repo), "bundle", "verify", "-q", t.name],
                                       capture_output=True, text=True, check=False)
                    if r.returncode:
                        problems.append(f"{folder}: bundle does not verify: {r.stderr.strip()[:200]}")
            prev_sums, prev_commit = sha(raw), meta["to_commit"]
    return problems


def append(zpath, root, listfile, state=None, checks=None, repo=REPO):
    zpath, root = Path(zpath), Path(root).resolve()
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    with zipfile.ZipFile(zpath) as zf:
        top = _top(zf)
        done = _appends(zf, top)
        if done:
            last_folder, last = done[-1]
            prev_sums = sha(zf.read(f"{top}/appends/{last_folder}/SHA256SUMS.txt"))
            prev_commit = last["to_commit"]
        else:
            prev_sums = sha(zf.read(f"{top}/SHA256SUMS.txt"))
            prev_commit = json.loads(zf.read(f"{top}/review-request.json"))["commit"]
        known = {}
        for folder, _ in done:
            for line in zf.read(f"{top}/appends/{folder}/files.tsv").decode().splitlines()[1:]:
                p, h = line.split("\t")
                known[p] = h
    seq = len(done) + 1
    folder = f"{seq:04d}-{time.strftime('%Y-%m-%dT%H%M%SZ', time.gmtime())}"
    d = f"{top}/appends/{folder}"
    entries, index, new = {}, [], []
    for line in Path(listfile).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        p = Path(line.strip()).resolve()
        rel = p.relative_to(root).as_posix()
        data = p.read_bytes()
        h = sha(data)
        index.append(f"{rel}\t{h}")
        if known.get(rel) != h:
            entries[f"files/{rel}"] = data
            new.append(rel)
    entries["files.tsv"] = ("path\tsha256\n" + "\n".join(index) + "\n").encode()
    if head != prev_commit:
        with tempfile.TemporaryDirectory() as t:
            b = Path(t) / "x.bundle"
            subprocess.run(["git", "-C", str(repo), "bundle", "create", "-q", str(b), f"{prev_commit}..HEAD"], check=True)
            entries[f"repository-{prev_commit[:7]}-{head[:7]}.bundle"] = b.read_bytes()
        entries["commits.mbox"] = subprocess.check_output(["git", "-C", str(repo), "format-patch", "--stdout", f"{prev_commit}..HEAD"])
    for src, name in ((state, "STATE.md"), (checks, "CHECKS.txt")):
        if src:
            entries[name] = Path(src).read_bytes()
    meta = {"seq": seq, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "previous_sha256sums": prev_sums,
            "from_commit": prev_commit, "to_commit": head, "files": len(index), "files_new_or_changed": len(new)}
    entries["APPEND.json"] = (json.dumps(meta, indent=2) + "\n").encode()
    log = subprocess.check_output(["git", "-C", str(repo), "log", "--format=| `%h` | %s |", f"{prev_commit}..HEAD"], text=True)
    entries["MANIFEST.md"] = (
        f"# Append {seq:04d} to {top}\n\n- Time: {meta['time']}\n- Commits {prev_commit[:7]}..{head[:7]}"
        f" ({log.count(chr(10))}); apply with `git fetch <bundle> HEAD` in a clone of the base bundle, or"
        f" `git am --keep-cr commits.mbox`.\n- Files: {len(index)} listed in files.tsv, {len(new)} new or changed under"
        f" files/ (paths relative to the run root).\n- Chain: APPEND.json names the SHA-256 of the predecessor's"
        f" SHA256SUMS.txt; check with `python3 tools/append_review_package.py verify <zip>`.\n\n"
        + ("| Commit | Subject |\n| --- | --- |\n" + log if log else "No new commits.\n")
        + ("\n## New or changed files\n\n" + "\n".join(f"- `{p}`" for p in new) + "\n" if new else "")).encode()
    entries["SHA256SUMS.txt"] = ("\n".join(f"{sha(v)}  {k}" for k, v in sorted(entries.items())) + "\n").encode()
    with tempfile.TemporaryDirectory(dir=zpath.parent) as t:
        tmp = Path(t) / zpath.name
        shutil.copyfile(zpath, tmp)
        with zipfile.ZipFile(tmp, "a", zipfile.ZIP_DEFLATED) as zf:
            for k in sorted(entries):
                zf.writestr(f"{d}/{k}", entries[k])
        problems = verify(tmp)
        if problems:
            sys.exit("append not written: " + "; ".join(problems))
        os.replace(tmp, zpath)
    return folder, meta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("append")
    a.add_argument("zip")
    a.add_argument("--root", required=True)
    a.add_argument("--files", required=True)
    a.add_argument("--state")
    a.add_argument("--checks")
    v = sub.add_parser("verify")
    v.add_argument("zip")
    v.add_argument("--repo")
    args = ap.parse_args(argv)
    if args.cmd == "append":
        folder, meta = append(args.zip, args.root, args.files, args.state, args.checks)
        print(folder, json.dumps(meta))
    else:
        problems = verify(args.zip, args.repo)
        for p in problems:
            print("PROBLEM:", p)
        print("verify:", "OK" if not problems else f"{len(problems)} problem(s)")
        sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
