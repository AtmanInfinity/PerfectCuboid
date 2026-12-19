"""Tests for ARD, Integration Surface Registry, OKF v0.3, W3C PROV-JSONLD, and RO-Crate 1.1."""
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
    assert len(ard["entries"]) >= 10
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
    assert "urn:air:atmaninfinity.github.io:perfectcuboid/w3c-prov:provenance" in seen
    assert "urn:air:atmaninfinity.github.io:perfectcuboid/ro-crate:crate" in seen


def test_integration_surface_registry_fair_and_a2a_deferral():
    surface = json.loads((ROOT / "site/integration-surface.json").read_text(encoding="utf-8"))
    ledger = json.loads((ROOT / "results/ledger.json").read_text(encoding="utf-8"))
    datapackage = json.loads((ROOT / "data/datapackage.json").read_text(encoding="utf-8"))

    assert surface["ledger_summary"]["total_results"] == len(ledger["results"])
    assert surface["ledger_summary"]["sha256"] == _sha256(ROOT / "results/ledger.json")
    assert surface["datasets"]["count"] == len(datapackage["resources"])
    assert surface["datasets"]["datapackage_sha256"] == _sha256(ROOT / "data/datapackage.json")
    assert surface["review_protocol"]["a2a_runtime"]["status"] == "deferred"
    assert set(surface["fair_profile"]["msc2020_codes"]) >= {"11D25", "11G05", "11Y50", "68V20"}
    assert _sha256(ROOT / surface["discovery"]["prov_graph"]["path"]) == surface["discovery"]["prov_graph"]["sha256"]
    assert _sha256(ROOT / surface["discovery"]["ro_crate"]["path"]) == surface["discovery"]["ro_crate"]["sha256"]

    for tool in surface["cli_tools"]:
        assert _sha256(ROOT / tool["path"]) == tool["sha256"]
    for schema in surface["schemas"]:
        assert _sha256(ROOT / schema["path"]) == schema["sha256"]
    for doc in surface["governance"]:
        assert _sha256(ROOT / doc["path"]) == doc["sha256"]


def test_w3c_prov_graph_completeness_and_digests():
    prov = json.loads((ROOT / "site/provenance/prov.jsonld").read_text(encoding="utf-8"))
    ledger = json.loads((ROOT / "results/ledger.json").read_text(encoding="utf-8"))
    assert prov["@context"]["prov"] == "http://www.w3.org/ns/prov#"
    by_id = {n["@id"]: n for n in prov["@graph"]}

    for r in ledger["results"]:
        node = by_id[f"pc:result/{r['id']}"]
        assert node["@type"] == "prov:Entity"
        assert node["pc:status"] == r["status"]
        assert node["prov:wasGeneratedBy"] in by_id
        for agent_id in node["prov:wasAttributedTo"]:
            assert by_id[agent_id]["@type"] == "prov:SoftwareAgent"

    # Every file entity carrying pc:sha256 matches the file on disk
    file_nodes = [n for n in prov["@graph"] if n["@id"].startswith("pc:file/")]
    assert len(file_nodes) >= 20
    for fnode in file_nodes:
        rel = fnode["@id"].removeprefix("pc:file/")
        if "pc:sha256" in fnode:
            assert _sha256(ROOT / rel) == fnode["pc:sha256"]


def test_ro_crate_11_conformance_and_digests():
    crate = json.loads((ROOT / "site/ro-crate-metadata.json").read_text(encoding="utf-8"))
    assert crate["@context"] == "https://w3id.org/ro/crate/1.1/context"
    by_id = {n["@id"]: n for n in crate["@graph"]}

    desc = by_id["ro-crate-metadata.json"]
    assert desc["@type"] == "CreativeWork"
    assert desc["conformsTo"]["@id"] == "https://w3id.org/ro/crate/1.1"
    assert desc["about"]["@id"] == "./"

    root_ds = by_id["./"]
    assert root_ds["@type"] == "Dataset"
    assert len(root_ds["license"]) == 2
    assert len(root_ds["about"]) == 4

    for part in root_ds["hasPart"]:
        entity = by_id[part["@id"]]
        assert "sha256" in entity
        assert _sha256(ROOT / part["@id"]) == entity["sha256"]

    actions = [n for n in crate["@graph"] if n.get("@type") == "CreateAction"]
    assert len(actions) >= 3
    for act in actions:
        for ref_list_key in ("instrument", "object", "result"):
            for ref in act.get(ref_list_key, []):
                assert ref["@id"] in by_id


def test_okf_v03_bundle_conformance_and_local_links():
    okf_root = ROOT / "site/okf"
    index_fm, _ = bd._parse_md_frontmatter((okf_root / "index.md").read_text(encoding="utf-8"))
    assert index_fm["okf_version"] == "0.3"
    assert index_fm["license"] == "CC-BY-4.0"

    bundle = json.loads((okf_root / "bundle.json").read_text(encoding="utf-8"))
    assert bundle["okf_version"] == "0.3"
    assert bundle["index_sha256"] == _sha256(okf_root / "index.md")
    assert len(bundle["concepts"]) >= 9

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


def test_validate_generated_rejects_domain_and_dangling_refs():
    files = bd._build_all(ROOT)

    ard = json.loads(files["site/.well-known/ard.json"].decode("utf-8"))
    ard["entries"][0]["trustManifest"]["identity"] = "https://evil.example.org/"
    files_bad_ard = dict(files)
    files_bad_ard["site/.well-known/ard.json"] = json.dumps(ard).encode()
    assert any("domain mismatch" in p for p in bd.validate_generated(ROOT, files_bad_ard))

    prov = json.loads(files["site/provenance/prov.jsonld"].decode("utf-8"))
    prov["@graph"].append({"@id": "pc:entity/bad", "@type": "prov:Entity", "prov:wasGeneratedBy": "pc:activity/missing"})
    files_bad_prov = dict(files)
    files_bad_prov["site/provenance/prov.jsonld"] = json.dumps(prov).encode()
    assert any("dangling prov:wasGeneratedBy" in p for p in bd.validate_generated(ROOT, files_bad_prov))

    crate = json.loads(files["site/ro-crate-metadata.json"].decode("utf-8"))
    crate["@graph"][1]["hasPart"].append({"@id": "nonexistent/file.csv"})
    files_bad_crate = dict(files)
    files_bad_crate["site/ro-crate-metadata.json"] = json.dumps(crate).encode()
    assert any("dangling hasPart" in p for p in bd.validate_generated(ROOT, files_bad_crate))
