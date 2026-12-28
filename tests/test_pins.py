# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""The check tools are pinned once, in tools/requirements.txt, and CI installs exactly those."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = ROOT / "tools/requirements.txt"
WORKFLOW = (ROOT / ".github/workflows/checks.yml").read_text(encoding="utf-8")
REPRODUCE = (ROOT / "docs/reproduce.md").read_text(encoding="utf-8")


def _pins() -> dict[str, str]:
    pins = {}
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            assert re.fullmatch(r"[A-Za-z0-9._-]+==[0-9][0-9A-Za-z.]*", line), f"not an exact pin: {line}"
            name, ver = line.split("==")
            pins[name.lower()] = ver
    return pins


def test_every_requirement_is_an_exact_pin():
    assert {"cypari2", "pytest", "ruff", "jsonschema", "sympy"} <= set(_pins())


def test_workflow_installs_python_packages_only_from_the_pin_file():
    installs = re.findall(r"pip install[^\n]*", WORKFLOW)
    assert installs == ["pip install --no-input -r tools/requirements.txt"]
    conda = re.search(r"create-args: >-\s*\n\s*(.+)", WORKFLOW).group(1).split()
    assert conda == ["-c", "conda-forge", "python=3.13", "pip"]


def test_reproduce_table_matches_the_pins():
    pins = _pins()
    assert f"| cypari2 | {pins['cypari2']} " in REPRODUCE
    assert f"| matplotlib | {pins['matplotlib']} " in REPRODUCE
    assert f"| ruff, pytest | {pins['ruff']}, {pins['pytest']} " in REPRODUCE


def test_commit_and_link_checkers_are_pinned_to_exact_releases():
    assert re.search(r"uses: wagoid/commitlint-github-action@v\d+\.\d+\.\d+\n", WORKFLOW)
    action = re.search(r"uses: lycheeverse/lychee-action@(v\d+\.\d+\.\d+)\n", WORKFLOW)
    lychee = re.search(r"lycheeVersion: v(\d+\.\d+\.\d+)", WORKFLOW)
    assert action and lychee
    assert f"| lychee | {lychee.group(1)} (through `lycheeverse/lychee-action` {action.group(1)})" in REPRODUCE
    commitlint = re.search(r"wagoid/commitlint-github-action@(v\d+\.\d+\.\d+)", WORKFLOW).group(1)
    assert f"(in `wagoid/commitlint-github-action` {commitlint})" in REPRODUCE
