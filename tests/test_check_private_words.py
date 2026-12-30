# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/check_private_words.py."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools/check_private_words.py"


def _run(words_file: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ, PC_PRIVATE_WORDS=str(words_file))
    return subprocess.run([sys.executable, str(TOOL)], cwd=ROOT, env=env, capture_output=True,
                          text=True, check=False)


def test_reports_location_but_never_the_word(tmp_path):
    words = tmp_path / "words.txt"
    words.write_text("KRAITCHIK\n", encoding="utf-8")  # a public name known to be in the repository
    r = _run(words)
    assert r.returncode == 1
    assert "PRIVATE WORD: " in r.stdout
    assert "kraitchik" not in r.stdout.lower()


def test_absent_word_passes_and_missing_list_is_skipped(tmp_path):
    words = tmp_path / "words.txt"
    words.write_text("".join(reversed("zq-yrotisoper-eht-ni-ton-qz")) + "\n", encoding="utf-8")
    assert _run(words).returncode == 0
    r = _run(tmp_path / "missing.txt")
    assert r.returncode == 0 and "skipped" in r.stdout
