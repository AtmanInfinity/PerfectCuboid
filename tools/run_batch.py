# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Unified unpinned batch launcher for ledger-pinned and unpinned pipeline scripts.

Provides uniform CLI parity (``--skip-tried``, ``--cheapest-first``, auto
``--processes`` scaled to CPU and RAM budget, ``--deadline``, ``--band``, and
``nice -n 5``) without modifying any ledger-pinned script checksums.

Example:
    python3 tools/run_batch.py covering_qc data/census/covering_qc_c30.csv \\
        --band 101-200 --deadline 30 --dry-run
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

METHOD_SCRIPTS: dict[str, list[str]] = {
    "t2_qc": [sys.executable, str(ROOT / "src" / "t2_qc_fast.py")],
    "cross_qc": [sys.executable, str(ROOT / "src" / "cross_qc.py")],
    "covering_qc": [sys.executable, str(ROOT / "src" / "covering_qc_proved.py")],
    "e3_descent": [sys.executable, str(ROOT / "src" / "e3_census.py")],
    "isogeny_rank": [sys.executable, str(ROOT / "src" / "isogeny_rank.py")],
}


def auto_processes(requested: int, memory_gb: float | None = None, per_worker_gb: float = 1.0) -> int:
    cpus = max(1, os.cpu_count() or 1)
    n = cpus if requested <= 0 else min(requested, cpus)
    if memory_gb is not None and memory_gb > 0:
        n = min(n, max(1, int(memory_gb // per_worker_gb)))
    return max(1, n)


def build_export_cmd(
    method: str,
    jobs_csv: Path,
    *,
    band: str | None = None,
    skip_tried: bool = True,
    cheapest_first: bool = True,
    metadata_rank: bool = False,
    only_status: str | None = None,
) -> list[str]:
    if metadata_rank:
        cmd = [
            sys.executable,
            str(ROOT / "tools" / "build_metadata_graph.py"),
            "--rank-open",
            method,
            "--write-csv",
            str(jobs_csv),
            "--quiet",
        ]
        if skip_tried:
            cmd.append("--skip-tried")
        if band:
            cmd.extend(["--band", band])
        return cmd
    cmd = [
        sys.executable,
        str(ROOT / "tools" / "fiber_history.py"),
        "--write-jobs",
        method,
        str(jobs_csv),
    ]
    if skip_tried:
        cmd.append("--skip-tried")
    if cheapest_first:
        cmd.append("--cheapest-first")
    if only_status:
        cmd.extend(["--only-status", only_status])
    if band:
        cmd.extend(["--band", band])
    return cmd


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Unified batch launcher using fiber_history.py.")
    ap.add_argument("method", choices=sorted(METHOD_SCRIPTS))
    ap.add_argument("out_csv", help="Output CSV path (resumable)")
    ap.add_argument("--jobs-csv", default=None, help="Override exported jobs CSV path")
    ap.add_argument("--band", default=None, help="Restrict to one band (e.g. 101-200)")
    ap.add_argument("--only-status", default=None, help="Keep only fibers with this method status")
    ap.add_argument("--no-skip-tried", action="store_true", help="Include already-tried open fibers")
    ap.add_argument("--no-cheapest-first", action="store_true", help="Preserve (m, n) order")
    ap.add_argument(
        "--metadata-rank",
        action="store_true",
        help="Rank open fibers by empirical expected closures/sec via build_metadata_graph.py",
    )
    ap.add_argument("--processes", type=int, default=0, help="Worker count (0 = auto)")
    ap.add_argument("--memory-gb", type=float, default=None, help="Optional RAM budget in GiB")
    ap.add_argument("--deadline", type=int, default=30, help="Per-job deadline in seconds")
    ap.add_argument("--nice", type=int, default=5, help="Process niceness (0 disables)")
    ap.add_argument("--dry-run", action="store_true", help="Export jobs and print command only")
    ap.add_argument("extra", nargs="*", help="Extra flags forwarded after --")
    args = ap.parse_args(argv)

    out_csv = Path(args.out_csv)
    jobs_csv = Path(args.jobs_csv) if args.jobs_csv else (ROOT / "data" / "census" / "jobs" / f"batch_{out_csv.name}")
    export_cmd = build_export_cmd(
        args.method,
        jobs_csv,
        band=args.band,
        skip_tried=not args.no_skip_tried,
        cheapest_first=not args.no_cheapest_first,
        metadata_rank=args.metadata_rank,
        only_status=args.only_status,
    )
    subprocess.run(export_cmd, cwd=ROOT, check=True)

    procs = auto_processes(args.processes, memory_gb=args.memory_gb)
    run_cmd: list[str] = []
    if args.nice > 0:
        run_cmd.extend(["nice", "-n", str(args.nice)])
    run_cmd.extend(METHOD_SCRIPTS[args.method])
    run_cmd.extend([str(jobs_csv), str(out_csv), "--processes", str(procs), "--deadline", str(args.deadline)])
    if args.extra:
        run_cmd.extend(args.extra)

    print("command:", " ".join(run_cmd))
    if args.dry_run:
        return 0
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src") + (f":{env['PYTHONPATH']}" if env.get("PYTHONPATH") else "")
    return subprocess.run(run_cmd, cwd=ROOT, env=env, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
