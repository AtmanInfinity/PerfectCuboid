"""Share a branch between checkouts that cannot push, as a chain of small git bundles in one folder.

publish: write <branch>-<old>..<new>.bundle holding only the commits since the last published head, and
         update <branch>.json (head, previous head, bundle name, SHA-256). Nothing is written when the
         branch has not moved. The first publish starts from --base.
fetch:   apply, in order, every bundle in the chain that the local branch does not have yet, verifying each
         SHA-256 first, then fast-forward the local branch to the published head. Refuses to rewrite history.

Usage:
  python3 tools/sync_bundle.py publish DIR BRANCH [--base COMMIT]
  python3 tools/sync_bundle.py fetch DIR BRANCH
"""
import hashlib
import json
import os
import subprocess
import sys


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(index):
    if os.path.exists(index):
        with open(index) as f:
            return json.load(f)
    return {"head": None, "chain": []}


def publish(folder, branch, base):
    index = os.path.join(folder, f"{branch}.json")
    state = load(index)
    head = git("rev-parse", branch)
    old = state["head"] or git("rev-parse", base)
    if head == old:
        print("up to date", head[:7])
        return
    if subprocess.run(["git", "merge-base", "--is-ancestor", old, head], check=False).returncode != 0:
        sys.exit(f"{branch} does not descend from the published head {old[:7]}; refusing")
    name = f"{branch}-{old[:7]}..{head[:7]}.bundle"
    path = os.path.join(folder, name)
    git("bundle", "create", path, f"{old}..{branch}")
    state["chain"].append({"bundle": name, "from": old, "to": head, "sha256": sha256(path)})
    state["head"] = head
    tmp = index + ".part"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=1)
    os.replace(tmp, index)
    print("published", name)


def fetch(folder, branch):
    state = load(os.path.join(folder, f"{branch}.json"))
    if not state["head"]:
        sys.exit("nothing published")
    for link in state["chain"]:
        if subprocess.run(["git", "cat-file", "-e", link["to"] + "^{commit}"], check=False, capture_output=True).returncode == 0:
            continue
        path = os.path.join(folder, link["bundle"])
        if sha256(path) != link["sha256"]:
            sys.exit(f"checksum mismatch: {link['bundle']}")
        git("fetch", path, f"{branch}:refs/sync/{branch}")
    target = state["head"]
    local = subprocess.run(["git", "rev-parse", "--verify", "-q", branch], check=False, capture_output=True, text=True).stdout.strip()
    if local and subprocess.run(["git", "merge-base", "--is-ancestor", local, target], check=False).returncode != 0:
        sys.exit(f"local {branch} has commits not in the published head; rebase them onto {target[:7]} first")
    current = subprocess.run(["git", "symbolic-ref", "-q", "--short", "HEAD"], check=False, capture_output=True, text=True).stdout.strip()
    if current == branch:
        git("merge", "--ff-only", target)
    else:
        git("branch", "-f", branch, target)
    print(branch, "at", target[:7])


def main():
    if len(sys.argv) < 4 or sys.argv[1] not in ("publish", "fetch"):
        sys.exit(__doc__)
    mode, folder, branch = sys.argv[1:4]
    if mode == "publish":
        base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "HEAD"
        publish(folder, branch, base)
    else:
        fetch(folder, branch)


if __name__ == "__main__":
    main()
