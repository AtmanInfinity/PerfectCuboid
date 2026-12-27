"""One status line per long run, from the files it appends to, so a check costs one short call.

    python3 tools/run_status.py data/lvalues/lcert_c18_large_m151_250.csv \\
        data/census/jobs/generator_search_m101_150.jsonl data/census/generators_m101_150.csv

For each file: data rows (CSV rows after the header, or JSON lines), minutes since the last write,
and for a JSON-lines file the number of lines with a found point ("x" set). Then the heavy processes
running and the machine's load against its cores (more busy processes than cores only slows each one).
"""
import json
import os
import sys
import time


def describe(path):
    if not os.path.exists(path):
        return f"{os.path.basename(path)}: missing"
    age = (time.time() - os.path.getmtime(path)) / 60
    with open(path) as f:
        lines = [line for line in f if line.strip()]
    if path.endswith(".jsonl"):
        found = sum(1 for line in lines if json.loads(line).get("x"))
        return f"{os.path.basename(path)}: {len(lines)} lines, {found} found, {age:.0f} min ago"
    return f"{os.path.basename(path)}: {max(len(lines) - 1, 0)} rows, {age:.0f} min ago"


def heavy():
    names = (
        "lcert_census",
        "generator_search",
        "covering_qc_proved",
        "covering_qc_localsets",
        "isogeny_rank",
        "covering_census",
        "ratpoints ",
    )
    out = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = f.read().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        out += [n.strip() for n in names if n in cmd and "run_status" not in cmd]
    return sorted(set(out))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(describe(p))
    load = os.getloadavg()[0]
    cores = os.cpu_count() or 1
    running = heavy()
    print(f"running: {', '.join(running) or 'none'}; load {load:.1f} on {cores} cores")
    if running and load < cores - 0.8:
        print(f"WARNING: underutilized cores (load {load:.1f} < {cores - 0.8:.1f} on {cores} cores)")
