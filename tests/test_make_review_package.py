# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/make_review_package.py."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from make_review_package import attach, bundle_refs, pinned_versions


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


def test_bundle_refs_detached_clone_keeps_origin_main(tmp_path):
    """A clone with origin/main but no local main (a detached checkout) bundles origin/main."""
    src = tmp_path / "src"
    src.mkdir()
    _git(src, "init", "-q", "-b", "main")
    _git(src, "config", "user.name", "t")
    _git(src, "config", "user.email", "t@example.org")
    _git(src, "config", "core.hooksPath", "/dev/null")
    (src / "a.txt").write_text("a\n", encoding="utf-8")
    _git(src, "add", "a.txt")
    _git(src, "commit", "-q", "-m", "docs: add a")
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", str(src), str(clone)], check=True, capture_output=True)
    _git(clone, "checkout", "-q", "--detach")
    _git(clone, "branch", "-q", "-D", "main")
    assert bundle_refs(clone) == ["HEAD", "--tags", "refs/remotes/origin/main"]


def test_bundle_refs_without_main(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "trunk")
    assert bundle_refs(repo) == ["HEAD", "--tags"]


def test_bundle_refs_detached_with_origin_main(tmp_path):
    origin = tmp_path / "origin"
    origin.mkdir()
    _git(origin, "init", "-q", "-b", "main")
    _git(origin, "config", "user.name", "t")
    _git(origin, "config", "user.email", "t@example.org")
    _git(origin, "config", "core.hooksPath", "/dev/null")
    (origin / "a.txt").write_text("a\n", encoding="utf-8")
    _git(origin, "add", "a.txt")
    _git(origin, "commit", "-q", "-m", "docs: add a")
    base = _git(origin, "rev-parse", "HEAD")

    detached = tmp_path / "detached"
    subprocess.run(["git", "clone", "-q", str(origin), str(detached)], check=True, capture_output=True)
    _git(detached, "checkout", "-q", "--detach", "HEAD")
    _git(detached, "branch", "-D", "main")
    assert bundle_refs(detached) == ["HEAD", "--tags", "refs/remotes/origin/main"]
    bundle = tmp_path / "detached.bundle"
    _git(detached, "bundle", "create", "-q", str(bundle), *bundle_refs(detached))
    heads = _git(detached, "bundle", "list-heads", str(bundle))
    assert f"{base} refs/remotes/origin/main" in heads


def test_prompt_names_every_pinned_version():
    """The review prompt gave no versions for the Python packages, so reviewers could run others."""
    pins = pinned_versions(ROOT)
    md = (ROOT / "docs/conventions/reviews.md").read_text(encoding="utf-8")
    prompt = re.search(r"## The prompt.*?```\n(.*?)```", md, re.DOTALL).group(1)
    for key, value in pins.items():
        assert key in prompt
        prompt = prompt.replace(key, value)
    assert pins["<pari>"] == "2.19.1" and pins["<python>"] == "3.13"
    assert pins["<lean>"] == (ROOT / "lean/lean-toolchain").read_text(encoding="utf-8").strip().split(":v")[-1]
    for line in (ROOT / "tools/requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            assert line.replace("==", " ") in prompt
    leftover = set(re.findall(r"<[^>]+>", prompt)) - {"<url>", "<sha>", "<YYYY-MM-DD>", "<HHMM>", "<zone>",
                                                       "<your product>"}
    assert not leftover


def test_attach_copies_files_and_never_replaces_package_files(tmp_path):
    out = tmp_path / "package"
    out.mkdir()
    (out / "PROMPT.txt").write_text("prompt\n", encoding="utf-8")
    patch = tmp_path / "all-fixes.mbox"
    patch.write_text("From 0 Mon Sep 17 00:00:00 2001\n", encoding="utf-8")
    attach(out, [patch])
    assert (out / "all-fixes.mbox").read_bytes() == patch.read_bytes()
    clash = tmp_path / "PROMPT.txt"
    clash.write_text("other\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        attach(out, [clash])
    assert (out / "PROMPT.txt").read_text(encoding="utf-8") == "prompt\n"
    with pytest.raises(SystemExit):
        attach(out, [patch])


def test_patch_check_in_prompt_points_to_existing_rule_files():
    md = (ROOT / "docs/conventions/reviews.md").read_text(encoding="utf-8")
    prompt = re.search(r"## The prompt.*?```\n(.*?)```", md, re.DOTALL).group(1)
    section = prompt[prompt.index("If the package holds a patch"):prompt.index("Cite every source")]
    named = re.findall(r"docs/conventions/([a-z-]+\.md)", section)
    named += re.findall(r"(?<![/\w])([a-z]+\.md)(?=[;,:])", section)
    assert {"layout.md", "reports.md", "writing.md", "commits.md", "code.md", "releases.md"} <= set(named)
    for name in set(named):
        assert (ROOT / "docs/conventions" / name).is_file(), name
    assert "reuse lint" in section and "tools/check_all.py" in section
