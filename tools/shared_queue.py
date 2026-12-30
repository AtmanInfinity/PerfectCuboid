# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Shared (fiber, method) job queue with atomic claims, yield tracking, and a no-idle supervisor.

Replaces fixed per-session ranges with one ranked job list that every free core pulls from.
Uses file-locked atomic claims (so two cores/machines never take the same job), logs every
outcome to ``events.jsonl``, and dynamically demotes any method that produces zero closures
over ``--yield-window-s`` (default 7200 s = 2 h) so free cores automatically shift to methods
that are actively settling fibers.

Usage:
    # Build ranked shared queue for open fibers in 101-200 (default methods)
    python3 tools/shared_queue.py build --band 101-200 --state-dir /tmp/pc_shared_queue

    # Run the supervisor continuously on all available cores (auto-scaled)
    python3 tools/shared_queue.py run --state-dir /tmp/pc_shared_queue --workers 0 --deadline 90

    # Inspect live queue progress and per-method yield scorecard
    python3 tools/shared_queue.py status --state-dir /tmp/pc_shared_queue
"""
from __future__ import annotations

import argparse
import csv
import fcntl
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import time
import uuid
from collections import defaultdict
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

DEFAULT_METHODS = ("covering_qc", "h_qc", "gen_search")
DEFAULT_YIELD_WINDOW_S = 7200.0
DEFAULT_DEMOTE_FACTOR = 0.15


def _job_id(method: str, m: int, n: int, setting: str) -> str:
    raw = f"{method}|{m},{n}|{setting}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def _read_events(events_path: Path) -> list[dict[str, Any]]:
    if not events_path.is_file():
        return []
    out: list[dict[str, Any]] = []
    with open(events_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def _append_event(events_path: Path, event: dict[str, Any]) -> None:
    events_path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(event, sort_keys=True) + "\n"
    with open(events_path, "a", encoding="utf-8") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            f.write(line)
            f.flush()
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def compute_method_yield(
    events: list[dict[str, Any]],
    *,
    now: float | None = None,
    yield_window_s: float = DEFAULT_YIELD_WINDOW_S,
    demote_factor: float = DEFAULT_DEMOTE_FACTOR,
) -> dict[str, dict[str, Any]]:
    """Compute per-method hit rates and dynamic priority multipliers."""
    ts_now = time.time() if now is None else now
    stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "runs": 0,
            "closed": 0,
            "errors": 0,
            "timeouts": 0,
            "seconds": 0.0,
            "last_closed_ts": None,
            "first_ts": None,
        }
    )
    for ev in events:
        if ev.get("event") != "done":
            continue
        meth = str(ev.get("method", ""))
        st = stats[meth]
        ts = float(ev.get("ts", ts_now))
        st["runs"] += 1
        st["seconds"] += max(0.0, float(ev.get("seconds", 0.0)))
        if st["first_ts"] is None or ts < st["first_ts"]:
            st["first_ts"] = ts
        if ev.get("closed"):
            st["closed"] += 1
            if st["last_closed_ts"] is None or ts > st["last_closed_ts"]:
                st["last_closed_ts"] = ts
        status = str(ev.get("status", ""))
        if status == "timeout":
            st["timeouts"] += 1
        elif status == "error":
            st["errors"] += 1

    out: dict[str, dict[str, Any]] = {}
    for meth, st in stats.items():
        elapsed_h = max(st["seconds"] / 3600.0, 1e-6)
        closures_per_h = st["closed"] / elapsed_h
        ref_ts = st["last_closed_ts"] if st["last_closed_ts"] is not None else st["first_ts"]
        idle_since_close_s = (ts_now - ref_ts) if ref_ts is not None else 0.0
        # Demote if the method has actively accumulated compute time over yield_window_s without a closure.
        demoted = st["runs"] > 0 and st["seconds"] >= yield_window_s and idle_since_close_s >= yield_window_s
        out[meth] = {
            "runs": st["runs"],
            "closed": st["closed"],
            "errors": st["errors"],
            "timeouts": st["timeouts"],
            "seconds": round(st["seconds"], 2),
            "closures_per_hour": round(closures_per_h, 3),
            "idle_since_close_s": round(idle_since_close_s, 1),
            "demoted": demoted,
            "multiplier": demote_factor if demoted else 1.0,
        }
    return out


def claim_next_job(
    state_dir: Path,
    worker_id: str,
    *,
    yield_window_s: float = DEFAULT_YIELD_WINDOW_S,
    demote_factor: float = DEFAULT_DEMOTE_FACTOR,
    stale_claim_s: float = 14400.0,
) -> dict[str, Any] | None:
    """Atomically claim the highest-effective-priority unclaimed job from queue.json."""
    queue_path = state_dir / "queue.json"
    claims_dir = state_dir / "claims"
    done_dir = claims_dir / "done"
    lock_path = state_dir / ".queue.lock"
    claims_dir.mkdir(parents=True, exist_ok=True)
    done_dir.mkdir(parents=True, exist_ok=True)
    if not queue_path.is_file():
        return None

    with open(lock_path, "a+", encoding="utf-8") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            jobs: list[dict[str, Any]] = json.loads(queue_path.read_text(encoding="utf-8"))
            events = _read_events(state_dir / "events.jsonl")
            yields = compute_method_yield(events, yield_window_s=yield_window_s, demote_factor=demote_factor)
            closed_fibers = {
                (int(ev["m"]), int(ev["n"]))
                for ev in events
                if ev.get("event") == "done" and ev.get("closed")
            }
            now = time.time()
            candidates: list[tuple[float, int, dict[str, Any]]] = []
            for idx, job in enumerate(jobs):
                mn = (int(job["m"]), int(job["n"]))
                if mn in closed_fibers:
                    continue
                jid = job["id"]
                if (done_dir / jid).is_file():
                    continue
                claim_file = claims_dir / f"{jid}.claim"
                if claim_file.is_file():
                    try:
                        age = now - claim_file.stat().st_mtime
                    except OSError:
                        age = 0.0
                    if age < stale_claim_s:
                        continue
                mult = yields.get(job["method"], {}).get("multiplier", 1.0)
                eff = float(job.get("priority", 0.0)) * mult
                candidates.append((eff, -idx, job))

            if not candidates:
                return None
            candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
            chosen = dict(candidates[0][2])
            # A token unique to this claim: worker ids repeat across supervisors and machines.
            token = f"{worker_id}:{os.getpid()}:{uuid.uuid4().hex}"
            chosen["_claim"] = token
            claim_file = claims_dir / f"{chosen['id']}.claim"
            claim_file.write_text(
                f"{now:.3f} {worker_id} {chosen['method']} {chosen['m']},{chosen['n']} {token}\n", encoding="utf-8")
            _append_event(
                state_dir / "events.jsonl",
                {
                    "event": "claim",
                    "ts": round(now, 3),
                    "worker": worker_id,
                    "job_id": chosen["id"],
                    "method": chosen["method"],
                    "m": chosen["m"],
                    "n": chosen["n"],
                    "setting": chosen.get("setting", ""),
                },
            )
            return chosen
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def mark_job_done(
    state_dir: Path,
    worker_id: str,
    job: dict[str, Any],
    *,
    status: str,
    closed: bool,
    seconds: float,
    note: str = "",
) -> None:
    done_dir = state_dir / "claims" / "done"
    done_dir.mkdir(parents=True, exist_ok=True)
    claim_file = state_dir / "claims" / f"{job['id']}.claim"
    token = job.get("_claim", "")
    lost = False
    # Under the queue lock, so a stale-claim takeover cannot interleave with this check.
    with open(state_dir / ".queue.lock", "a+", encoding="utf-8") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            now = time.time()
            current = ""
            if claim_file.is_file():
                try:
                    current = claim_file.read_text(encoding="utf-8").split()[-1]
                except (OSError, IndexError):
                    current = ""
            lost = bool(current) and current != token
            if not lost:
                # Only the worker that holds the claim marks the job done and releases it; a
                # worker whose stale claim was taken over leaves the new worker's claim alone.
                (done_dir / job["id"]).write_text(
                    f"{now:.3f} {worker_id} {status} closed={closed} {job['method']} {job['m']},{job['n']}\n",
                    encoding="utf-8",
                )
                if claim_file.is_file():
                    try:
                        claim_file.unlink()
                    except OSError:
                        pass
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)
    _append_event(
        state_dir / "events.jsonl",
        {
            "event": "done",
            "ts": round(now, 3),
            "worker": worker_id,
            "job_id": job["id"],
            "method": job["method"],
            "m": job["m"],
            "n": job["n"],
            "setting": job.get("setting", ""),
            "status": status,
            "closed": bool(closed),
            "seconds": round(seconds, 2),
            "note": note[:200],
            "claim_lost": lost,
        },
    )


def build_queue(
    state_dir: Path,
    *,
    band: str | None = "101-200",
    methods: tuple[str, ...] = DEFAULT_METHODS,
    primes: tuple[int, ...] = (11,),
    db_path: Path = Path("/tmp/fiber_metadata_graph.sqlite"),
    exclude_csvs: tuple[Path, ...] = (),
) -> dict[str, Any]:
    """Generate a ranked shared queue from build_status.py open fibers and the metadata graph."""
    if "covering_qc" in methods:
        bad_primes = [p for p in primes if p < 3 or p % 8 != 3]
        if bad_primes:
            raise ValueError(
                f"covering_qc requires primes p == 3 (mod 8) (e.g. 11, 19, 43, 59, 67); got {bad_primes}"
            )

    import build_metadata_graph as mg
    import build_status

    excluded_set: set[tuple[int, int]] = set()
    for ep in exclude_csvs:
        if ep.is_file():
            with open(ep, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if r.get("m") and r.get("n") and r.get("excluded", "True") == "True":
                        excluded_set.add((int(r["m"]), int(r["n"])))

    status_dir = state_dir / "status"
    build_status.main(str(status_dir))

    open_fibers: list[tuple[int, int]] = []
    lo, hi = (0, 10**9)
    if band:
        lo_s, hi_s = band.split("-")
        lo, hi = int(lo_s), int(hi_s)
    for sp in sorted(status_dir.glob("status_m*.csv")):
        with open(sp, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                m, n = int(r["m"]), int(r["n"])
                if lo <= m <= hi and not (r.get("settled_by") or "").strip() and (m, n) not in excluded_set:
                    open_fibers.append((m, n))
    open_fibers.sort()

    # Load empirical rankings from metadata graph if available (rebuild cleanly if missing)
    if not db_path.is_file():
        mg.build_graph(ROOT, db_path)
    conn = sqlite3.connect(str(db_path))
    try:
        scores: dict[tuple[str, int, int], float] = {}
        for meth in ("covering_qc", "cross_qc"):
            for r in mg.rank_open_fibers(conn, meth, band=band, skip_tried=False):
                scores[(meth, int(r["m"]), int(r["n"]))] = float(r["score"])
        e2_hqc: set[tuple[int, int]] = set()
    finally:
        conn.close()

    # Identify H-QC candidates (e2a_rank_upper == 1 and e2b_rank_upper == 1)
    for ep in sorted((ROOT / "data" / "census").glob("e2_census_*.csv")):
        with open(ep, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("e2a_rank_upper") == "1" and r.get("e2b_rank_upper") == "1":
                    e2_hqc.add((int(r["m"]), int(r["n"])))

    jobs: list[dict[str, Any]] = []
    for m, n in open_fibers:
        if "covering_qc" in methods:
            base = scores.get(("covering_qc", m, n), 0.05)
            for p_idx, p_val in enumerate(primes):
                for fam in ("X_pm", "X_puv", "X_muv"):
                    setting = f"fam={fam},p={p_val},ell=30000"
                    jobs.append(
                        {
                            "id": _job_id("covering_qc", m, n, setting),
                            "method": "covering_qc",
                            "m": m,
                            "n": n,
                            "family": fam,
                            "p": p_val,
                            "setting": setting,
                            "priority": round(base + 0.05 - 0.01 * p_idx, 6),
                        }
                    )
        if "h_qc" in methods and (m, n) in e2_hqc:
            setting = "p=19"
            jobs.append(
                {
                    "id": _job_id("h_qc", m, n, setting),
                    "method": "h_qc",
                    "m": m,
                    "n": n,
                    "setting": setting,
                    "priority": 0.12,
                }
            )
        if "gen_search" in methods:
            setting = "effort=3"
            jobs.append(
                {
                    "id": _job_id("gen_search", m, n, setting),
                    "method": "gen_search",
                    "m": m,
                    "n": n,
                    "setting": setting,
                    "priority": 0.02,
                }
            )

    jobs.sort(key=lambda j: (-j["priority"], j["m"], j["n"], j["method"], j["setting"]))
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / "queue.json").write_text(json.dumps(jobs, indent=1) + "\n", encoding="utf-8")
    open_csv = state_dir / "open.csv"
    with open(open_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["m", "n"])
        w.writerows(open_fibers)
    return {"open_fibers": len(open_fibers), "jobs": len(jobs), "band": band, "primes": list(primes), "state_dir": str(state_dir)}


def _execute_job(
    state_dir: Path,
    job: dict[str, Any],
    *,
    generators_csv: Path | None,
    deadline: int,
    nice: int,
) -> tuple[str, bool, float, str]:
    """Run one (fiber, method) job in an isolated subprocess with hard timeout."""
    t0 = time.time()
    m, n = int(job["m"]), int(job["n"])
    meth = job["method"]
    work_dir = state_dir / "work" / job["id"]
    work_dir.mkdir(parents=True, exist_ok=True)
    # Outputs of an earlier run of this job must never be read as this run's result.
    for old in ("out.csv", "gens.csv", "scan.jsonl", "gen.jsonl", "jobs.jsonl"):
        try:
            (work_dir / old).unlink()
        except FileNotFoundError:
            pass

    def _mine(r: dict[str, Any], **extra: Any) -> bool:
        """Is this output row about this job's fiber (and family, where given)?"""
        try:
            if (int(r["m"]), int(r["n"])) != (m, n):
                return False
        except (KeyError, TypeError, ValueError):
            return False
        return all(str(r.get(k, "")) == str(v) for k, v in extra.items())
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src") + (f":{env['PYTHONPATH']}" if env.get("PYTHONPATH") else "")
    prefix = ["nice", "-n", str(nice)] if nice > 0 else []

    try:
        if meth == "covering_qc":
            fam = job["family"]
            p_val = int(job.get("p", 11))
            cand = work_dir / "cand.csv"
            open_csv = work_dir / "open.csv"
            out_csv = work_dir / "out.csv"
            cand.write_text(
                f"m,n,family,p,prec,terms,sat_B,effort,sieve_primes,excluded\n"
                f"{m},{n},{fam},{p_val},14,18,500,1,,True\n",
                encoding="utf-8",
            )
            open_csv.write_text(f"m,n\n{m},{n}\n", encoding="utf-8")
            cov_csv = ROOT / "data" / "census" / ("covering_m101_150.csv" if m <= 150 else ("covering_m151_250.csv" if m <= 250 else "covering_m251_300.csv"))
            cmd = [
                *prefix, sys.executable, str(ROOT / "src" / "covering_qc_proved.py"),
                "--covering", str(cov_csv),
                "--open", str(open_csv),
                "--out", str(out_csv),
                "--candidates", "--no-compare", "--ell-max", "30000",
                "--processes", "1", "--deadline", str(deadline), "--fail-fast", "999",
            ]
            if generators_csv and generators_csv.is_file():
                cmd.extend(["--generators", str(generators_csv)])
            cmd.append(str(cand))
            proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=deadline + 30, check=False)
            dt = time.time() - t0
            if proc.returncode != 0:
                return "error", False, dt, f"exit {proc.returncode}"
            if out_csv.is_file():
                with open(out_csv, newline="", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        if not _mine(r, family=fam):
                            continue
                        if r.get("excluded") == "True" and r.get("final_surv") == "0":
                            _save_closure(state_dir, meth, r)
                            return "ok", True, dt, f"excluded {fam} p={p_val}"
                        if (r.get("note") or "").lower() == "timeout":
                            return "timeout", False, dt, "timeout"
            return "not_closed", False, dt, "no_exclusion"

        if meth == "h_qc":
            jobs_csv = work_dir / "jobs.csv"
            out_csv = work_dir / "out.csv"
            jobs_csv.write_text(f"m,n,p\n{m},{n},19\n", encoding="utf-8")
            cmd = [*prefix, sys.executable, str(ROOT / "src" / "h_qc.py")]
            if generators_csv and generators_csv.is_file():
                cmd.extend(["--generators", str(generators_csv)])
            cmd.extend(["--processes", "1", "--deadline", str(deadline), str(jobs_csv), str(out_csv)])
            proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=deadline + 30, check=False)
            dt = time.time() - t0
            if proc.returncode != 0:
                return "error", False, dt, f"exit {proc.returncode}"
            if out_csv.is_file():
                with open(out_csv, newline="", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        if not _mine(r):
                            continue
                        if r.get("excluded") == "True" and r.get("final_surv") == "0":
                            _save_closure(state_dir, meth, r)
                            return "ok", True, dt, "excluded h_qc p=19"
            return "not_closed", False, dt, "no_exclusion"

        if meth == "gen_search":
            open_csv = work_dir / "open.csv"
            open_csv.write_text(f"m,n\n{m},{n}\n", encoding="utf-8")
            out_gen = state_dir / "found_generators.csv"
            cmd = [
                *prefix, sys.executable, str(ROOT / "src" / "generator_search.py"),
                "--scan", str(work_dir / "scan.jsonl"),
                "--log", str(work_dir / "gen.jsonl"),
                "--generators", str(work_dir / "gens.csv"),
                "--jobs", str(work_dir / "jobs.jsonl"),
                "--no-magma",
                "--time-budget", str(deadline),
                "--threads", "1",
                str(open_csv),
            ]
            proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=deadline + 30, check=False)
            dt = time.time() - t0
            if proc.returncode != 0:
                return "error", False, dt, f"exit {proc.returncode}"
            gens_out = work_dir / "gens.csv"
            n_found = 0
            if gens_out.is_file():
                with open(gens_out, newline="", encoding="utf-8") as f:
                    rows = [r for r in csv.DictReader(f) if "m" not in r or _mine(r)]
                    n_found = len(rows)
                    if rows:
                        _append_generators(out_gen, list(rows[0].keys()), rows)
            return "ok", False, dt, f"gens_found={n_found}"

        return "error", False, time.time() - t0, f"unknown method {meth}"
    except subprocess.TimeoutExpired:
        return "timeout", False, time.time() - t0, "subprocess_timeout"
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return "error", False, time.time() - t0, f"{type(exc).__name__}: {exc}"


