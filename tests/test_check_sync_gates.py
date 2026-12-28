# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/check_census_sync.py and tools/check_release_sync.py."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_check_release_sync_passes():
    r = subprocess.run(
        [sys.executable, "tools/check_release_sync.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert "release sync: OK" in r.stdout


def test_check_census_sync_passes():
    r = subprocess.run(
        [sys.executable, "tools/check_census_sync.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert "census sync: OK" in r.stdout


def test_check_release_sync_parses_all_workflows():
    import yaml

    wf_dir = ROOT / ".github/workflows"
    files = sorted(wf_dir.glob("*.yml"))
    assert len(files) >= 4
    for wf in files:
        data = yaml.safe_load(wf.read_text(encoding="utf-8"))
        assert isinstance(data, dict)


def test_check_all_count_matches_releases_md():
    import re

    src = (ROOT / "tools/check_all.py").read_text(encoding="utf-8")
    n_checks = len(re.findall(r'^\s+\("', src, re.MULTILINE))
    assert n_checks == 14
    rel_md = (ROOT / "docs/conventions/releases.md").read_text(encoding="utf-8")
    assert f"all {n_checks} checks pass" in rel_md



def _history_errors():
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        from check_census_sync import history_errors
    finally:
        sys.path.pop(0)
    return history_errors


def test_census_sync_fails_when_history_tool_fails():
    """A crashed or silent fiber_history.py must fail the gate, not skip the comparison."""
    history_errors = _history_errors()
    expected = {"2-100": (2040, 2039, 1)}
    assert history_errors(7, "", "boom", expected)
    assert history_errors(0, "", "", expected)
    assert history_errors(0, '{"bands": {}}', "", expected)
    ok = '{"bands": {"2-100": {"total": 2040, "closed_uncond": 2039}}}'
    assert history_errors(0, ok, "", expected) == []
    bad = '{"bands": {"2-100": {"total": 2040, "closed_uncond": 2038}}}'
    assert history_errors(0, bad, "", expected)


def test_release_notes_compared_only_while_release_is_prepared():
    """Tagged (published) release notes are not compared; untagged or unknown ones are."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        from check_census_sync import release_in_preparation
    finally:
        sys.path.pop(0)
    assert release_in_preparation("v1.2.3", tag_exists=lambda tag: True) is False
    assert release_in_preparation("v1.2.3", tag_exists=lambda tag: False) is True
    assert release_in_preparation("v1.2.3", tag_exists=lambda tag: None) is True
