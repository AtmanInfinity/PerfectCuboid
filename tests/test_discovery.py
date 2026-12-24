"""Tests for ARD, Registry, OKF v0.3, W3C PROV/SHACL, RO-Crate 1.1, CodeMeta, SBOM, and Data Package."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_discovery as bd
import check_semantics as cs
import frictionless
import pyshacl
import rdflib
import yaml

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
    assert len(ard["entries"]) >= 12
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
    assert "urn:air:atmaninfinity.github.io:perfectcuboid/codemeta:metadata" in seen
    assert "urn:air:atmaninfinity.github.io:perfectcuboid/sbom:sbom" in seen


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
    for key in ("prov_graph", "ro_crate", "codemeta", "sbom"):
        assert _sha256(ROOT / surface["discovery"][key]["path"]) == surface["discovery"][key]["sha256"]

    for tool in surface["cli_tools"]:
        assert _sha256(ROOT / tool["path"]) == tool["sha256"]
    for schema in surface["schemas"]:
        assert _sha256(ROOT / schema["path"]) == schema["sha256"]
    for doc in surface["governance"]:
        assert _sha256(ROOT / doc["path"]) == doc["sha256"]


def test_codemeta_and_cyclonedx_sbom():
    cff = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    cm = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
    assert cm["@context"] == "https://doi.org/10.5063/schema/codemeta-2.0"
    assert cm["name"] == cff["title"]
    assert cm["codeRepository"] == cff["repository-code"]
    assert cm["license"] == f"https://spdx.org/licenses/{cff['license']}"
    assert "MSC:11D25" in cm["keywords"]

    sbom = json.loads((ROOT / "site/sbom.cdx.json").read_text(encoding="utf-8"))
    assert sbom["bomFormat"] == "CycloneDX"
    assert sbom["specVersion"] == "1.5"
    refs = {c["bom-ref"] for c in sbom["components"]}
    assert {"runtime:pari-gp", "runtime:lean4", "lean:mathlib4", "vendor:simon/ell.gp"} <= refs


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
    assert root_ds["author"]["@id"] == "#org-atmaninfinity"
    assert root_ds["publisher"]["@id"] == "#org-atmaninfinity"
    licenses = {x["@id"] for x in root_ds["license"]}
    assert licenses == {"https://spdx.org/licenses/Apache-2.0", "https://creativecommons.org/licenses/by/4.0/",
                        "https://creativecommons.org/publicdomain/zero/1.0/",
                        "https://creativecommons.org/licenses/by-sa/4.0/"}
    assert all(lic in by_id for lic in licenses - {"https://spdx.org/licenses/Apache-2.0"})
    lmfdb = by_id["data/census/magma_validation_lmfdb.csv"]
    assert lmfdb["license"]["@id"] == "https://creativecommons.org/licenses/by-sa/4.0/"
    assert by_id["data/census/covering_m101_150.csv"]["license"]["@id"] == "https://creativecommons.org/publicdomain/zero/1.0/"
    assert len(root_ds["about"]) == 4

    for part in root_ds["hasPart"]:
        entity = by_id[part["@id"]]
        assert "sha256" in entity
        assert _sha256(ROOT / part["@id"]) == entity["sha256"]
    assert "lean/lakefile.toml" in by_id
    assert "codemeta.json" in by_id
    assert "site/sbom.cdx.json" in by_id

    actions = [n for n in crate["@graph"] if n.get("@type") == "CreateAction"]
    assert len(actions) >= 3
    for act in actions:
        for ref_key in ("instrument", "object", "result"):
            val = act.get(ref_key)
            if val is None:
                continue
            refs = val if isinstance(val, list) else [val]
            for ref in refs:
                assert ref["@id"] in by_id


def test_formal_semantic_validators_pass_and_reject_invalid_prov():
    assert cs.check_all(ROOT) == []

    # Verify SHACL rejects a PROV graph with an invalid SHA-256 digest and wrong relation target
    bad_prov = json.loads((ROOT / "site/provenance/prov.jsonld").read_text(encoding="utf-8"))
    bad_prov["@graph"].append(
        {
            "@id": "pc:file/invalid",
            "@type": "prov:Entity",
            "rdfs:label": "invalid",
            "pc:sha256": "not-a-valid-hex-digest",
            "prov:wasGeneratedBy": "pc:file/invalid",
        }
    )
    data_graph = rdflib.Graph().parse(data=json.dumps(bad_prov), format="json-ld")
    shapes_graph = rdflib.Graph().parse(str(ROOT / "schemas/prov-shapes.ttl"), format="turtle")
    conforms, _, _ = pyshacl.validate(
        data_graph, shacl_graph=shapes_graph, ont_graph=shapes_graph, inference="rdfs"
    )
    assert not conforms


def test_datapackage_enforces_primary_and_foreign_keys(tmp_path: Path):
    dp = json.loads((ROOT / "data/datapackage.json").read_text(encoding="utf-8"))
    tables = [r for r in dp["resources"] if r.get("format") == "csv"]
    assert tables and all(r.get("type") == "table" for r in tables)
    for res in dp["resources"]:
        if res.get("format") != "csv":          # JSON and JSON-lines files: no table schema
            assert res.get("type") == "file" and res["format"] in ("json", "jsonl"), res["name"]
            continue
        assert res["schema"].get("primaryKey"), f"{res['name']} missing primaryKey"
        assert res.get("dialect", {}).get("csv", {}).get("delimiter") == ","

    # Construct a minimal 2-table package copying covering_m101_150 + covering_lcert_m101_150 schemas
    # and verify Frictionless catches both a duplicate primary key and an orphaned foreign key.
    parent = next(r for r in dp["resources"] if r["name"] == "lcert_jobs_covering_r018")
    child = next(r for r in dp["resources"] if r["name"] == "covering_lcert_m101_150")
    (tmp_path / "jobs.csv").write_text("m,n,curve\n101,4,e_tr\n101,4,e_tr\n", encoding="utf-8")
    (tmp_path / "lcert.csv").write_text(
        "m,n,curve,conductor,terms,S,tail_bound,round_bound,certified\n"
        "149,2,e_tr,1000,10,1.0,0.001,1e-9,True\n",
        encoding="utf-8",
    )
    mini_dp = {
        "name": "test-pkg",
        "resources": [
            {
                "name": "lcert_jobs_covering_r018",
                "type": "table",
                "path": "jobs.csv",
                "format": "csv",
                "dialect": parent["dialect"],
                "schema": {
                    "fields": parent["schema"]["fields"],
                    "primaryKey": parent["schema"]["primaryKey"],
                },
            },
            {
                "name": "covering_lcert_m101_150",
                "type": "table",
                "path": "lcert.csv",
                "format": "csv",
                "dialect": child["dialect"],
                "schema": child["schema"],
            },
        ],
    }
    mini_path = tmp_path / "datapackage.json"
    mini_path.write_text(json.dumps(mini_dp), encoding="utf-8")
    report = frictionless.validate(str(mini_path))
    assert not report.valid
    error_types = {e.type for t in report.tasks for e in t.errors}
    assert "primary-key" in error_types
    assert "foreign-key" in error_types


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
