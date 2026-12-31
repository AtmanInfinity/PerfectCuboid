"""Shared definitions for every script in src/ (one place for each formula and each routine).

Fibers. A fiber is a pair of coprime integers m > n >= 1 with m - n odd. It gives the primitive
Pythagorean triple U = m^2 - n^2, V = 2mn, W = m^2 + n^2.

Curves attached to a fiber (see docs/math/face-exclusion.md):
  pair curve E_AB   Jacobian of z^2 = (t^2 + A^2)(t^2 + B^2) for (A, B) = (U, V), (U, W), (V, W);
                    E_VW is Peschmann's E3.
  E_2a, E_2b        Y^2 = (X + p)(X + q)(X + r) with (p, q, r) = (U^2, V^2, W^2), resp.
                    (V^2 W^2, U^2 W^2, U^2 V^2).

Routines. rank_bounds and l_value apply a time limit and a fixed random seed; run_resumable writes
one CSV row per job as soon as it is computed and skips jobs already in the file.

Seeds. PARI's ellrank searches for points at random, so a run's result can depend on the seed. Every
randomized search seeds PARI through seed_rand() with search_seed(): the run's --seed, else the seed recorded in the log of
an earlier run on the same output (so a rerun or resume repeats the search), else 1. run_resumable
records the seed in each start event of the log.

Dependency: PARI/GP through cypari2.
"""
import csv
import os
import time
from math import gcd

PAIRS = {"uv": (0, 1), "uw": (0, 2), "vw": (1, 2)}


def fibers(m1, m2):
    """All admissible fibers with m1 <= m <= m2."""
    return [(m, n) for m in range(m1, m2 + 1) for n in range(1, m) if gcd(m, n) == 1 and (m - n) % 2 == 1]


def sides(m, n):
    """The triple (U, V, W) of a fiber."""
    return m * m - n * n, 2 * m * n, m * m + n * n


def new_pari(stack=400 * 10**6, precision=38, stack_max=3 * 10**9):
    """PARI instance starting at `stack` bytes that may grow to `stack_max` when a computation needs it."""
    import cypari2
    pari = cypari2.Pari()
    pari.allocatemem(stack, stack_max)
    pari.set_real_precision(precision)
    return pari


def quartic_jacobian(pari, a2, b2):
    """Minimal model of the Jacobian of z^2 = (t^2 + a2)(t^2 + b2)."""
    return pari(f"ellminimalmodel(ellinit(ellfromeqn(y^2-(x^2+{a2})*(x^2+{b2}))))")


def pair_curve(pari, m, n, pair):
    """E_AB for pair 'uv', 'uw' or 'vw' (minimal model)."""
    s = sides(m, n)
    i, j = PAIRS[pair]
    return quartic_jacobian(pari, s[i] ** 2, s[j] ** 2)


def e2_coefficients(m, n, which):
    """(p, q, r) of E_2a or E_2b."""
    U, V, W = sides(m, n)
    if which == "e2a":
        return U * U, V * V, W * W
    if which == "e2b":
        return V * V * W * W, U * U * W * W, U * U * V * V
    raise ValueError(f"which must be 'e2a' or 'e2b', not {which!r}")


def cubic_curve(pari, p, q, r):
    """Y^2 = (X + p)(X + q)(X + r), in the coordinates X, Y (not minimised)."""
    return pari.ellinit([0, p + q + r, 0, p * q + p * r + q * r, p * q * r])


def e2_curve(pari, m, n, which):
    return cubic_curve(pari, *e2_coefficients(m, n, which))


_SIMON_LOADED = set()


def load_simon(pari, directory=None):
    """Load Denis Simon's GP scripts into `pari` (once per instance) from src/vendor/simon (vendored,
    unmodified, GPL; see its README) or from $SIMON_GP_DIR."""
    if id(pari) in _SIMON_LOADED:
        return
    d = directory or os.environ.get("SIMON_GP_DIR",
                                    os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "simon"))
    for name in ("ellcommon.gp", "qfsolve.gp", "ell.gp"):
        pari(f'read("{os.path.join(d, name)}")')
    pari("default_ell(0)")
    _SIMON_LOADED.add(id(pari))


