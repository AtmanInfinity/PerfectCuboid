"""Run every repository check in one command, in the same order as CI, before any commit.

    python3 tools/check_all.py            # also checks commit messages not yet on origin/main
    python3 tools/check_all.py --no-tests # skip the test suite (quick check of text-only changes)
    python3 tools/check_all.py --keep-going # run every check instead of stopping at first failure
    python3 tools/check_all.py --changed    # rerun only checks whose inputs changed since they last passed
    python3 tools/check_all.py --changed --full-tests  # the same, with the whole test suite if tests must run

With --changed, each check's last passing state is kept outside the tracked files (in the clone's
git directory): a fingerprint of the check's command and of every file it reads (the index entries
of tracked files plus the contents of changed and untracked ones). A check whose fingerprint is
unchanged is reported as "ok (unchanged)" and not run. When the tests must run, only the test files
that changed, the tests named after a changed module (tests/test_<module>*.py) and the tests that
import a changed module are run; --full-tests runs the whole suite. A failing check is always run
again. The hook in tools/hooks/pre-commit runs this mode before every commit, with --touched:
a failing check then stops the commit only if a staged file is among the check's inputs, so an
unrelated failure elsewhere is reported but does not block a commit that cannot have caused it.

Stops at the first failing check (unless --keep-going is passed) and prints what failed.
"""
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKS = [
    ("layout", ["python3", "tools/check_layout.py"]),
    ("reports and citations", ["python3", "tools/check_reports.py"]),
    ("results ledger", ["python3", "tools/check_ledger.py"]),
    ("novelty gate", ["python3", "tools/check_novelty_gate.py"]),
    # the page on disk must equal what the generator writes (CI compares against the commit instead)
    ("results page is up to date", ["sh", "-c", ("cp site/results.md /tmp/results.before && "
                                                 "python3 tools/build_results_page.py >/dev/null && "
                                                 "cmp -s /tmp/results.before site/results.md")]),
    ("census docs and figures are up to date", ["python3", "tools/check_census_sync.py"]),
    ("release metadata is in sync", ["python3", "tools/check_release_sync.py"]),
    ("discovery surfaces are up to date", ["python3", "tools/build_discovery.py", "--check"]),
    ("semantic validation", ["python3", "tools/check_semantics.py"]),
    ("REUSE licensing", ["reuse", "lint"]),
    ("data package", ["frictionless", "validate", "data/datapackage.json"]),
    ("code style", ["ruff", "check", "--target-version", "py313", "src", "tests", "tools"]),
    ("commit messages", ["python3", "tools/check_commits.py"]),
    ("private words", ["python3", "tools/check_private_words.py"]),
    ("tests", ["sh", "-c", "PYTHONPATH=src python3 -m pytest -q tests"]),
]

# Files each check reads, for --changed. "." means the whole repository.
INPUTS = {
    "layout": ["."],
    "reports and citations": ["reports", "docs", "site", "README.md", "CHANGELOG.md", "tools/check_reports.py"],
    "results ledger": ["."],
    "novelty gate": ["results", "reports", "tools/check_novelty_gate.py"],
    "results page is up to date": ["results", "site/results.md", "tools/build_results_page.py"],
    "census docs and figures are up to date": ["data", "site", "README.md", "docs/releases", "src/fiber_status.py",
                                               "tools/check_census_sync.py", "tools/build_status.py",
                                               "tools/make_site_figures.py"],
    "release metadata is in sync": ["."],
    "discovery surfaces are up to date": ["."],
    "semantic validation": ["site", "codemeta.json", "CITATION.cff", "tools/check_semantics.py"],
    "REUSE licensing": ["."],
    "data package": ["data"],
    "code style": ["src", "tests", "tools"],
    "private words": ["."],
    "tests": ["src", "tests", "tools", "data", "results", "lean"],
}

# Generated from nearly every file; rebuilt before each push rather than on every commit.
REGENERATED = {"discovery surfaces are up to date"}


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False).stdout


def _state_path() -> Path:
    common = Path(_git("rev-parse", "--git-common-dir").strip())
    return (common if common.is_absolute() else ROOT / common) / "pc-checks" / "state.json"


