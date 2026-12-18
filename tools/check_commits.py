"""Check commit messages against docs/conventions/commits.md before they leave this machine.

The type list and header length are read from .github/commitlint.config.mjs (one source of truth
for CI and local checks). On top of commitlint's rules this checks the project's own rules: an
Assisted-by trailer on every commit, a declared model for every agent, and no words that reveal
drafts or private matters.

    python3 tools/check_commits.py                 # commits on this branch not on origin/main
    python3 tools/check_commits.py REV_RANGE       # e.g. 6f663c4..HEAD
    python3 tools/check_commits.py --file MSGFILE  # one message (used by tools/hooks/commit-msg)
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = (ROOT / ".github/commitlint.config.mjs").read_text(encoding="utf-8")
TYPES = set(re.findall(r"'(\w+)'", re.search(r"'type-enum':\s*\[[^\[]*\[([^\]]*)\]", CONFIG).group(1)))
MAX_HEADER = int(re.search(r"'header-max-length':\s*\[\s*\d+\s*,\s*'always'\s*,\s*(\d+)", CONFIG).group(1))
MAX_BODY_LINE = 100                     # commitlint config-conventional: body/footer-max-line-length
HEADER = re.compile(r"^(?P<type>[a-z]+)(\((?P<scope>[a-z0-9._-]+)\))?: (?P<subject>.+)$")
FORBIDDEN = re.compile(r"\b(drafts?|wip|todo|private|personal)\b", re.IGNORECASE)
ASSISTED = re.compile(r"^Assisted-by: (?P<tool>[^:\s]+):(?P<model>\S.*)$")


def problems(message: str) -> list[str]:
    lines = message.rstrip("\n").split("\n")
    lines = [ln for ln in lines if not ln.startswith("#")]
    out = []
    m = HEADER.match(lines[0])
    if not m:
        return [f"header is not '<type>(<scope>): <summary>': {lines[0]!r}"]
    if m["type"] not in TYPES:
        out.append(f"type {m['type']!r} is not one of {sorted(TYPES)}")
    if m["subject"] != m["subject"].lower():
        out.append("summary must be lowercase")
    if m["subject"].endswith("."):
        out.append("summary must not end with a full stop")
    if len(lines[0]) > MAX_HEADER:
        out.append(f"header is {len(lines[0])} characters (max {MAX_HEADER})")
    if len(lines) > 1 and lines[1] != "":
        out.append("second line must be blank")
    long = [ln for ln in lines[1:] if len(ln) > MAX_BODY_LINE]
    if long:
        out.append(f"{len(long)} body line(s) over {MAX_BODY_LINE} characters")
    trailers = [ASSISTED.match(ln) for ln in lines if ln.startswith("Assisted-by:")]
    if not trailers:
        out.append("missing 'Assisted-by: <tool>:<model>' trailer")
    for t in trailers:
        if t is None:
            out.append("malformed Assisted-by trailer (want 'Assisted-by: <tool>:<model>')")
        elif t["model"].strip().lower() in ("unknown", "unspecified", ""):
            out.append(f"Assisted-by for {t['tool']} must name the model")
    bad = FORBIDDEN.findall(message)
    if bad:
        out.append(f"words not allowed in commit messages: {sorted({w.lower() for w in bad})}")
    return out


def messages(rev_range: str):
    shas = subprocess.check_output(["git", "rev-list", rev_range], cwd=ROOT, text=True).split()
    for sha in reversed(shas):
        yield sha[:7], subprocess.check_output(["git", "log", "-1", "--format=%B", sha], cwd=ROOT, text=True)


def main(argv: list[str]) -> int:
    if argv[:1] == ["--file"]:
        items = [("message", Path(argv[1]).read_text(encoding="utf-8"))]
    else:
        items = list(messages(argv[0] if argv else "origin/main..HEAD"))
    failed = 0
    for name, msg in items:
        for p in problems(msg):
            failed += 1
            print(f"PROBLEM {name}: {p}  [{msg.splitlines()[0]}]")
    print(f"checked {len(items)} commit message(s): {'OK' if not failed else 'problems found'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