def nf_rank(pari, nf_poly, coeffs):
    """Rank information of y^2 + a1xy + a3y = x^3 + a2x^2 + a4x + a6 over the field Q[y]/(nf_poly).

    Uses Simon's bnfellrank (2-descent). Returns (rank_lower, sel2_dim, points), where sel2_dim is the
    dimension of the 2-Selmer group and includes the 2-torsion E(K)[2]; rank <= sel2_dim - dim E(K)[2].
    Coefficients are PARI expressions in y. Needs a large C stack (`ulimit -s unlimited`).
    """
    load_simon(pari)
    r = pari(f"bnfellrank(bnfinit({nf_poly},1), [{','.join(map(str, coeffs))}])")
    return int(r[0]), int(r[1]), r[2]


def conductor(pari, E):
    return int(pari.ellglobalred(E)[0])


SEED_ENV = "PC_SEARCH_SEED"   # set by run_resumable for its worker processes
DEFAULT_SEED = 1


def search_seed():
    """The seed for PARI's random point searches in this run (see "Seeds" above); 1 when unset."""
    try:
        return int(os.environ.get(SEED_ENV, DEFAULT_SEED))
    except ValueError:
        return DEFAULT_SEED


def seed_rand(pari, unseeded_by_default=False):
    """Seed PARI's generator with search_seed() before a randomized search (ellrank).

    Seed 1 reproduces every earlier run: scripts that always called setrand(1) still do, and a script that
    never seeded PARI (unseeded_by_default=True) keeps PARI's start state at seed 1, as before; any other
    seed is set explicitly."""
    s = search_seed()
    if unseeded_by_default and s == DEFAULT_SEED:
        return
    pari.setrand(s)


def logged_seed(log):
    """The seed of the newest start event in a run_resumable log, or None if the log has none."""
    import json as _json
    seed = None
    try:
        with open(log) as f:
            for line in f:
                try:
                    e = _json.loads(line)
                except ValueError:
                    continue
                if e.get("event") == "start" and e.get("seed") is not None:
                    seed = int(e["seed"])
    except OSError:
        return None
    return seed


def rank_bounds(pari, E, seconds=60, seed=None, effort=0):
    """(lower, upper) from PARI's ellrank with a fixed seed (default: search_seed()); (-1, -1) on timeout."""
    from cysignals.alarm import AlarmInterrupt, alarm, cancel_alarm
    pari.setrand(search_seed() if seed is None else seed)
    try:
        alarm(seconds)
        r = pari.ellrank(E, effort)
        cancel_alarm()
    except AlarmInterrupt:
        return -1, -1
    return int(r[0]), int(r[1])


def padic_height(pari, E, p, n, P):
    """Canonical cyclotomic p-adic height of P on E at a good ordinary prime p (PARI normalisation, twice Silverman's).

    PARI's ellpadicheight returns a vector [f, g] (P as f*omega + g*eta), not a number; the canonical height is the linear
    form [1, -s2] applied to it, with s2 = ellpadics2(E, p, n). Tested in tests/test_fiber_curves.py.

    The combination f - s2*g is model-dependent in PARI 2.19 (a translation x -> x + r changes it); it agrees with the
    published value (Harvey 2008, 37a, p = 5, up to Sage's sign) on the reduced minimal model. So we always move to
    ellminimalmodel first; the canonical height itself does not depend on the model.
    """
    Em = pari.ellminimalmodel(E)
    ch = pari("(e)->my(v); ellminimalmodel(e, &v); v")(E)
    Pm = pari.ellchangepoint(P, ch)
    v = pari.ellpadicheight(Em, p, n, Pm)
    return v[0] - pari.ellpadics2(Em, p, n) * v[1]


