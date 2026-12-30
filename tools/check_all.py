"""Run every repository check in one command, in the same order as CI, before any commit.

    python3 tools/check_all.py            # also checks commit messages not yet on origin/main
    python3 tools/check_all.py --no-tests # skip the test suite (quick check of text-only changes)
    python3 tools/check_all.py --keep-going # run every check instead of stopping at first failure

Stops at the first failing check (unless --keep-going is passed) and prints what failed.
"""
import importlib.util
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
    failed: list[str] = []
    for name, cmd in CHECKS:
        if name == "tests" and "--no-tests" in argv:
            continue
        if name == "tests" and use_xdist:
            cmd = ["sh", "-c", "PYTHONPATH=src python3 -m pytest -q -n auto tests"]
        cmd = _with_active_python(cmd)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
        print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {name}: {tail[0]}")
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
