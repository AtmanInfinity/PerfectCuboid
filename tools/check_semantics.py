"""Formal semantic and metadata validation for RO-Crate 1.1, W3C PROV-O SHACL, CodeMeta 2.0, and CycloneDX 1.5 SBOM.

Run from the repository root:
    python3 tools/check_semantics.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pyshacl
import rdflib
from rocrate_validator import services as roc_services
from rocrate_validator.models import Severity

ROOT = Path(__file__).resolve().parent.parent


def check_ro_crate(root: Path = ROOT) -> list[str]:
    """Validate site/ro-crate-metadata.json with rocrate-validator at RECOMMENDED severity."""
    problems: list[str] = []
    settings = roc_services.ValidationSettings(
        rocrate_uri=str(root / "site"),
        profile_identifier="ro-crate-1.1",
        requirement_severity=Severity.RECOMMENDED,
        metadata_only=True,
    )
    result = roc_services.validate(settings)
    if not result.passed():
        for issue in result.get_issues():
            problems.append(f"ro-crate-1.1 [{issue.severity.name}]: {issue.message}")
    return problems


def check_prov_shacl(root: Path = ROOT) -> list[str]:
    """Validate site/provenance/prov.jsonld against W3C PROV-O SHACL shapes in schemas/prov-shapes.ttl."""
    problems: list[str] = []
    prov_path = root / "site/provenance/prov.jsonld"
    shapes_path = root / "schemas/prov-shapes.ttl"

    data_graph = rdflib.Graph().parse(str(prov_path), format="json-ld")
    if len(data_graph) == 0:
        return ["prov-shacl: parsed RDF graph is empty"]

    shapes_graph = rdflib.Graph().parse(str(shapes_path), format="turtle")
    conforms, _, results_text = pyshacl.validate(
        data_graph,
        shacl_graph=shapes_graph,
        ont_graph=shapes_graph,
        inference="rdfs",
    )
    if not conforms:
        problems.append(f"prov-shacl: SHACL validation failed:\n{results_text.strip()}")
    return problems


def check_codemeta(root: Path = ROOT) -> list[str]:
    """Validate codemeta.json conforms to CodeMeta 2.0 required fields."""
    problems: list[str] = []
    cm_path = root / "codemeta.json"
    if not cm_path.is_file():
        return ["codemeta.json: file missing"]
    cm = json.loads(cm_path.read_text(encoding="utf-8"))
    if cm.get("@context") != "https://doi.org/10.5063/schema/codemeta-2.0":
        problems.append("codemeta.json: @context must be CodeMeta 2.0")
    if cm.get("@type") != "SoftwareSourceCode":
        problems.append("codemeta.json: @type must be SoftwareSourceCode")
    for req in ("name", "description", "author", "license", "codeRepository", "programmingLanguage"):
        if not cm.get(req):
            problems.append(f"codemeta.json: missing required field '{req}'")
    return problems


def check_sbom(root: Path = ROOT) -> list[str]:
    """Validate site/sbom.cdx.json CycloneDX 1.5 structure and vendored file SHA-256 digests."""
    problems: list[str] = []
    sbom_path = root / "site/sbom.cdx.json"
    if not sbom_path.is_file():
        return ["site/sbom.cdx.json: file missing"]
    sbom = json.loads(sbom_path.read_text(encoding="utf-8"))
    if sbom.get("bomFormat") != "CycloneDX" or sbom.get("specVersion") != "1.5":
        problems.append("site/sbom.cdx.json: must declare bomFormat='CycloneDX' and specVersion='1.5'")
    components = sbom.get("components", [])
    if not components:
        problems.append("site/sbom.cdx.json: components list is empty")
    comp_refs = {c.get("bom-ref") for c in components if c.get("bom-ref")}
    for comp in components:
        for prop in comp.get("properties", []):
            if prop.get("name") == "pc:repositoryPath":
                rel = prop["value"]
                fpath = root / rel
                if not fpath.is_file():
                    problems.append(f"site/sbom.cdx.json: referenced file missing: {rel}")
                    continue
                actual = hashlib.sha256(fpath.read_bytes()).hexdigest()
                hashes = {h["alg"]: h["content"] for h in comp.get("hashes", [])}
                if hashes.get("SHA-256") != actual:
                    problems.append(f"site/sbom.cdx.json: SHA-256 mismatch for {rel}")
    for dep in sbom.get("dependencies", []):
        for target in dep.get("dependsOn", []):
            if target not in comp_refs:
                problems.append(f"site/sbom.cdx.json: dangling dependency ref {target}")
    return problems


def check_all(root: Path = ROOT) -> list[str]:
    problems: list[str] = []
    problems.extend(check_ro_crate(root))
    problems.extend(check_prov_shacl(root))
    problems.extend(check_codemeta(root))
    problems.extend(check_sbom(root))
    return problems


def main() -> int:
    problems = check_all(ROOT)
    for p in problems:
        print("PROBLEM:", p)
    if problems:
        print(f"semantic validation: {len(problems)} problem(s)")
        return 1
    print("semantic validation (RO-Crate 1.1, W3C PROV-O SHACL, CodeMeta 2.0, CycloneDX 1.5): OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