def padic_log(pari, E, p, n, P):
    """Formal-group p-adic logarithm of P, via log(N*P)/N with N = #E(F_p) (ellpadiclog needs a point that reduces to O)."""
    N = int(pari.ellcard(E, p))
    return pari.ellpadiclog(E, p, n, pari.ellmul(E, P, N)) / N


def l_value(pari, E):
    """(text of L(E,1), is_zero, seconds used). Zero means |L| < 1e-20. Time limits are set per
    job by run_resumable(deadline=...)."""
    t = time.time()
    v = pari.ellL1(E)
    return str(v), abs(float(v)) < 1e-20, time.time() - t


def _child(work, job, conn):
    import traceback
    try:
        conn.send(("ok", work(job)))
    except Exception as e:  # noqa: BLE001 -- recorded, never swallowed: logged and written as an error row
        conn.send(("error", f"{type(e).__name__}: {e}".splitlines()[0][:300] + " | " +
                   traceback.format_exc().strip().splitlines()[-2].strip()[:200]))
    finally:
        conn.close()


def _versions():
    import platform
    v = {"python": platform.python_version()}
    try:
        import cypari2
        v["cypari2"] = getattr(cypari2, "__version__", "?")
        v["pari"] = str(cypari2.Pari().version())
    except Exception as e:  # noqa: BLE001 -- versions are informative only
        v["pari"] = f"unavailable ({type(e).__name__})"
    return v


def _durable_append(f, text):
    """Append text (one complete line) with a single write, then flush and fsync it, so a crash
    leaves either the whole line or, at worst, a partial last line that _repair_torn_tail removes."""
    f.write(text)
    f.flush()
    os.fsync(f.fileno())


def _repair_torn_tail(path):
    """Cut a final line that has no newline (a write interrupted by a crash) from path; returns the
    number of lines removed (0 or 1). Every complete line ends with a newline, so nothing else changes."""
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return 0
    with open(path, "rb+") as f:
        f.seek(-1, os.SEEK_END)
        if f.read(1) == b"\n":
            return 0
        f.seek(0)
        data = f.read()
        f.truncate(data.rfind(b"\n") + 1)
        f.flush()
        os.fsync(f.fileno())
    return 1


def _code_digest():
    """SHA-256 (first 16 hex digits) of the running script and of this module, for the run manifest."""
    import hashlib
    import sys
    out = {}
    for name in (sys.argv[0], __file__):
        try:
            with open(name, "rb") as f:
                out[os.path.basename(name)] = hashlib.sha256(f.read()).hexdigest()[:16]
        except OSError:
            pass
    return out


