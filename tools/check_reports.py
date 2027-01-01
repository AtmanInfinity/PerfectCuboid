"""Validate cycle reports, literature reports, website posts, bibliography, and local links.

Enforces docs/conventions/reports.md and docs/conventions/writing.md:
- reports/cycles/: filenames match cycle-NN.md; cycle >= 12 requires front matter matching
  schemas/cycle-report.schema.json (validated whenever present on earlier cycles).
- reports/literature/: filenames match YYYY-MM-DD-<topic>.md (plus references.bib, search-log.md);
  reports dated >= 2026-12-19 require front matter matching schemas/literature-report.schema.json;
  every dated report must appear in search-log.md.
- site/_posts/: every post must match YYYY-MM-DD-<title>.md and schemas/post.schema.json.
- Single bibliography: only reports/literature/references.bib may exist; no duplicate keys; every
  [key] citation in reports/cycles/, reports/literature/, and docs/math/ must resolve there.
- Every other Markdown file outside reports/reviews/ (README, site pages and posts, docs, release
  notes): every [key] citation resolves, local links resolve, every image has alt text and every
  <figure> has a <figcaption> (docs/conventions/site.md).
- Bibliography entries: an article has author, title, journal and year; a DOI has the form 10.x/y;
  no DOI is entered twice.
- Every reports/reviews/*/review-response.json validates against
  schemas/review-response.schema.json, except responses filed before a field they lack was
  required (REVIEW_RESPONSE_EXEMPT, kept as received).
- Local Markdown links and lychee math-link traps ([2](\\mathbb{...})) in reports/ and docs/.

Run from the repository root:  python3 tools/check_reports.py
"""
from __future__ import annotations

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent.parent

CYCLE_FILE_RE = re.compile(r"^cycle-([0-9]{2,})\.md$")
LIT_FILE_RE = re.compile(r"^(20[0-9]{2}-[0-9]{2}-[0-9]{2})-[a-z0-9-]+\.md$")
POST_FILE_RE = re.compile(r"^(20[0-9]{2}-[0-9]{2}-[0-9]{2})-[a-z0-9-]+\.md$")
BIB_KEY_RE = re.compile(r"@\w+\{([^,\s]+),")
CITE_RE = re.compile(r"\[([a-z][a-z0-9]{2,}[0-9]{4}[a-z]?)(?:,[^\]]+)?\](?!\()")
LYCHEE_MATH_TRAP_RE = re.compile(r"\[[0-9a-zA-Z]+\]\(\\mathbb\{")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)

IMG_MD_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)")
IMG_HTML_RE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
FIGURE_RE = re.compile(r"<figure\b[^>]*>(.*?)</figure>", re.IGNORECASE | re.DOTALL)
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
COVERED_DIRS = ("reports/", "docs/math/", "docs/conventions/", "site/_posts/")
# Responses filed before a schema field they lack became required; kept as received.
REVIEW_RESPONSE_EXEMPT = {
    "reports/reviews/2026-12-17T2349-chatgpt-independent-review/review-response.json":
        "filed before the schema required `sources` (see that review's response.md)",
}

FRONT_MATTER_CYCLE_MIN = 12
FRONT_MATTER_LIT_MIN_DATE = "2026-12-19"