def _save_closure(state_dir: Path, method: str, row: dict[str, Any]) -> None:
    out = state_dir / f"closures_{method}.csv"
    with open(state_dir / ".closures.lock", "a+", encoding="utf-8") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            write_hdr = not out.is_file()
            with open(out, "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(row.keys()))
                if write_hdr:
                    w.writeheader()
                w.writerow(row)
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def _append_generators(out: Path, hdr: list[str], rows: list[dict[str, Any]]) -> None:
    with open(out.parent / ".gens.lock", "a+", encoding="utf-8") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            write_hdr = not out.is_file()
            with open(out, "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=hdr)
                if write_hdr:
                    w.writeheader()
                w.writerows(rows)
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def run_supervisor(
    state_dir: Path,
    *,
    workers: int = 0,
    deadline: int = 90,
    nice: int = 5,
    yield_window_s: float = DEFAULT_YIELD_WINDOW_S,
    generators_csv: Path | None = None,
    max_jobs: int = 0,
    stop_when_all_demoted: bool = False,
) -> dict[str, Any]:
    """Keep all worker slots continuously busy pulling top-ranked unclaimed jobs."""
    n_workers = max(1, (os.cpu_count() or 1) if workers <= 0 else workers)
    completed = 0
    closed_count = 0
    stopped_reason = "completed"
    active: dict[Any, tuple[str, dict[str, Any]]] = {}

    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        slot_idx = 0
        while True:
            if stop_when_all_demoted and stopped_reason == "completed":
                st_now = get_status(state_dir, yield_window_s=yield_window_s)
                if st_now["all_demoted"] and st_now["remaining_jobs"] > 0:
                    stopped_reason = "all_demoted"
            if stopped_reason == "completed":
                while len(active) < n_workers and (max_jobs <= 0 or completed + len(active) < max_jobs):
                    wid = f"core-{slot_idx % n_workers}"
                    slot_idx += 1
                    job = claim_next_job(state_dir, wid, yield_window_s=yield_window_s)
                    if job is None:
                        break
                    fut = pool.submit(
                        _execute_job,
                        state_dir,
                        job,
                        generators_csv=generators_csv,
                        deadline=deadline,
                        nice=nice,
                    )
                    active[fut] = (wid, job)
            if not active:
                break
            done_futs, _ = wait(active.keys(), return_when=FIRST_COMPLETED)
            for fut in done_futs:
                wid, job = active.pop(fut)
                status, closed, dt, note = fut.result()
                mark_job_done(state_dir, wid, job, status=status, closed=closed, seconds=dt, note=note)
                completed += 1
                if closed:
                    closed_count += 1
                print(
                    f"[{wid}] {job['method']:11s} ({job['m']:3d},{job['n']:3d}) {job.get('setting','')} "
                    f"-> {status} closed={closed} {dt:.1f}s {note}",
                    flush=True,
                )
    return {"workers": n_workers, "completed": completed, "closed": closed_count, "stopped_reason": stopped_reason}


def get_status(state_dir: Path, *, yield_window_s: float = DEFAULT_YIELD_WINDOW_S) -> dict[str, Any]:
    queue_path = state_dir / "queue.json"
    jobs = json.loads(queue_path.read_text(encoding="utf-8")) if queue_path.is_file() else []
    events = _read_events(state_dir / "events.jsonl")
    done_dir = state_dir / "claims" / "done"
    done_ids = {p.name for p in done_dir.iterdir()} if done_dir.is_dir() else set()
    claims_dir = state_dir / "claims"
    live_claims = len(list(claims_dir.glob("*.claim"))) if claims_dir.is_dir() else 0
    closed_fibers = sorted(
        {(int(ev["m"]), int(ev["n"])) for ev in events if ev.get("event") == "done" and ev.get("closed")}
    )
    closed_set = set(closed_fibers)
    remaining_jobs = [
        j for j in jobs
        if j["id"] not in done_ids and (int(j["m"]), int(j["n"])) not in closed_set
    ]
    remaining_methods = {j["method"] for j in remaining_jobs}
    method_yield = compute_method_yield(events, yield_window_s=yield_window_s)
    all_demoted = bool(remaining_methods) and all(
        method_yield.get(meth, {}).get("demoted", False) for meth in remaining_methods
    )
    return {
        "state_dir": str(state_dir),
        "total_jobs": len(jobs),
        "done_jobs": len(done_ids),
        "remaining_jobs": len(remaining_jobs),
        "live_claims": live_claims,
        "closed_fibers": len(closed_fibers),
        "closed_list": closed_fibers,
        "all_demoted": all_demoted,
        "method_yield": method_yield,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    pb = sub.add_parser("build", help="Build ranked shared (fiber, method) queue")
    pb.add_argument("--state-dir", required=True)
    pb.add_argument("--band", default="101-200")
    pb.add_argument("--methods", default=",".join(DEFAULT_METHODS))
    pb.add_argument("--primes", default="11", help="Comma-separated covering_qc primes p==3 mod 8 (e.g. 11,19,43)")
    pb.add_argument("--exclude-csv", action="append", default=[], help="Skip fibers already excluded in this CSV")

    pr = sub.add_parser("run", help="Run continuous no-idle supervisor over the shared queue")
    pr.add_argument("--state-dir", required=True)
    pr.add_argument("--workers", type=int, default=0, help="0 = auto from CPU count")
    pr.add_argument("--deadline", type=int, default=90)
    pr.add_argument("--nice", type=int, default=5)
    pr.add_argument("--yield-window-s", type=float, default=DEFAULT_YIELD_WINDOW_S)
    pr.add_argument("--generators", default=None)
    pr.add_argument("--max-jobs", type=int, default=0)
    pr.add_argument("--stop-when-all-demoted", action="store_true",
                    help="Exit cleanly if every method with remaining jobs is demoted")

    ps = sub.add_parser("status", help="Show queue progress and method yield scorecard")
    ps.add_argument("--state-dir", required=True)
    ps.add_argument("--yield-window-s", type=float, default=DEFAULT_YIELD_WINDOW_S)
    ps.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    state_dir = Path(args.state_dir)
    if args.cmd == "build":
        methods = tuple(m.strip() for m in args.methods.split(",") if m.strip())
        primes = tuple(int(p.strip()) for p in args.primes.split(",") if p.strip())
        exclude_csvs = tuple(Path(p) for p in args.exclude_csv)
        res = build_queue(state_dir, band=args.band, methods=methods, primes=primes, exclude_csvs=exclude_csvs)
        print(json.dumps(res, indent=2))
        return 0
    if args.cmd == "run":
        gens = Path(args.generators) if args.generators else None
        res = run_supervisor(
            state_dir,
            workers=args.workers,
            deadline=args.deadline,
            nice=args.nice,
            yield_window_s=args.yield_window_s,
            generators_csv=gens,
            max_jobs=args.max_jobs,
            stop_when_all_demoted=args.stop_when_all_demoted,
        )
        print(json.dumps(res, indent=2))
        return 0
    if args.cmd == "status":
        st = get_status(state_dir, yield_window_s=args.yield_window_s)
        if args.json:
            print(json.dumps(st, indent=2))
        else:
            dem_note = " [ALL DEMOTED]" if st["all_demoted"] else ""
            print(
                f"Shared queue: {st['done_jobs']}/{st['total_jobs']} done, "
                f"{st['live_claims']} live, {st['remaining_jobs']} remaining, "
                f"{st['closed_fibers']} fiber(s) closed{dem_note}"
            )
            for meth, y in sorted(st["method_yield"].items()):
                flag = " [DEMOTED]" if y["demoted"] else ""
                print(
                    f"  {meth:12s}: {y['closed']}/{y['runs']} closed "
                    f"({y['closures_per_hour']:.2f}/h), {y['seconds']:.1f}s{flag}"
                )
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
