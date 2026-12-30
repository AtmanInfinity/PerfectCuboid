# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Watch a generator CSV and automatically run covering_qc_proved.py on newly unlocked fibers.

Closes the operational gaps discovered during long Magma 4-descent runs:
- Validates covering_qc primes satisfy p == 3 (mod 8) up front (rejects 13, 17, etc.).
- Tracks generator counts per (m, n) so a fiber is automatically re-tested when it gains a new generator.
- Clears stale out.csv / out.csv.log.jsonl before re-testing so prior error rows do not mask newly unlocked families.
- Skips fibers already closed in auto_closures.csv or any --exclude-csv.
- Writes an atomic health.json heartbeat with magma_log_age_s and magma_stalled detection.
"""
from __future__ import annotations

import argparse
import csv
import fcntl
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PRIMES = (11, 19, 43)
DEFAULT_FAMILIES = ("X_pm", "X_puv", "X_muv")
DEFAULT_STALL_S = 480.0


def validate_primes(primes: tuple[int, ...]) -> None:
    """Reject any prime that cannot be used by covering_qc (requires p == 3 mod 8)."""
    bad = [p for p in primes if p < 3 or p % 8 != 3]
    if bad:
        raise ValueError(
            f"covering_qc requires primes p == 3 (mod 8) (e.g. 11, 19, 43, 59, 67); got {bad}"
        )


def count_generators(gens_csv: Path, *, min_m: int = 101) -> dict[tuple[int, int], int]:
    """Count non-empty generator rows per (m, n) for m >= min_m."""
    counts: Counter[tuple[int, int]] = Counter()
    if not gens_csv.is_file():
        return {}
    with gens_csv.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("m") and r.get("n") and (r.get("x") or "").strip():
                m, n = int(r["m"]), int(r["n"])
                if m >= min_m:
                    counts[(m, n)] += 1
    return dict(sorted(counts.items()))


def load_excluded_fibers(paths: tuple[Path, ...]) -> set[tuple[int, int]]:
    """Load (m, n) fibers already excluded with final_surv == 0 (when present) in CSV files."""
    excluded: set[tuple[int, int]] = set()
    for p in paths:
        if not p.is_file():
            continue
        with p.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if (
                    r.get("m")
                    and r.get("n")
                    and r.get("excluded", "True") == "True"
                    and str(r.get("final_surv", "0")).strip() in ("", "0")
                ):
                    excluded.add((int(r["m"]), int(r["n"])))
    return excluded


def load_seen(seen_path: Path) -> set[str]:
    if not seen_path.is_file():
        return set()
    return {line.strip() for line in seen_path.read_text(encoding="utf-8").splitlines() if line.strip()}


def append_seen(seen_path: Path, key: str) -> None:
    seen_path.parent.mkdir(parents=True, exist_ok=True)
    with seen_path.open("a", encoding="utf-8") as f:
        f.write(f"{key}\n")


def covering_csv_for(m: int, repo_root: Path = ROOT) -> Path:
    if m <= 100:
        name = "covering_m2_100.csv"
    elif m <= 150:
        name = "covering_m101_150.csv"
    elif m <= 250:
        name = "covering_m151_250.csv"
    else:
        name = "covering_m251_300.csv"
    return repo_root / "data" / "census" / name


def write_health(
    health_path: Path,
    *,
    magma_log: Path | None,
    stall_s: float,
    auto_closed_count: int,
    tested_count: int,
    last_event: str,
    seen_count: int = 0,
    excluded_count: int = 0,
    runner_errors: int = 0,
    now: float | None = None,
    paused_since_mtime_s: float = 0.0,
    host_pause_count: int = 0,
    total_frozen_s: float = 0.0,
) -> dict[str, Any]:
    """Atomically write health.json with Magma log age, active (freeze-adjusted) age, and stall flag."""
    ts = time.time() if now is None else now
    magma_age: float | None = None
    magma_active_age: float | None = None
    magma_stalled = False
    if magma_log is not None and magma_log.is_file():
        magma_age = round(max(0.0, ts - magma_log.stat().st_mtime), 1)
        magma_active_age = round(max(0.0, magma_age - max(0.0, paused_since_mtime_s)), 1)
        magma_stalled = magma_active_age > stall_s
    payload: dict[str, Any] = {
        "ts": round(ts, 1),
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts)),
        "magma_log_age_s": magma_age,
        "magma_log_active_age_s": magma_active_age,
        "magma_stall_threshold_s": stall_s,
        "magma_stalled": magma_stalled,
        "host_pause_count": host_pause_count,
        "total_frozen_s": round(total_frozen_s, 1),
        "auto_closed_count": auto_closed_count,
        "seen_count": seen_count,
        "excluded_count": excluded_count,
        "runner_errors": runner_errors,
        "tested_count": tested_count,
        "last_event": last_event,
    }
    health_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = health_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, health_path)
    return payload


def _prepare_job_dir(job_dir: Path, m: int, n: int, primes: tuple[int, ...], ell_max: int) -> tuple[Path, Path, Path]:
    """Create open.csv and cand.csv, clearing any stale out.csv/log/runner.log from fewer generators."""
    job_dir.mkdir(parents=True, exist_ok=True)
    open_csv = job_dir / "open.csv"
    cand_csv = job_dir / "cand.csv"
    out_csv = job_dir / "out.csv"
    log_jsonl = job_dir / "out.csv.log.jsonl"
    runner_log = job_dir / "runner.log"
    for stale in (out_csv, log_jsonl, runner_log):
        if stale.exists():
            stale.unlink()
    with open_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["m", "n"])
        w.writerow([m, n])
    with cand_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["m", "n", "family", "p", "prec", "terms", "sat_B", "effort", "sieve_primes", "excluded"])
        for fam in DEFAULT_FAMILIES:
            for p in primes:
                w.writerow([m, n, fam, p, 14, 18, 500, 1, ell_max, ""])
    return open_csv, cand_csv, out_csv


def _append_closure(auto_closures: Path, out_csv: Path, row: dict[str, str]) -> bool:
    """Append a closure row under an exclusive flock, aligned to any existing header and deduped on (m, n)."""
    auto_closures.parent.mkdir(parents=True, exist_ok=True)
    lock_path = auto_closures.with_suffix(auto_closures.suffix + ".lock")
    target = (int(row["m"]), int(row["n"]))
    with lock_path.open("a+", encoding="utf-8") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            existing_keys: set[tuple[int, int]] = set()
            fieldnames: list[str] | None = None
            if auto_closures.is_file() and auto_closures.stat().st_size > 0:
                with auto_closures.open(newline="", encoding="utf-8") as cur:
                    rdr = csv.DictReader(cur)
                    fieldnames = list(rdr.fieldnames or [])
                    for r in rdr:
                        if r.get("m") and r.get("n"):
                            existing_keys.add((int(r["m"]), int(r["n"])))
            if target in existing_keys:
                return False
            write_hdr = not fieldnames
            if write_hdr:
                with out_csv.open(newline="", encoding="utf-8") as src:
                    fieldnames = list(csv.DictReader(src).fieldnames or list(row.keys()))
            with auto_closures.open("a", newline="", encoding="utf-8") as dst:
                w = csv.DictWriter(dst, fieldnames=fieldnames, extrasaction="ignore")
                if write_hdr:
                    w.writeheader()
                w.writerow(row)
            return True
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def run_pass(
    *,
    gens_csv: Path,
    work_dir: Path,
    auto_closures: Path,
    seen_path: Path,
    health_path: Path,
    magma_log: Path | None = None,
    exclude_csvs: tuple[Path, ...] = (),
    min_m: int = 101,
    primes: tuple[int, ...] = DEFAULT_PRIMES,
    ell_max: int = 100000,
    processes: int = 4,
    deadline: int = 45,
    stall_s: float = DEFAULT_STALL_S,
    runner=None,
    paused_since_mtime_s: float = 0.0,
    host_pause_count: int = 0,
    total_frozen_s: float = 0.0,
) -> dict[str, Any]:
    """Run one scan over gens_csv, testing any fiber whose generator count increased."""
    validate_primes(primes)
    seen = load_seen(seen_path)
    excluded = load_excluded_fibers((auto_closures, *exclude_csvs))
    counts = count_generators(gens_csv, min_m=min_m)
    tested = 0
    closed = 0
    runner_errors = 0
    last_event = "idle"

    for (m, n), cnt in counts.items():
        key = f"{m},{n}:{cnt}"
        if key in seen:
            continue
        if (m, n) in excluded:
            append_seen(seen_path, key)
            seen.add(key)
            continue

        job_dir = work_dir / f"{m}_{n}"
        open_csv, cand_csv, out_csv = _prepare_job_dir(job_dir, m, n, primes, ell_max)
        cov_csv = covering_csv_for(m)
        cmd = [
            sys.executable,
            str(ROOT / "src" / "covering_qc_proved.py"),
            "--covering", str(cov_csv),
            "--open", str(open_csv),
            "--out", str(out_csv),
            "--candidates", "--no-compare",
            "--ell-max", str(ell_max),
            "--processes", str(processes),
            "--deadline", str(deadline),
            "--fail-fast", "999",
            "--generators", str(gens_csv),
            str(cand_csv),
        ]
        env = dict(os.environ)
        env["PYTHONPATH"] = str(ROOT / "src")
        rc = 0
        if runner is None:
            with (job_dir / "runner.log").open("w", encoding="utf-8") as rlog:
                proc = subprocess.run(cmd, cwd=str(ROOT), env=env, stdout=rlog, stderr=subprocess.STDOUT, check=False)
                rc = proc.returncode
        else:
            runner(m, n, cnt, cmd, out_csv)

        tested += 1
        if rc != 0:
            runner_errors += 1
        hit_row: dict[str, str] | None = None
        if out_csv.is_file():
            with out_csv.open(newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if r.get("excluded") == "True" and str(r.get("final_surv", "")).strip() == "0":
                        hit_row = r
                        break
        if hit_row is not None:
            _append_closure(auto_closures, out_csv, hit_row)
            excluded.add((m, n))
            closed += 1
            last_event = f"closed ({m},{n}) {hit_row.get('family')} p={hit_row.get('p')}"
            print(f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}] AUTO-CLOSED ({m},{n}): {hit_row}", flush=True)
            append_seen(seen_path, key)
            seen.add(key)
        elif rc != 0 and not out_csv.is_file():
            # Crash before writing any result row: do NOT poison seen.txt so it retries cleanly.
            last_event = f"crash ({m},{n}) gens={cnt} rc={rc}"
            print(f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}] auto-crash ({m},{n}) gens={cnt} rc={rc} (will retry)", flush=True)
        else:
            rc_note = f" rc={rc}" if rc != 0 else ""
            last_event = f"open ({m},{n}) gens={cnt}{rc_note}"
            print(f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}] auto-open ({m},{n}) gens={cnt}{rc_note}", flush=True)
            append_seen(seen_path, key)
            seen.add(key)

    health = write_health(
        health_path,
        magma_log=magma_log,
        stall_s=stall_s,
        auto_closed_count=len(load_excluded_fibers((auto_closures,))),
        seen_count=len(seen),
        excluded_count=len(excluded),
        runner_errors=runner_errors,
        tested_count=tested,
        last_event=last_event,
        paused_since_mtime_s=paused_since_mtime_s,
        host_pause_count=host_pause_count,
        total_frozen_s=total_frozen_s,
    )
    return {"tested": tested, "closed": closed, "health": health}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gens", required=True, help="Path to generator CSV being appended by Magma")
    ap.add_argument("--work-dir", required=True, help="Directory for per-fiber scratch job dirs")
    ap.add_argument("--auto-closures", required=True, help="CSV where auto-closures are appended")
    ap.add_argument("--seen", required=True, help="Text file recording tested (m,n):count keys")
    ap.add_argument("--health", required=True, help="Path to atomic health.json heartbeat")
    ap.add_argument("--magma-log", default=None, help="Optional magma_log.jsonl for stall detection")
    ap.add_argument("--host-pauses", default=None, help="Optional JSONL ledger for detected host pauses")
    ap.add_argument("--exclude-csv", action="append", default=[], help="Already-closed CSV(s) to skip")
    ap.add_argument("--min-m", type=int, default=101)
    ap.add_argument("--primes", default="11,19,43", help="Comma-separated primes p==3 mod 8")
    ap.add_argument("--ell-max", type=int, default=100000)
    ap.add_argument("--processes", type=int, default=4)
    ap.add_argument("--deadline", type=int, default=45)
    ap.add_argument("--stall-s", type=float, default=DEFAULT_STALL_S)
    ap.add_argument("--interval-s", type=float, default=30.0)
    ap.add_argument("--once", action="store_true", help="Run a single scan pass and exit")
    args = ap.parse_args(argv)

    primes = tuple(int(p.strip()) for p in args.primes.split(",") if p.strip())
    validate_primes(primes)
    exclude_csvs = tuple(Path(p) for p in args.exclude_csv)
    magma_log = Path(args.magma_log) if args.magma_log else None
    health_path = Path(args.health)
    pauses_path = Path(args.host_pauses) if args.host_pauses else health_path.with_name("host_pauses.jsonl")

    host_pause_count = 0
    total_frozen_s = 0.0
    paused_since_mtime_s = 0.0
    last_magma_mtime: float | None = None
    while True:
        if magma_log is not None and magma_log.is_file():
            cur_mtime = magma_log.stat().st_mtime
            if last_magma_mtime is None or cur_mtime > last_magma_mtime:
                last_magma_mtime = cur_mtime
                paused_since_mtime_s = 0.0
        res = run_pass(
            gens_csv=Path(args.gens),
            work_dir=Path(args.work_dir),
            auto_closures=Path(args.auto_closures),
            seen_path=Path(args.seen),
            health_path=health_path,
            magma_log=magma_log,
            exclude_csvs=exclude_csvs,
            min_m=args.min_m,
            primes=primes,
            ell_max=args.ell_max,
            processes=args.processes,
            deadline=args.deadline,
            stall_s=args.stall_s,
            paused_since_mtime_s=paused_since_mtime_s,
            host_pause_count=host_pause_count,
            total_frozen_s=total_frozen_s,
        )
        if res["health"]["magma_stalled"]:
            print(
                f"[{res['health']['utc']}] WARNING: magma_log active-idle for "
                f"{res['health']['magma_log_active_age_s']}s (raw {res['health']['magma_log_age_s']}s, > {args.stall_s}s)",
                flush=True,
            )
        if args.once:
            print(json.dumps(res, indent=2))
            return 0
        t_sleep0 = time.time()
        time.sleep(args.interval_s)
        t_sleep1 = time.time()
        slept_s = t_sleep1 - t_sleep0
        gap_s = slept_s - args.interval_s
        if gap_s > max(args.interval_s * 2.0, 60.0):
            host_pause_count += 1
            total_frozen_s += gap_s
            paused_since_mtime_s += gap_s
            raw_age = (
                round(max(0.0, t_sleep1 - magma_log.stat().st_mtime), 1)
                if (magma_log is not None and magma_log.is_file())
                else None
            )
            utc_str = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t_sleep1))
            rec = {
                "pause_index": host_pause_count,
                "utc": utc_str,
                "ts_before": round(t_sleep0, 1),
                "ts_after": round(t_sleep1, 1),
                "sleep_s": args.interval_s,
                "slept_s": round(slept_s, 1),
                "frozen_s": round(gap_s, 1),
                "magma_log_age_raw_s": raw_age,
            }
            pauses_path.parent.mkdir(parents=True, exist_ok=True)
            with pauses_path.open("a", encoding="utf-8") as pf:
                pf.write(json.dumps(rec) + "\n")
            print(
                f"[{utc_str}] HOST-PAUSE #{host_pause_count}: sleep({args.interval_s}s) took {slept_s:.1f}s "
                f"(container frozen ~{gap_s:.1f}s; recorded to {pauses_path.name})",
                flush=True,
            )


if __name__ == "__main__":
    raise SystemExit(main())