def _fingerprint(name: str, cmd: list[str]) -> str:
    h = hashlib.sha256(json.dumps(cmd).encode())
    if name == "commit messages":
        h.update(_git("rev-list", "origin/main..HEAD").encode())
        h.update((ROOT / ".github/commitlint.config.mjs").read_bytes())
        return h.hexdigest()
    paths = INPUTS.get(name, ["."])
    h.update(_git("ls-files", "-s", "--", *paths).encode())
    dirty = _git("ls-files", "-m", "-o", "--exclude-standard", "--", *paths).split()
    for f in sorted(set(dirty)):
        fp = ROOT / f
        h.update(f.encode() + (fp.read_bytes() if fp.is_file() else b"<gone>"))
    return h.hexdigest()


def _changed_since(commit: str | None) -> list[str]:
    if not commit:
        return []
    out = _git("diff", "--name-only", commit, "--") + _git("ls-files", "-o", "--exclude-standard")
    return sorted({f for f in out.split() if f})


def _targeted_tests(changed: list[str]) -> list[str]:
    tests = {f for f in changed if f.startswith("tests/") and Path(f).name.startswith("test_") and f.endswith(".py")}
    mods = {(Path(f).parent.name if Path(f).stem == "__init__" else Path(f).stem) for f in changed if f.endswith(".py") and not f.startswith("tests/")}
    for t in (ROOT / "tests").glob("test_*.py"):
        rel = str(t.relative_to(ROOT))
        if any(Path(rel).stem.startswith(f"test_{m}") for m in mods):
            tests.add(rel)
            continue
        text = t.read_text(encoding="utf-8", errors="replace")
        if any(re.search(rf"\b(import|from)\s+[\w.]*\b{re.escape(m)}\b|{re.escape(m)}\.py", text) for m in mods):
            tests.add(rel)
    return sorted(t for t in tests if (ROOT / t).exists())


def _with_active_python(cmd: list[str]) -> list[str]:
    py = sys.executable
    if cmd[0] == "python3":
        return [py, *cmd[1:]]
    if cmd[0] == "sh" and len(cmd) == 3 and cmd[1] == "-c":
        return ["sh", "-c", cmd[2].replace("python3 ", f"{py} ")]
    return cmd


def main(argv: list[str]) -> int:
    use_xdist = importlib.util.find_spec("xdist") is not None
    keep_going = "--keep-going" in argv
    changed_mode = "--changed" in argv
    state_file = _state_path()
    state = {}
    if changed_mode and state_file.exists():
        try:
            state = json.loads(state_file.read_text())
        except ValueError:
            state = {}
    head = _git("rev-parse", "HEAD").strip()
    failed: list[str] = []
    for name, cmd in CHECKS:
        if name == "tests" and "--no-tests" in argv:
            continue
        fp = _fingerprint(name, cmd) if changed_mode else None
        if changed_mode and state.get(name, {}).get("fingerprint") == fp:
            print(f"ok   {name}: unchanged since it last passed")
            continue
        if name == "tests" and changed_mode and "--full-tests" not in argv and state.get(name, {}).get("commit"):
            targets = _targeted_tests(_changed_since(state[name]["commit"]))
            if not targets:
                print("ok   tests: no test reads a changed file")
                state[name] = {"fingerprint": fp, "commit": head}
                continue
            cmd = ["sh", "-c", "PYTHONPATH=src python3 -m pytest -q " + " ".join(targets)]
        elif name == "tests" and use_xdist:
            cmd = ["sh", "-c", "PYTHONPATH=src python3 -m pytest -q -n auto tests"]
        cmd = _with_active_python(cmd)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
        print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {name}: {tail[0]}")
        if changed_mode:
            if r.returncode == 0:
                state[name] = {"fingerprint": fp, "commit": head}
            else:
                state.pop(name, None)
            state_file.parent.mkdir(parents=True, exist_ok=True)
            state_file.write_text(json.dumps(state, indent=1))
        if r.returncode != 0 and "--touched" in argv and name in REGENERATED:
            print(f"     (not blocking: {name} is regenerated before each push; run python3 tools/build_discovery.py)")
            continue
        if r.returncode != 0 and "--touched" in argv and name != "commit messages":
            staged = _git("diff", "--cached", "--name-only", "HEAD").split()
            paths = INPUTS.get(name, ["."])
            if not any(p == "." or f == p or f.startswith(p.rstrip("/") + "/") for f in staged for p in paths):
                print(f"     (not blocking: no staged file is among the inputs of {name})")
                continue
        if r.returncode != 0:
            print((r.stdout + r.stderr)[-3000:])
            failed.append(name)
            if not keep_going:
                return 1
    if failed:
        print(f"failed checks ({len(failed)}): {', '.join(failed)}")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
