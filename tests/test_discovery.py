"""Tests for ARD manifest, Integration Surface Registry, and OKF v0.3 knowledge bundle."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_discovery as bd

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_discovery_surfaces_up_to_date_and_deterministic():
    assert bd.check_all(ROOT) == []
    first = bd._build_all(ROOT)
    second = bd._build_all(ROOT)
    assert first == second


def test_ard_manifest_conformance_and_digests():
    ard = json.loads((ROOT / "site/.well-known/ard.json").read_text(encoding="utf-8"))
    assert len(ard["entries"]) >= 8
    seen = set()
    for entry in ard["entries"]:
        ident = entry["identifier"]
        assert ident not in seen
        seen.add(ident)
        assert ident.startswith("urn:air:atmaninfinity.github.io:")
        assert len(ident.split(":")) in (4, 5)
        assert "url" in entry and "data" not in entry
        assert entry["trustManifest"]["identity"].startswith("https://atmaninfinity.github.io/")
        repo_path = entry["metadata"]["repositoryPath"]
        assert _sha256(ROOT / repo_path) == entry["metadata"]["sha256"]


def test_integration_surface_registry_and_a2a_deferral():
    surface = json.loads((ROOT / "site/integration-surface.json").read_text(encoding="utf-8"))
    ledger = json.loads((ROOT / "results/ledger.json").read_text(encoding="utf-8"))
    datapackage = json.loads((ROOT / "data/datapackage.json").read_text(encoding="utf-8"))

    assert surface["ledger_summary"]["total_results"] == len(ledger["results"])
    assert surface["ledger_summary"]["sha256"] == _sha256(ROOT / "results/ledger.json")
    assert surface["datasets"]["count"] == len(datapackage["resources"])
    assert surface["datasets"]["datapackage_sha256"] == _sha256(ROOT / "data/datapackage.json")
    assert surface["review_protocol"]["a2a_runtime"]["status"] == "deferred"

    for tool in surface["cli_tools"]:
        assert _sha256(ROOT / tool["path"]) == tool["sha256"]
    for schema in surface["schemas"]:
        assert _sha256(ROOT / schema["path"]) == schema["sha256"]
    for doc in surface["governance"]:
        assert _sha256(ROOT / doc["path"]) == doc["sha256"]


def test_okf_v03_bundle_conformance_and_local_links():
    okf_root = ROOT / "site/okf"
    index_fm, _ = bd._parse_md_frontmatter((okf_root / "index.md").read_text(encoding="utf-8"))
    assert index_fm["okf_version"] == "0.3"
    assert index_fm["license"] == "CC-BY-4.0"

    bundle = json.loads((okf_root / "bundle.json").read_text(encoding="utf-8"))
    assert bundle["okf_version"] == "0.3"
    assert bundle["index_sha256"] == _sha256(okf_root / "index.md")
    assert len(bundle["concepts"]) >= 8

    for concept in bundle["concepts"]:
        cpath = okf_root / concept["path"]
        assert cpath.exists()
        assert _sha256(cpath) == concept["sha256"]
        fm, _ = bd._parse_md_frontmatter(cpath.read_text(encoding="utf-8"))
        assert fm["type"] == concept["type"]
        gen_at = str(fm["generated"]["at"])
        for v in fm["verified"]:
            assert str(v["at"]) >= gen_at

    # Verify every relative Markdown link in site/okf/ resolves on disk (lychee --offline safe)
    for md_path in sorted(okf_root.rglob("*.md")):
        text = md_path.read_text(encoding="utf-8")
        for target in MD_LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            resolved = md_path.parent / target.split("#", 1)[0]
            assert resolved.exists(), f"Broken local link {target} in {md_path}"


def test_validate_generated_rejects_domain_mismatch():
    files = bd._build_all(ROOT)
    ard = json.loads(files["site/.well-known/ard.json"].decode("utf-8"))
    ard["entries"][0]["trustManifest"]["identity"] = "https://evil.example.org/"
    files["site/.well-known/ard.json"] = json.dumps(ard).encode("utf-8")
    problems = bd.validate_generated(ROOT, files)
    assert any("domain mismatch" in p for p in problems)
