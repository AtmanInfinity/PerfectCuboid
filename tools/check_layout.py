"""Check the repository layout (docs/conventions/layout.md).

Fails if the root contains anything not on the allowlist, or if a tracked file or folder
name breaks the naming rules. Run from the repository root:

    python3 tools/check_layout.py
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOT_FILES = {
    "README.md",
    "AGENTS.md",
    "LICENSE",
    "CITATION.cff",
    ".zenodo.json",
    ".gitignore",
    ".editorconfig",
    "codemeta.json",
    "REUSE.toml",
    "CHANGELOG.md",
}
ROOT_DIRS = {
    ".github",
    "LICENSES",
    "data",
    "docs",
    "lean",
    "reports",
    "results",
    "schemas",
    "site",
    "src",
    "tests",
    "tools",
}
NAME_OK = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
# Names required by tools or kept exactly as an outside contributor supplied them.
NAME_EXEMPT = {
    "README.md",
    "AGENTS.md",
    "LICENSE",
    "LICENSES",
    "CITATION.cff",
    "REUSE.toml",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "PULL_REQUEST_TEMPLATE.md",
    "ISSUE_TEMPLATE",
    "__init__.py",
}


def name_ok(parts: list[str], part: str) -> bool:
    if part in NAME_EXEMPT or part.startswith("."):
        return True
    if parts[0] == "LICENSES" and len(parts) == 2 and part.endswith(".txt"):  # REUSE 3.3 SPDX filenames
        return True
    if (parts[:2] == ["reports", "reviews"] and len(parts) > 3) or \
            (parts[:2] == ["src", "vendor"] and len(parts) > 3):  # outside work, kept as supplied
        return True
    if parts[0] == "lean" and part[:1].isupper():  # Lean modules use UpperCamelCase
        return True
    if parts[0] == "site" and part.startswith("_"):  # Jekyll folders and files
        return True
    return bool(NAME_OK.match(part))


def main() -> int:
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True,
                             check=True).stdout.split()
    problems = []
    for path in tracked:
        parts = path.split("/")
        top = parts[0]
        if (len(parts) == 1 and top not in ROOT_FILES) or (len(parts) > 1 and top not in ROOT_DIRS):
            problems.append(f"not allowed in the root: {top}")
        bad = next((p for p in parts if not name_ok(parts, p)), None)
        if bad:
            problems.append(f"name breaks the naming rules: {path}")
    for p in sorted(set(problems)):
        print("PROBLEM:", p)
    print(f"checked {len(tracked)} files: {'OK' if not problems else 'problems found'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