def run_resumable(jobs, key, work, out, fields, processes=1, progress=100, deadline=None, on_timeout=None,
                  retries=1, fail_fast=5, log=None, heartbeat=60, skip=None, weight=None, capacity=None,
                  max_failures_in_a_row=10, time_budget=None, dry_run=False, retry_failed=False,
                  stall_timeout=None, shard=None, json_summary=None, json_output=False, seed=None):
    """Run work(job) for each job whose key is not yet in the CSV `out`; append rows as they come.

    Reliability (the same for every script that uses it):
    - isolation: each job runs in its own process, so a crash or hang affects one job only;
    - deadline: a job still running after `deadline` seconds is killed -> on_timeout(job, "timeout");
    - stall_timeout: optional fallback wall-clock limit (seconds) per running job when `deadline`
      is unset or larger;
    - shard: optional (k, n) tuple (0 <= k < n) to process only jobs with index % n == k;
    - json_summary: optional path where a machine-readable JSON summary is written atomically at finish;
    - json_output: if True, emit machine-readable JSON on stdout for --dry-run (and diagnostics to stderr);
    - seed: seed for PARI's random searches (search_seed()); unset, the seed of the newest start event
      in `log` is reused, so a resume or rerun repeats the search, else 1. Recorded in every start event
      and the json_summary; a change from the logged seed is logged as a seed_change event;
    - signals: first SIGTERM/SIGINT drains in-flight jobs and flushes cleanly; second kills immediately;
    - time_budget: if set (seconds), stop starting new jobs once elapsed >= time_budget and let
      in-flight jobs finish and flush cleanly;
    - dry_run: if True, report total/done/todo counts without taking the lock or writing files;
    - retry_failed: if True, drop prior rows whose status/L1 marks 'timeout' or 'error' so they
      are rerun cleanly without leaving duplicate keys;
    - errors: a Python exception in the job -> on_timeout(job, "error"), with the message logged;
      a process that dies without any result (killed, out of memory) is retried up to `retries`
      times, then recorded as "error"; deterministic exceptions are not retried;
    - fail fast: if the first `fail_fast` finished jobs all fail, the run stops (likely a setup bug);
    - log: one JSON line per event in `log` (default: OUT.log.jsonl): a manifest first (arguments,
      versions, settings), then each job's outcome and duration, and a heartbeat every `heartbeat`
      seconds, so a stalled run is visible from the age of the last line;
    - resumable: rows already in `out` are skipped; outcomes 'timeout'/'error' stay in `out` and are
      only redone when those rows are removed on purpose (or retry_failed=True);
    - stop on a broken setup mid-run: after `max_failures_in_a_row` failed jobs in a row the run stops
      (a compiler or library failure would otherwise fail every remaining job);
    - skip(job), if given, is asked just before a job starts; a true value (the reason) drops the job
      without a row, so a later run still sees it as not done;
    - weight(job) and capacity, if given, limit the running jobs to a total weight (for example
      memory in GB); a job heavier than the capacity runs alone;
    - crash safety: each row and each log line is one write followed by fsync; a final line cut off
      by a crash is removed on the next start (logged as "repair"); a lock file OUT.lock lets only one
      run write OUT at a time; the start event records SHA-256 digests of the script and this module.
    """
    import fcntl
    import json as _json
    import multiprocessing as mp
    import signal
    import sys
    from multiprocessing.connection import wait

    if shard is not None:
        k, n = shard
        if not (0 <= k < n):
            raise SystemExit(f"invalid --shard {k}/{n}: require 0 <= k < n")
        jobs = [j for i, j in enumerate(jobs) if i % n == k]

    def _is_failed_row(r):
        for col in ("status", "L1", "outcome"):
            if (r.get(col) or "").strip() in ("timeout", "error"):
                return True
        return False

    if dry_run:
        if seed is None:
            seed = logged_seed(log or out + ".log.jsonl")
        done = set()
        retrying = 0
        if os.path.exists(out):
            with open(out, newline="") as f:
                reader = csv.DictReader(f)
                for r in reader:
                    if retry_failed and _is_failed_row(r):
                        retrying += 1
                        continue
                    done.add(tuple(r[k] for k in key))
        todo = [j for j in jobs if tuple(str(x) for x in j[:len(key)]) not in done]
        if json_output:
            print(_json.dumps({
                "dry_run": True,
                "out": out,
                "jobs": len(jobs),
                "done": len(jobs) - len(todo),
                "retrying": retrying,
                "todo": len(todo),
                "processes": processes,
                "deadline": deadline,
                "time_budget": time_budget,
                "shard": list(shard) if shard is not None else None,
                "seed": seed,
            }), flush=True)
        else:
            print(f"[dry-run] {len(jobs)} jobs, {len(jobs) - len(todo)} done"
                  f"{f' ({retrying} failed to retry)' if retrying else ''}, "
                  f"{len(todo)} to do, processes={processes}, deadline={deadline}, "
                  f"time_budget={time_budget}", flush=True)
        return

    log = log or out + ".log.jsonl"
    lock = open(out + ".lock", "w")  # noqa: SIM115 -- held for the whole run: one writer per output
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit(f"another run is writing {out} (lock {out}.lock held)") from None
    torn = _repair_torn_tail(out) + _repair_torn_tail(log)
    with open(log, "a") as logf:

        def event(kind, **kw):
            _durable_append(logf, _json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": kind, **kw},
                                              default=str) + "\n")

        if torn:
            event("repair", dropped_partial_lines=torn)
        if not jobs:
            event("abort", reason="no jobs")
            raise SystemExit("no jobs: check the input files")
        prev_seed = logged_seed(log)
        if seed is None:
            seed = DEFAULT_SEED if prev_seed is None else prev_seed
        elif prev_seed is not None and int(seed) != prev_seed:
            event("seed_change", previous=prev_seed, seed=int(seed))
        seed = int(seed)
        os.environ[SEED_ENV] = str(seed)
        done = set()
        retrying = 0
        if os.path.exists(out):
            with open(out, newline="") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames and list(reader.fieldnames) != list(fields):
                    raise SystemExit(f"{out} has columns {reader.fieldnames}, expected {fields}")
                rows_all = list(reader)
            if retry_failed:
                kept_rows = [r for r in rows_all if not _is_failed_row(r)]
                retrying = len(rows_all) - len(kept_rows)
                if retrying:
                    tmp = out + ".retry.tmp"
                    with open(tmp, "w", newline="") as tf:
                        tw = csv.DictWriter(tf, fieldnames=fields)
                        tw.writeheader()
                        tw.writerows(kept_rows)
                        tf.flush()
                        os.fsync(tf.fileno())
                    os.replace(tmp, out)
                    event("retry_failed_prune", pruned=retrying)
                    rows_all = kept_rows
            done = {tuple(r[k] for k in key) for r in rows_all}
        todo = [j for j in jobs if tuple(str(x) for x in j[:len(key)]) not in done]
        event("start", argv=sys.argv, out=out, jobs=len(jobs), done=len(jobs) - len(todo), todo=len(todo),
              processes=processes, deadline=deadline, time_budget=time_budget, retrying=retrying,
              retries=retries, seed=seed, versions=_versions(), code=_code_digest())
        msg_stream = sys.stderr if json_output else sys.stdout
        print(f"{len(jobs)} jobs, {len(jobs) - len(todo)} done, {len(todo)} to do (log: {log})",
              file=msg_stream, flush=True)
        new = not os.path.exists(out) or os.path.getsize(out) == 0   # an empty file left by a run killed at once
        t0 = last_beat = time.time()
        budget_stopped = False
        stop_signal = [None]
        running, attempts = {}, {}
        counts = {"ok": 0, "timeout": 0, "error": 0, "retried": 0, "skipped": 0}
        in_a_row = 0
        weights = {}
        prev_sigterm = prev_sigint = None

        def _handle_signal(signum, _frame):
            if stop_signal[0] is not None:
                for p, (_, c, _) in list(running.items()):
                    p.kill()
                    c.close()
                raise SystemExit(128 + signum)
            stop_signal[0] = signal.Signals(signum).name
            print(f"received {stop_signal[0]}; draining {len(running)} running "
                  f"({len(todo)} deferred)", file=sys.stderr, flush=True)

        try:
            prev_sigterm = signal.signal(signal.SIGTERM, _handle_signal)
            prev_sigint = signal.signal(signal.SIGINT, _handle_signal)
        except ValueError:
            pass  # not in main thread

        try:
            with open(out, "a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=fields)
                if new:
                    w.writeheader()
                while todo or running:
                    if stop_signal[0] is not None and todo:
                        event("signal_drain", signal=stop_signal[0], remaining=len(todo))
                        todo.clear()
                    if time_budget is not None and not budget_stopped and time.time() - t0 >= time_budget:
                        budget_stopped = True
                        event("time_budget_reached", elapsed=round(time.time() - t0, 1), remaining=len(todo))
                        print(f"time budget {time_budget}s reached; draining {len(running)} running "
                              f"({len(todo)} deferred)", file=msg_stream, flush=True)
                        todo.clear()
                    while todo and len(running) < processes:
                        job = todo[0]
                        reason = skip(job) if skip else None
                        if reason:
                            todo.pop(0)
                            counts["skipped"] += 1
                            event("skip", job=job, reason=reason)
                            continue
                        wt = weight(job) if weight else 0.0
                        if capacity is not None and running and sum(weights.values()) + wt > capacity:
                            break                                  # wait until enough jobs finish
                        todo.pop(0)
                        recv_c, send_c = mp.Pipe(duplex=False)
                        proc = mp.Process(target=_child, args=(work, job, send_c))
                        proc.start()
                        send_c.close()                             # parent detects EOF immediately if child dies
                        running[proc] = (job, recv_c, time.time())
                        weights[proc] = wt
                    ready = set()
                    if running:
                        timeout_w = 0.2
                        if deadline:
                            earliest = min(start + deadline for _, _, start in running.values())
                            timeout_w = max(0.0, min(timeout_w, earliest - time.time()))
                        ready = set(wait([c for _, c, _ in running.values()], timeout=timeout_w))
                    for proc, (job, conn, start) in list(running.items()):
                        outcome, row, detail = None, None, ""
                        if conn in ready or conn.poll(0):
                            try:
                                status, payload = conn.recv()
                            except EOFError:
                                attempts[job] = attempts.get(job, 0) + 1
                                conn.close()
                                proc.join()
                                del running[proc]
                                weights.pop(proc, None)
                                if attempts[job] <= retries:
                                    todo.insert(0, job)
                                    counts["retried"] += 1
                                    event("retry", job=job, exitcode=proc.exitcode, attempt=attempts[job])
                                    continue
                                outcome, detail = "error", f"process died, exit code {proc.exitcode}"
                                # fall through to record error row
                            else:
                                if status == "ok":
                                    outcome, row = "ok", payload
                                else:
                                    outcome, detail = "error", payload
                        elif not proc.is_alive():
                            attempts[job] = attempts.get(job, 0) + 1
                            conn.close()
                            proc.join()
                            del running[proc]
                            weights.pop(proc, None)
                            if attempts[job] <= retries:
                                todo.insert(0, job)
                                counts["retried"] += 1
                                event("retry", job=job, exitcode=proc.exitcode, attempt=attempts[job])
                                continue
                            outcome, detail = "error", f"process died, exit code {proc.exitcode}"
                        elif deadline and time.time() - start > deadline:
                            proc.kill()
                            outcome, detail = "timeout", f"deadline {deadline} s"
                        elif stall_timeout and time.time() - start > stall_timeout:
                            proc.kill()
                            outcome, detail = "timeout", f"stall_timeout {stall_timeout} s"
                        else:
                            continue
                        if proc in running:
                            conn.close()
                            proc.join()
                            del running[proc]
                            weights.pop(proc, None)
                        in_a_row = 0 if outcome == "ok" else in_a_row + 1
                        if outcome != "ok" and on_timeout:
                            row = on_timeout(job, outcome)
                        if row is not None:
                            w.writerow(row)                   # one row per write; then made durable
                            f.flush()
                            os.fsync(f.fileno())
                        counts[outcome] += 1
                        event("job", job=job, outcome=outcome, seconds=round(time.time() - start, 1), detail=detail)
                        finished = counts["ok"] + counts["timeout"] + counts["error"]
                        if fail_fast and finished == fail_fast and counts["ok"] == 0:
                            for p, (_, c, _) in running.items():
                                p.kill()
                                c.close()
                            event("abort", reason=f"first {fail_fast} jobs all failed", counts=counts)
                            raise SystemExit(f"first {fail_fast} jobs all failed; see {log}")
                        if max_failures_in_a_row and in_a_row >= max_failures_in_a_row:
                            for p, (_, c, _) in running.items():
                                p.kill()
                                c.close()
                            event("abort", reason=f"{in_a_row} jobs in a row failed", counts=counts)
                            raise SystemExit(f"{in_a_row} jobs in a row failed (last: {detail[:200]}); see {log}")
                        if finished % progress == 0:
                            print(f"{finished} {job} {outcome} {time.time() - t0:.0f}s",
                                  file=msg_stream, flush=True)
                    if time.time() - last_beat > heartbeat:
                        event("heartbeat", counts=counts, running=[j for j, _, _ in running.values()], todo=len(todo))
                        last_beat = time.time()
        finally:
            if prev_sigterm is not None:
                signal.signal(signal.SIGTERM, prev_sigterm)
            if prev_sigint is not None:
                signal.signal(signal.SIGINT, prev_sigint)
        elapsed = round(time.time() - t0, 1)
        event("finish", counts=counts, seconds=round(elapsed),
              interrupted=stop_signal[0] is not None, signal=stop_signal[0])
        summary = {
            "out": out,
            "log": log,
            "argv": sys.argv,
            "jobs": len(jobs),
            "counts": counts,
            "budget_stopped": budget_stopped,
            "interrupted": stop_signal[0] is not None,
            "signal": stop_signal[0],
            "seconds": elapsed,
            "shard": list(shard) if shard is not None else None,
            "seed": seed,
            "versions": _versions(),
            "code": _code_digest(),
        }
        if json_summary:
            tmp = json_summary + ".tmp"
            with open(tmp, "w") as sf:
                sf.write(_json.dumps(summary, indent=2) + "\n")
                sf.flush()
                os.fsync(sf.fileno())
            os.replace(tmp, json_summary)
        if json_output:
            print(_json.dumps(summary), flush=True)
        else:
            print("finished", counts, flush=True)


def read_fibers(path):
    """Fibers listed in a CSV with columns m, n."""
    with open(path, newline="") as f:
        return [(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)]


def read_open_fibers(path):
    """Open fibers from an (m, n) CSV or a fiber_status CSV (rows with empty settled_by)."""
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames and "settled_by" in rd.fieldnames:
            return {(int(r["m"]), int(r["n"])) for r in rd if not r["settled_by"].strip()}
        return {(int(r["m"]), int(r["n"])) for r in rd}


def default_processes(requested=0, mem_per_worker_gb=0.6):
    """Return ``requested`` if > 0, else auto-scale to min(cpu_count, floor(avail_ram / worker_gb))."""
    if requested and requested > 0:
        return requested
    cpus = os.cpu_count() or 1
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    avail_gb = int(line.split()[1]) / (1024 * 1024)
                    return max(1, min(cpus, int(avail_gb // mem_per_worker_gb)))
    except OSError:
        pass
    return cpus


def add_run_control_args(ap):
    """Add shared run-control flags (--time-budget, --dry-run, --retry-failed, --m-range, --limit,
    --retries, --fail-fast, --heartbeat, --stall-timeout)."""
    ap.add_argument("--time-budget", type=float, default=None,
                    help="global wall-clock soft limit in minutes (stops dispatching new jobs)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print job/done/todo counts without acquiring lock or writing output")
    ap.add_argument("--retry-failed", action="store_true",
                    help="prune prior timeout/error rows in out_csv and rerun them cleanly")
    ap.add_argument("--m-range", type=int, nargs=2, metavar=("M1", "M2"), default=None,
                    help="restrict jobs to M1 <= m <= M2")
    ap.add_argument("--limit", type=int, default=None,
                    help="cap the number of jobs processed (useful for pilot/timing runs)")
    ap.add_argument("--retries", type=int, default=None,
                    help="override run_resumable retry count for died/killed child processes")
    ap.add_argument("--fail-fast", dest="fail_fast", type=int, default=None,
                    help="abort if the first N finished jobs all fail (0 disables)")
    ap.add_argument("--heartbeat", type=int, default=None,
                    help="seconds between heartbeat events in the JSONL log")
    ap.add_argument("--stall-timeout", dest="stall_timeout", type=int, default=None,
                    help="fallback per-job timeout in seconds when --deadline is unset or larger")
    ap.add_argument("--shard", default=None, metavar="K/N",
                    help="run only shard K of N (0 <= K < N, deterministic index %% N == K)")
    ap.add_argument("--log", default=None,
                    help="override JSONL event log path (default: OUT.log.jsonl)")
    ap.add_argument("--json-summary", dest="json_summary", default=None,
                    help="write a machine-readable JSON summary at completion")
    ap.add_argument("--json", dest="json_output", action="store_true",
                    help="emit machine-readable JSON on stdout (diagnostics to stderr)")
    ap.add_argument("--seed", type=int, default=None,
                    help="seed for PARI's random point searches (default: the seed logged by an earlier run on "
                         "the same output, else 1); recorded in the log and JSON summary")
    ap.add_argument("--config", default=None,
                    help="TOML or JSON file providing default flag values (CLI flags override)")


def add_curve_filter_args(ap):
    """Add --only-curves and --exclude-curves filters for multi-curve scripts."""
    ap.add_argument("--only-curves", dest="only_curves", nargs="+", default=None,
                    help="keep only jobs whose curve name is in this list")
    ap.add_argument("--exclude-curves", dest="exclude_curves", nargs="+", default=None,
                    help="drop jobs whose curve name is in this list")


def parse_args_with_config(ap, argv=None):
    """Parse argparse args with optional --config TOML/JSON defaults (CLI flags always override)."""
    import argparse as _ap
    import json as _json
    import tomllib

    pre = _ap.ArgumentParser(add_help=False)
    pre.add_argument("--config", default=None)
    known, _ = pre.parse_known_args(argv)
    if known.config:
        path = str(known.config)
        if path.endswith(".json"):
            with open(path) as cf:
                cfg = _json.load(cf)
        else:
            with open(path, "rb") as cf:
                cfg = tomllib.load(cf)
        defaults = {k.replace("-", "_"): v for k, v in cfg.items()}
        ap.set_defaults(**defaults)
    return ap.parse_args(argv)


def _parse_shard(spec):
    if spec is None:
        return None
    parts = str(spec).split("/")
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        raise SystemExit(f"invalid --shard {spec!r}: expected K/N with integers")
    k, n = int(parts[0]), int(parts[1])
    if not (0 <= k < n):
        raise SystemExit(f"invalid --shard {spec!r}: require 0 <= K < N")
    return (k, n)


def run_control_kwargs(args, default_retries=1, default_fail_fast=5, default_heartbeat=60):
    """Build keyword arguments for run_resumable() from parsed add_run_control_args()."""
    return {
        "time_budget": args.time_budget * 60 if args.time_budget is not None else None,
        "dry_run": args.dry_run,
        "retry_failed": args.retry_failed,
        "retries": default_retries if args.retries is None else args.retries,
        "fail_fast": default_fail_fast if args.fail_fast is None else args.fail_fast,
        "heartbeat": default_heartbeat if args.heartbeat is None else args.heartbeat,
        "stall_timeout": args.stall_timeout,
        "shard": _parse_shard(args.shard),
        "log": args.log,
        "json_summary": args.json_summary,
        "json_output": args.json_output,
        "seed": args.seed,
    }


def apply_common_filters(jobs, open_csv=None, m_range=None, limit=None,
                         only_curves=None, exclude_curves=None):
    """Apply --open, --m-range, curve filters, and --limit to jobs starting with (m, n[, curve])."""
    if open_csv:
        open_set = read_open_fibers(open_csv)
        jobs = [j for j in jobs if (j[0], j[1]) in open_set]
    if m_range is not None:
        m1, m2 = m_range
        jobs = [j for j in jobs if m1 <= j[0] <= m2]
    if only_curves:
        keep = set(only_curves)
        jobs = [j for j in jobs if len(j) >= 3 and j[2] in keep]
    if exclude_curves:
        drop = set(exclude_curves)
        jobs = [j for j in jobs if len(j) < 3 or j[2] not in drop]
    if limit is not None:
        jobs = jobs[:max(0, limit)]
    return jobs


def write_open_fibers(path, fibers_iter):
    """Write sorted unique (m, n) rows to CSV `path`."""
    rows = sorted({(int(m), int(n)) for m, n in fibers_iter})
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["m", "n"])
        w.writerows(rows)
    return len(rows)
