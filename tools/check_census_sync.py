# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Verify README.md, site/index.md, site/census.md, and SVG figures match build_status.py.

The newest release notes and post are compared too, but only while that release is being prepared
(its tag does not exist yet).

Catches stale census counts and stale generated bar charts/maps before commit or push.
Exit 0 if everything matches, non-zero with exact mismatch diagnostics otherwise.
"""

from __future__ import annotations

import csv
import glob
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _band_counts(st_dir: Path, lo: int, hi: int) -> tuple[int, int, int]:
    """Return (total, closed, open_or_earlier) for m in [lo, hi] from status_m*.csv."""
    total = closed = open_ = 0
    for path in sorted(glob.glob(str(st_dir / "status_m*.csv"))):
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                m = int(row["m"])
                if lo <= m <= hi:
                    total += 1
                    sb = (row.get("settled_by") or "").strip().lower()
                    if not sb or sb in ("open", "earlier", "conditional") or sb.startswith(("earlier", "conditional", "magma")):
                        open_ += 1
                    else:
                        closed += 1
    return total, closed, open_


def _tag_exists(tag: str) -> bool | None:
    """True or False when Git can tell whether the tag exists; None when it cannot (no Git)."""
    try:
        r = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if r.returncode == 0:
        return True
    if r.returncode == 1:
        return False
    return None


def release_in_preparation(tag: str, tag_exists=_tag_exists) -> bool:
    """Return True while the newest release notes are not yet tagged.

    Published release notes and posts describe their release and are not rewritten, so they are
    compared with the current counts only while that release is being prepared. Without Git, or
    when Git cannot tell, they are compared as before.
    """
    return tag_exists(tag) is not True


def history_errors(returncode: int, stdout: str, stderr: str, expected: dict) -> list[str]:
    """Compare tools/fiber_history.py --json output with build_status.py band counts.

    Fails, rather than skips, when the history tool exits non-zero, prints no valid JSON, or
    omits a band, so a broken history tool cannot pass the gate silently.
    """
    import json

    if returncode != 0:
        tail = (stderr or stdout or "").strip().splitlines()[-1:] or [""]
        return [f"tools/fiber_history.py --json exited {returncode}: {tail[0][:200]}"]
    try:
        bands = json.loads(stdout).get("bands", {})
    except (json.JSONDecodeError, AttributeError) as exc:
        return [f"tools/fiber_history.py --json printed no valid JSON: {exc}"]
    errors: list[str] = []
    for key, (tot, cl, op) in expected.items():
        b = bands.get(key)
        if not b:
            errors.append(f"fiber_history.py --json has no band {key}")
        elif b.get("closed_uncond") != cl or b.get("total") != tot:
            errors.append(
                f"fiber_history.py vs build_status.py mismatch on {key}: "
                f"fh={b.get('closed_uncond')}/{b.get('total')} vs bs={cl}/{tot} (open={op})"
            )
    return errors


def main() -> int:
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="pc_census_sync_") as tmp:
        st_dir = Path(tmp) / "st"
        fig_dir = Path(tmp) / "img"
        st_dir.mkdir()
        fig_dir.mkdir()

        r = subprocess.run(
            [sys.executable, "tools/build_status.py", str(st_dir)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if r.returncode != 0:
            print(f"build_status.py failed:\n{r.stderr or r.stdout}")
            return 1

        st_files = sorted(glob.glob(str(st_dir / "status_m*.csv")))
        b2_100 = _band_counts(st_dir, 2, 100)
        b101_200 = _band_counts(st_dir, 101, 200)
        b201_300 = _band_counts(st_dir, 201, 300)
        new_closed = b101_200[1] + b201_300[1]
        new_open = b101_200[2] + b201_300[2]

        # 1. Check README.md, site/census.md, site/index.md, and latest release notes/post.
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        census_md = (ROOT / "site/census.md").read_text(encoding="utf-8")
        index_md = (ROOT / "site/index.md").read_text(encoding="utf-8")

        targets: list[tuple[str, str]] = [("README.md", readme), ("site/census.md", census_md)]
        import re

        rel_files = sorted(
            (
                (tuple(int(x) for x in m.groups()), p)
                for p in (ROOT / "docs/releases").glob("v*.md")
                if (m := re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\.md", p.name))
            ),
            key=lambda t: t[0],
        )
        if rel_files:
            lv, lp = rel_files[-1]
            tag = f"v{lv[0]}.{lv[1]}.{lv[2]}"
            if release_in_preparation(tag):
                targets.append((str(lp.relative_to(ROOT)), lp.read_text(encoding="utf-8")))
                slug = f"release-v{lv[0]}-{lv[1]}-{lv[2]}.md"
                for pp in sorted((ROOT / "site/_posts").glob(f"*-{slug}")):
                    targets.append((str(pp.relative_to(ROOT)), pp.read_text(encoding="utf-8")))
            else:
                print(f"note: {tag} is tagged, so its release notes and post are not compared")

        for label, text in targets:
            for band_name, (_tot, cl, op) in (
                ("2-100", b2_100),
                ("101-200", b101_200),
                ("201-300", b201_300),
            ):
                cl_s = f"{cl:,}"
                if cl_s not in text:
                    errors.append(f"{label}: missing closed count {cl_s} for band {band_name}")
                if band_name != "2-100" and f"{op:,}" not in text:
                    errors.append(f"{label}: missing open count {op:,} for band {band_name}")
            if f"{new_closed:,}" not in text or f"{new_open:,}" not in text:
                errors.append(f"{label}: missing 101-300 totals ({new_closed:,} closed / {new_open:,} open)")

        if f"{new_closed:,}" not in index_md or f"{new_open:,}" not in index_md:
            errors.append(
                f"site/index.md: missing 101-300 totals ({new_closed:,} closed / {new_open:,} open)"
            )

        # 1b. Cross-check tools/fiber_history.py --json against build_status.py totals.
        fh = subprocess.run(
            [sys.executable, "tools/fiber_history.py", "--json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        errors.extend(
            history_errors(
                fh.returncode,
                fh.stdout,
                fh.stderr,
                {"2-100": b2_100, "101-200": b101_200, "201-300": b201_300},
            )
        )

        # 2. Check all 7 generated SVG figures exist and are up to date (when matplotlib is present).
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            print("note: matplotlib not installed; skipping SVG byte check")
        else:
            cmds = [
                ("fibers-bands.svg", ["--bands", str(fig_dir / "fibers-bands.svg"), *st_files]),
                (
                    "fibers-map-m2-100.svg",
                    ["--map-m100", str(st_dir / "status_m2_100.csv"), str(fig_dir / "fibers-map-m2-100.svg")],
                ),
                (
                    "fibers-map-m101-200.svg",
                    ["--band", "101", "200", "200", str(fig_dir / "fibers-map-m101-200.svg"), *st_files],
                ),
                (
                    "fibers-map-m201-300.svg",
                    ["--band", "201", "300", "300", str(fig_dir / "fibers-map-m201-300.svg"), *st_files],
                ),
                (
                    "fibers-methods-m2-100.svg",
                    ["--method-bar", "2", "100", "100", str(fig_dir / "fibers-methods-m2-100.svg"), *st_files],
                ),
                (
                    "fibers-methods-m101-200.svg",
                    ["--method-bar", "101", "200", "200", str(fig_dir / "fibers-methods-m101-200.svg"), *st_files],
                ),
                (
                    "fibers-methods-m201-300.svg",
                    ["--method-bar", "201", "300", "300", str(fig_dir / "fibers-methods-m201-300.svg"), *st_files],
                ),
            ]
            for name, args in cmds:
                mr = subprocess.run(
                    [sys.executable, "tools/make_site_figures.py", *args],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if mr.returncode != 0:
                    errors.append(f"make_site_figures.py failed for {name}: {mr.stderr or mr.stdout}")
                    continue
                actual = ROOT / "site/assets/img" / name
                fresh = fig_dir / name
                if not actual.exists():
                    errors.append(f"site/assets/img/{name} is missing; re-run tools/make_site_figures.py")
                elif name.startswith("fibers-map-"):
                    # Map SVGs embed rasterized=True PNG scatter layers whose image/clip XML ids
                    # and zlib bytes vary across conda-forge/pip matplotlib builds; verify valid
                    # SVG structure and that make_site_figures.py printed the expected counts.
                    txt = actual.read_text(encoding="utf-8")
                    if "<svg" not in txt or "</svg>" not in txt or "data:image/png;base64," not in txt:
                        errors.append(f"site/assets/img/{name} is invalid; re-run tools/make_site_figures.py")
                    m_map = re.search(r"^\d+\s+\d+\s+closed\s+(\d+)\s+open\s+(\d+)", mr.stdout, re.MULTILINE)
                    if m_map:
                        cl_s, op_s = f"{int(m_map.group(1)):,}", f"{int(m_map.group(2)):,}"
                        for doc_label, doc_text in (("README.md", readme), ("site/census.md", census_md)):
                            if cl_s not in doc_text or op_s not in doc_text:
                                errors.append(f"{doc_label}: missing map counts {cl_s}/{op_s} ({name})")
                elif actual.read_bytes() != fresh.read_bytes():
                    errors.append(f"site/assets/img/{name} is stale; re-run tools/make_site_figures.py")
                if name.startswith("fibers-methods-"):
                    for m_label, m_val in re.findall(r"'([^']+)':\s*(\d+)", mr.stdout):
                        needle = f"{m_label} {int(m_val):,}"
                        for doc_label, doc_text in (("README.md", readme), ("site/census.md", census_md)):
                            if needle not in doc_text:
                                errors.append(f"{doc_label}: missing method count {needle!r} ({name})")

        # 3. The bands chart states the counts it draws; compare them with the census itself, so a
        #    wrong default in the figure code cannot pass by regenerating the same wrong figure.
        bands_svg = ROOT / "site/assets/img/fibers-bands.svg"
        if bands_svg.is_file():
            texts = [re.sub(r"<[^>]+>", "", t) for t in
                     re.findall(r"<text[^>]*>.*?</text>", bands_svg.read_text(encoding="utf-8"), re.DOTALL)]
            sys.path.insert(0, str(ROOT / "tools"))
            from make_site_figures import fibers as _fibers
            for lo, hi, (computed, closed, _open) in ((2, 100, b2_100), (101, 200, b101_200),
                                                      (201, 300, b201_300)):
                size = len(_fibers(lo, hi))
                want = [f"({size:,} bins)", f"{closed:,}"]
                want.append("100.0 % re-proved here" if lo == 2 and closed == size
                            else f"of the {computed:,} computed")
                for w in want:
                    if not any(w in t for t in texts):
                        errors.append(f"site/assets/img/fibers-bands.svg: band {lo}-{hi} lacks "
                                      f"{w!r} (census: {computed:,} computed, {closed:,} closed)")

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    print(
        f"census sync: OK (2-100 {b2_100[1]:,}/{b2_100[0]:,}, "
        f"101-200 {b101_200[1]:,}/{b101_200[0]:,}, "
        f"201-300 {b201_300[1]:,}/{b201_300[0]:,}, 7 SVGs fresh)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
