# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/make_review_package.py."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from make_review_package import bundle_refs


def _git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


def test_bundle_clone_has_tags_and_origin_main(tmp_path):
    """A bundle of HEAD alone gave clones no tags and no origin/main, so check_all.py failed offline."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.name", "t")
    _git(repo, "config", "user.email", "t@example.org")
    _git(repo, "config", "core.hooksPath", "/dev/null")
    (repo / "a.txt").write_text("a\n", encoding="utf-8")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-q", "-m", "docs: add a")
    _git(repo, "tag", "-a", "v0.1.0", "-m", "v0.1.0")
    base = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "-b", "fixes")
    (repo / "b.txt").write_text("b\n", encoding="utf-8")
    _git(repo, "add", "b.txt")
    _git(repo, "commit", "-q", "-m", "docs: add b")
    head = _git(repo, "rev-parse", "HEAD")

    assert bundle_refs(repo) == ["HEAD", "--tags", "main"]
    bundle = tmp_path / "repository.bundle"
    _git(repo, "bundle", "create", "-q", str(bundle), *bundle_refs(repo))
    subprocess.run(["git", "clone", "-q", str(bundle), str(tmp_path / "snapshot")], check=True, capture_output=True)
    snap = tmp_path / "snapshot"
    assert _git(snap, "rev-parse", "HEAD") == head
    assert _git(snap, "rev-parse", "origin/main") == base
    assert _git(snap, "tag") == "v0.1.0"
    assert _git(snap, "rev-list", "origin/main..HEAD") == head


def test_bundle_refs_without_main(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "trunk")
    assert bundle_refs(repo) == ["HEAD", "--tags"]
