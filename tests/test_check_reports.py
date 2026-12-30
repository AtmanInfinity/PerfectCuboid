"""Tests for tools/check_reports.py schema, naming, citation, and link enforcement."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_reports


def _make_minimal_repo(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "schemas", tmp_path / "schemas")
    (tmp_path / "results").mkdir()
    (tmp_path / "results/ledger.json").write_text(
        json.dumps({"results": [{"id": "R-001"}]}), encoding="utf-8"
    )
    (tmp_path / "reports/cycles").mkdir(parents=True)
    (tmp_path / "reports/literature").mkdir(parents=True)
    (tmp_path / "docs/math").mkdir(parents=True)
    (tmp_path / "site/_posts").mkdir(parents=True)
    (tmp_path / "reports/literature/references.bib").write_text(
        "@article{demo2026,\n  author = {Demo}, title = {Demo}, journal = {J}, year = {2026}\n}\n",
        encoding="utf-8",
    )
    (tmp_path / "reports/literature/search-log.md").write_text(
        "# Search log\n\n| Date | Object | Where | Outcome | Used in |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| 2026-12-19 | demo | arXiv | ok | 2026-12-19-demo-audit.md |\n",
        encoding="utf-8",
    )
    (tmp_path / "reports/literature/2026-12-19-demo-audit.md").write_text(
        "---\n"
        "kind: external-audit\n"
        "title: Demo audit report\n"
        "date: 2026-12-19\n"
        "baseline_commit: 4f31b26\n"
        "agents:\n"
        "  - Google Antigravity (Gemini Neon High)\n"
        "status: COMPUTATIONAL\n"
        "ledger_ids: []\n"
        "search_log_updated: true\n"
        "third_party_license_check: not-applicable\n"
        "---\n\n"
        "# Demo\n\nSee [demo2026].\n",
        encoding="utf-8",
    )
    (tmp_path / "reports/cycles/cycle-12.md").write_text(
        "---\n"
        "cycle: 12\n"
        "title: Demo cycle twelve\n"
        "date: 2026-12-19\n"
        "baseline_commit: 4f31b26\n"
        "agents:\n"
        "  - Google Antigravity (Gemini Neon High)\n"
        "status: COMPUTATIONAL\n"
        "ledger_ids:\n"
        "  - R-001\n"
        "open_fibers_m101_150: 128\n"
        "search_log_updated: true\n"
        "prior_cycles_checked: 11\n"
        "---\n\n"
        "# Cycle 12\n\nSee [demo2026].\n",
        encoding="utf-8",
    )
    return tmp_path


def test_real_repository_passes() -> None:
    problems = check_reports.check_repository(ROOT, check_git_commits=True)
    assert problems == [], f"Unexpected repo problems: {problems}"


def test_minimal_valid_fixture_passes(tmp_path: Path) -> None:
    repo = _make_minimal_repo(tmp_path)
    assert check_reports.check_repository(repo, check_git_commits=False) == []


def test_rejects_date_prefixed_cycle_report(tmp_path: Path) -> None:
    repo = _make_minimal_repo(tmp_path)
    (repo / "reports/cycles/2026-12-19-offrepo.md").write_text("# Wrong name\n", encoding="utf-8")
    problems = check_reports.check_repository(repo, check_git_commits=False)
    assert any("cycle-NN.md" in p for p in problems)


def test_rejects_missing_front_matter_on_new_cycle(tmp_path: Path) -> None:
    repo = _make_minimal_repo(tmp_path)
    (repo / "reports/cycles/cycle-13.md").write_text("# Cycle 13 without front matter\n", encoding="utf-8")
    problems = check_reports.check_repository(repo, check_git_commits=False)
    assert any("cycle-13.md" in p and "missing YAML front matter" in p for p in problems)


def test_rejects_stray_bib_and_dangling_citation(tmp_path: Path) -> None:
    repo = _make_minimal_repo(tmp_path)
    (repo / "reports/cycles/references-addition.bib").write_text("@misc{x2026, title={X}}\n", encoding="utf-8")
    (repo / "docs/math/note.md").write_text("See [ghost2026].\n", encoding="utf-8")
    problems = check_reports.check_repository(repo, check_git_commits=False)
    assert any("stray bibliography" in p for p in problems)
    assert any("ghost2026" in p for p in problems)


def test_rejects_unlogged_literature_report_and_lychee_trap(tmp_path: Path) -> None:
    repo = _make_minimal_repo(tmp_path)
    (repo / "reports/literature/2026-12-19-unlogged.md").write_text(
        "---\n"
        "kind: literature-review\n"
        "title: Unlogged report\n"
        "date: 2026-12-19\n"
        "baseline_commit: 4f31b26\n"
        "agents:\n"
        "  - Google Antigravity\n"
        "status: COMPUTATIONAL\n"
        "ledger_ids: []\n"
        "search_log_updated: false\n"
        "---\n\n"
        "Torsion $E[2](\\mathbb{Q})$.\n",
        encoding="utf-8",
    )
    problems = check_reports.check_repository(repo, check_git_commits=False)
    assert any("not logged by filename" in p for p in problems)
    assert any("lychee" in p for p in problems)


def test_readme_citation_image_alt_and_figure_caption_are_checked(tmp_path):
    repo = _make_minimal_repo(tmp_path)
    (repo / "README.md").write_text(
        "See [nokey2026].\n\n![](site/a.svg)\n\n<figure><img src=\"a.svg\" alt=\"x\"></figure>\n",
        encoding="utf-8")
    problems = check_reports.check_repository(repo, check_git_commits=False)
    assert any("README.md: citation key [nokey2026]" in p for p in problems)
    assert any("README.md: image site/a.svg has no alt text" in p for p in problems)
    assert any("README.md: <figure> without <figcaption>" in p for p in problems)


def test_bibliography_entry_structure_is_checked(tmp_path):
    repo = _make_minimal_repo(tmp_path)
    bib = repo / "reports/literature/references.bib"
    bib.write_text(bib.read_text(encoding="utf-8")
                   + "@article{bad2026,\n  title = {T}, year = {2026}, doi = {not-a-doi}\n}\n"
                   + "@misc{twin2026,\n  title = {T}, doi = {10.1000/x}\n}\n"
                   + "@misc{twin2027,\n  title = {T}, doi = {10.1000/X}\n}\n", encoding="utf-8")
    problems = check_reports.check_repository(repo, check_git_commits=False)
    assert any("bad2026 (article) has no author" in p for p in problems)
    assert any("bad2026 has a malformed DOI" in p for p in problems)
    assert any("twin2027 repeats the DOI of twin2026" in p for p in problems)


def test_review_response_must_validate(tmp_path):
    repo = _make_minimal_repo(tmp_path)
    folder = repo / "reports/reviews/2026-12-30T0000-demo-review"
    folder.mkdir(parents=True)
    (folder / "review-response.json").write_text(json.dumps({"reviewer": "x"}), encoding="utf-8")
    problems = check_reports.check_repository(repo, check_git_commits=False)
    assert any("review-response.json: does not validate" in p for p in problems)
