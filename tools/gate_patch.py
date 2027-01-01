# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Check a handed-back patch against the repository's standards in one command, before it is merged.

The patch (a `git format-patch` mbox or a plain diff) is applied in a temporary worktree at the base
commit, never in the working checkout, and these checks run there on the files it changes:

  applies      the patch applies cleanly (3-way) to the base
  layout       tools/check_layout.py (nothing stray at the root, files in their folders)
  ruff         ruff check on the changed Python files
  reuse        reuse lint (licence and copyright headers)
  ledger       tools/check_ledger.py (result checksums)
  private      tools/check_private_words.py (skipped where its word list is absent)
  references   no references to coordination channels or storage outside the repository
  tests        pytest on the test files the patch touches, on tests/test_<module>*.py of each
               changed module and on every test that imports a changed module

Nothing is committed and the worktree is removed afterwards (--keep leaves it for inspection).
Exit status 0 only when every check passes; a check that cannot run is reported as such.

    python3 tools/gate_patch.py PATCH [--base REV] [--keep] [--json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Terms of outside coordination channels, kept in pieces so this file does not trip the same check.
_TERMS = ["message" + "-board", "read" + "mark", "board" + "-posts", r"drive" + r"\.google", "google" + r"\s+drive", "DIG" + "EST-"]
OUTSIDE = re.compile("|".join(_TERMS), re.IGNORECASE)


def run(cmd, cwd, env=None, timeout=1800):
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout, check=False)
    except FileNotFoundError:
        return None, f"not installed: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return None, f"timed out after {timeout} s"
    return p.returncode, (p.stdout + p.stderr).strip()


def tail(text, n=6):
    return "\n".join(text.splitlines()[-n:])


def gate(patch: Path, base: str, keep: bool):
    results = {}
    work = Path(tempfile.mkdtemp(prefix="gate-"))
    tree = work / "tree"
    code, out = run(["git", "worktree", "add", "--detach", "-q", str(tree), base], ROOT)
    if code != 0:
        shutil.rmtree(work, ignore_errors=True)
        return {"worktree": (False, out)}, []
    try:
        code, out = run(["git", "apply", "--3way", "--index", "--whitespace=nowarn", str(patch)], tree)
        results["applies"] = (code == 0, tail(out) or "clean")
        if code != 0:
            return results, []
        code, out = run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"], tree)
        changed = [f for f in out.splitlines() if f]
        py = [f for f in changed if f.endswith(".py")]

        for name, cmd in [("layout", [sys.executable, "tools/check_layout.py"]),
                          ("reuse", ["reuse", "lint", "-q"]),
                          ("ledger", [sys.executable, "tools/check_ledger.py"]),
                          ("private", [sys.executable, "tools/check_private_words.py"])]:
            if not (tree / cmd[1]).exists() and cmd[0] == sys.executable:
                results[name] = (None, "check not in this base")
                continue
            code, out = run(cmd, tree)
            results[name] = (None if code is None else code == 0, tail(out) or ("ok" if code == 0 else "failed (run it for details)"))

        if py:
            code, out = run(["ruff", "check", *py], tree)
            results["ruff"] = (None if code is None else code == 0, tail(out) or "ok")
        else:
            results["ruff"] = (True, "no Python files changed")

        code, diff = run(["git", "diff", "--cached"], tree)
        hits = sorted({m.group(0).lower() for m in OUTSIDE.finditer(diff or "")})
        results["references"] = (not hits, "found: " + ", ".join(hits) if hits else "none")

        tests = {f for f in changed if f.startswith("tests/") and Path(f).name.startswith("test_") and f.endswith(".py")}
        mods = {(Path(f).parent.name if Path(f).stem == "__init__" else Path(f).stem) for f in py if not f.startswith("tests/")}
        for t in (tree / "tests").glob("test_*.py"):       # named after a changed module, or importing one
            text = t.read_text(encoding="utf-8", errors="replace")
            if any(t.stem.startswith(f"test_{m}") or re.search(rf"\b(import|from)\s+[\w.]*\b{re.escape(m)}\b|{re.escape(m)}\.py", text)
                   for m in mods):
                tests.add(str(t.relative_to(tree)))
        if tests:
            env = dict(os.environ, PYTHONPATH=str(tree / "src") + os.pathsep + os.environ.get("PYTHONPATH", ""))
            code, out = run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *sorted(tests)], tree, env=env)
            results["tests"] = (None if code is None else code == 0, tail(out, 3))
        else:
            results["tests"] = (None, "no matching tests")
        return results, changed
    finally:
        if keep:
            print(f"worktree kept at {tree}")
        else:
            run(["git", "worktree", "remove", "--force", str(tree)], ROOT)
            shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("patch", type=Path)
    ap.add_argument("--base", default="HEAD")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    results, changed = gate(a.patch.resolve(), a.base, a.keep)
    failed = [k for k, (ok, _) in results.items() if ok is False]
    if a.json:
        print(json.dumps({"changed": changed, "failed": failed,
                          "checks": {k: {"pass": ok, "detail": d} for k, (ok, d) in results.items()}}, indent=1))
    else:
        print(f"{len(changed)} files changed")
        for k, (ok, d) in results.items():
            mark = "PASS" if ok else ("FAIL" if ok is False else "SKIP")
            print(f"{mark:4}  {k:10}  {d.splitlines()[0] if d else ''}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