def _normalize_yaml_dates(obj):
    if isinstance(obj, datetime.date) and not isinstance(obj, datetime.datetime):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {k: _normalize_yaml_dates(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_normalize_yaml_dates(v) for v in obj]
    return obj


def parse_front_matter(text: str) -> tuple[dict | None, str]:
    """Return (front_matter_dict_or_None, body_text)."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        if text.endswith("\n---"):
            end = len(text) - 4
        else:
            raise ValueError("unclosed YAML front-matter block")
    raw = text[4:end]
    body = text[end + 5:]
    data = yaml.safe_load(raw)
    if not isinstance(data, dict):
        raise TypeError("YAML front matter must be a mapping")
    return _normalize_yaml_dates(data), body


def _git_commit_exists(root: Path, sha: str) -> bool:
    r = subprocess.run(
        ["git", "cat-file", "-e", f"{sha}^{{commit}}"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    if r.returncode != 0:
        return False
    # A commit left behind by a rewrite still exists locally but not in any clone: require it in HEAD's history.
    r = subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"], cwd=root, capture_output=True, check=False)
    return r.returncode == 0


def _validate_schema(data: dict, schema: dict, label: str, problems: list[str]) -> None:
    validator = jsonschema.Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        path = ".".join(str(p) for p in err.path)
        loc = f"{label} ({path})" if path else label
        problems.append(f"{loc}: {err.message}")


def _strip_fenced_code(text: str) -> str:
    return FENCE_RE.sub("", text)


def _check_citations(path: Path, rel: str, bib_keys: set[str], problems: list[str]) -> None:
    text = _strip_fenced_code(path.read_text(encoding="utf-8"))
    for key in sorted(set(CITE_RE.findall(text))):
        if key not in bib_keys:
            problems.append(f"{rel}: citation key [{key}] missing from reports/literature/references.bib")


def _check_markdown_links(root: Path, path: Path, rel: str, problems: list[str]) -> None:
    text = _strip_fenced_code(path.read_text(encoding="utf-8"))
    if LYCHEE_MATH_TRAP_RE.search(text):
        problems.append(
            f"{rel}: math pattern like [2](\\mathbb{{Q}}) triggers lychee link errors; "
            "write (\\mathbb{Q})[2] instead"
        )
    for target in MD_LINK_RE.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#", "file://", "{{")):
            continue
        if target.startswith("\\"):
            continue
        target_path = target.split("#", 1)[0]
        if not target_path:
            continue
        resolved = (root / target_path.lstrip("/")) if target_path.startswith("/") else (path.parent / target_path)
        if not resolved.exists() and not (resolved.suffix == ".html"
                                          and resolved.with_suffix(".md").exists()):  # Jekyll pages
            problems.append(f"{rel}: broken local link ({target})")


def _check_figures(path: Path, rel: str, problems: list[str]) -> None:
    text = _strip_fenced_code(path.read_text(encoding="utf-8"))
    for alt, target in IMG_MD_RE.findall(text):
        if not alt.strip():
            problems.append(f"{rel}: image {target} has no alt text")
    for tag in IMG_HTML_RE.findall(text):
        if not re.search(r'\balt="[^"]+"', tag):
            problems.append(f"{rel}: <img> without alt text: {tag[:60]}")
    for body in FIGURE_RE.findall(text):
        if "<figcaption" not in body.lower():
            problems.append(f"{rel}: <figure> without <figcaption>")


def _bib_entries(text: str) -> list[tuple[str, str, dict[str, str]]]:
    """(type, key, fields) for each entry, reading nested braces."""
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        depth, j = 1, m.end()
        while depth and j < len(text):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        body, fields, k = text[m.end():j - 1], {}, 0
        while (fm := re.compile(r"(\w+)\s*=\s*").search(body, k)):
            p = fm.end()
            if p < len(body) and body[p] == "{":
                d, q = 1, p + 1
                while d and q < len(body):
                    d += {"{": 1, "}": -1}.get(body[q], 0)
                    q += 1
                fields[fm.group(1).lower()] = body[p + 1:q - 1].strip()
            else:
                q = body.find(",", p)
                q = len(body) if q < 0 else q
                fields[fm.group(1).lower()] = body[p:q].strip().strip('"')
            k = q
        entries.append((m.group(1).lower(), m.group(2), fields))
    return entries


def _tracked_markdown(root: Path) -> list[Path]:
    try:
        out = subprocess.run(["git", "ls-files", "*.md"], cwd=root, capture_output=True, text=True,
                             check=True).stdout.split()
        return [root / p for p in out]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return sorted(p for p in root.rglob("*.md") if ".git" not in p.parts)


def check_repository(root: Path = ROOT, check_git_commits: bool = True) -> list[str]:
    problems: list[str] = []

    cycle_schema = json.loads((root / "schemas/cycle-report.schema.json").read_text(encoding="utf-8"))
    lit_schema = json.loads((root / "schemas/literature-report.schema.json").read_text(encoding="utf-8"))
    post_schema = json.loads((root / "schemas/post.schema.json").read_text(encoding="utf-8"))

    ledger_ids: set[str] = set()
    ledger_path = root / "results/ledger.json"
    if ledger_path.is_file():
        ledger_data = json.loads(ledger_path.read_text(encoding="utf-8"))
        ledger_ids = {r["id"] for r in ledger_data.get("results", [])}

    # 1. Single bibliography and unique keys
    bib_files = sorted(
        p.relative_to(root).as_posix()
        for p in root.rglob("*.bib")
        if ".git" not in p.parts and ".lake" not in p.parts
    )
    for bf in bib_files:
        if bf != "reports/literature/references.bib":
            problems.append(f"stray bibliography file outside single references.bib: {bf}")

    bib_path = root / "reports/literature/references.bib"
    if not bib_path.is_file():
        problems.append("missing reports/literature/references.bib")
        bib_keys: set[str] = set()
    else:
        raw_keys = BIB_KEY_RE.findall(bib_path.read_text(encoding="utf-8"))
        for dup in sorted({k for k in raw_keys if raw_keys.count(k) > 1}):
            problems.append(f"reports/literature/references.bib: duplicate key '{dup}'")
        bib_keys = set(raw_keys)

    # 2. Cycle reports (reports/cycles/)
    cycles_dir = root / "reports/cycles"
    seen_cycles: dict[int, str] = {}
    if cycles_dir.is_dir():
        for p in sorted(cycles_dir.iterdir()):
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            m = CYCLE_FILE_RE.match(p.name)
            if not m:
                problems.append(f"{rel}: cycle report must be named cycle-NN.md (not date-prefixed)")
                continue
            num = int(m.group(1))
            if num in seen_cycles:
                problems.append(f"{rel}: duplicate cycle number {num} (already in {seen_cycles[num]})")
            seen_cycles[num] = rel
            text = p.read_text(encoding="utf-8")
            try:
                fm, _ = parse_front_matter(text)
            except (ValueError, TypeError, yaml.YAMLError) as exc:
                problems.append(f"{rel}: invalid front matter: {exc}")
                fm = None
            if fm is None:
                if num >= FRONT_MATTER_CYCLE_MIN:
                    problems.append(
                        f"{rel}: missing YAML front matter required for cycle >= {FRONT_MATTER_CYCLE_MIN}"
                    )
            else:
                _validate_schema(fm, cycle_schema, rel, problems)
                if fm.get("cycle") != num:
                    problems.append(f"{rel}: front matter cycle={fm.get('cycle')} does not match filename ({num})")
                sha = fm.get("baseline_commit")
                if check_git_commits and isinstance(sha, str) and not _git_commit_exists(root, sha):
                    problems.append(f"{rel}: baseline_commit '{sha}' not found in git history")
                for lid in fm.get("ledger_ids", []):
                    if ledger_ids and lid not in ledger_ids:
                        problems.append(f"{rel}: unknown ledger_id '{lid}'")
            _check_citations(p, rel, bib_keys, problems)
            _check_markdown_links(root, p, rel, problems)

    # 3. Literature reports (reports/literature/)
    lit_dir = root / "reports/literature"
    search_log_path = lit_dir / "search-log.md"
    search_log_text = search_log_path.read_text(encoding="utf-8") if search_log_path.is_file() else ""
    if not search_log_path.is_file():
        problems.append("missing reports/literature/search-log.md")
    if lit_dir.is_dir():
        for p in sorted(lit_dir.iterdir()):
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            if p.name in ("references.bib", "search-log.md"):
                if p.name == "search-log.md":
                    _check_markdown_links(root, p, rel, problems)
                continue
            m = LIT_FILE_RE.match(p.name)
            if not m:
                problems.append(f"{rel}: literature report must be named YYYY-MM-DD-<topic>.md")
                continue
            file_date = m.group(1)
            if p.name not in search_log_text:
                problems.append(f"{rel}: not logged by filename in reports/literature/search-log.md")
            text = p.read_text(encoding="utf-8")
            try:
                fm, _ = parse_front_matter(text)
            except (ValueError, TypeError, yaml.YAMLError) as exc:
                problems.append(f"{rel}: invalid front matter: {exc}")
                fm = None
            if fm is None:
                if file_date >= FRONT_MATTER_LIT_MIN_DATE:
                    problems.append(
                        f"{rel}: missing YAML front matter required for literature reports >= {FRONT_MATTER_LIT_MIN_DATE}"
                    )
            else:
                _validate_schema(fm, lit_schema, rel, problems)
                if fm.get("date") != file_date:
                    problems.append(f"{rel}: front matter date={fm.get('date')} does not match filename ({file_date})")
                sha = fm.get("baseline_commit")
                if check_git_commits and isinstance(sha, str) and not _git_commit_exists(root, sha):
                    problems.append(f"{rel}: baseline_commit '{sha}' not found in git history")
                for lid in fm.get("ledger_ids", []):
                    if ledger_ids and lid not in ledger_ids:
                        problems.append(f"{rel}: unknown ledger_id '{lid}'")
            _check_citations(p, rel, bib_keys, problems)
            _check_markdown_links(root, p, rel, problems)

    # 4. Website posts (site/_posts/)
    posts_dir = root / "site/_posts"
    if posts_dir.is_dir():
        for p in sorted(posts_dir.glob("*.md")):
            rel = p.relative_to(root).as_posix()
            if not POST_FILE_RE.match(p.name):
                problems.append(f"{rel}: post must be named YYYY-MM-DD-<short-title>.md")
                continue
            try:
                fm, _ = parse_front_matter(p.read_text(encoding="utf-8"))
            except ValueError as exc:
                problems.append(f"{rel}: invalid front matter: {exc}")
                continue
            if fm is None:
                problems.append(f"{rel}: missing YAML front matter required by schemas/post.schema.json")
            else:
                _validate_schema(fm, post_schema, rel, problems)

    # 5. Math notes citations & local links (docs/math/ and docs/conventions/)
    for folder in ("docs/math", "docs/conventions"):
        d = root / folder
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.md")):
            rel = p.relative_to(root).as_posix()
            if folder == "docs/math":
                _check_citations(p, rel, bib_keys, problems)
            _check_markdown_links(root, p, rel, problems)

    # 6. Every other Markdown file: citations, local links, figures
    for p in _tracked_markdown(root):
        rel = p.relative_to(root).as_posix()
        if rel.startswith("reports/reviews/") or not p.is_file():
            continue
        _check_figures(p, rel, problems)
        if not rel.startswith(COVERED_DIRS):
            _check_citations(p, rel, bib_keys, problems)
            _check_markdown_links(root, p, rel, problems)

    # 7. Bibliography entry structure
    bib_path = root / "reports/literature/references.bib"
    if bib_path.is_file():
        seen_doi: dict[str, str] = {}
        for typ, key, fields in _bib_entries(bib_path.read_text(encoding="utf-8")):
            if typ == "article":
                for need in ("author", "title", "journal", "year"):
                    if need not in fields:
                        problems.append(f"references.bib: {key} ({typ}) has no {need}")
            elif "title" not in fields:
                problems.append(f"references.bib: {key} has no title")
            doi = fields.get("doi", "").lower()
            if doi:
                if not DOI_RE.match(doi):
                    problems.append(f"references.bib: {key} has a malformed DOI {doi}")
                if doi in seen_doi:
                    problems.append(f"references.bib: {key} repeats the DOI of {seen_doi[doi]}")
                seen_doi[doi] = key

    # 8. Review responses against their schema
    schema_path = root / "schemas/review-response.schema.json"
    if schema_path.is_file():
        response_schema = json.loads(schema_path.read_text(encoding="utf-8"))
        for p in sorted((root / "reports/reviews").glob("*/review-response.json")):
            rel = p.relative_to(root).as_posix()
            if rel in REVIEW_RESPONSE_EXEMPT:
                continue
            try:
                jsonschema.validate(json.loads(p.read_text(encoding="utf-8")), response_schema)
            except (jsonschema.ValidationError, json.JSONDecodeError) as exc:
                problems.append(f"{rel}: does not validate against review-response.schema.json "
                                f"({str(exc).splitlines()[0][:120]})")

    return problems


def main() -> int:
    problems = check_repository(ROOT)
    for p in problems:
        print("PROBLEM:", p)
    print(f"report and citation checks: {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
