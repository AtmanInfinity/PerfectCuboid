"""Health check for long runs: read run logs (*.log.jsonl written by src/fiber_curves.run_resumable).

For each log, report the last event, its age, and the outcome counts. A run whose last event is
older than STALE_S and is not 'finish' or 'abort' is reported as STALLED (exit status 1), so a hung
run is noticed at the next cycle instead of hours later.

    python3 tools/check_runs.py DIR_OR_LOG [...]
"""
import calendar
import json
import sys
import time
from pathlib import Path

STALE_S = 300
problems = 0
logs = []
for arg in sys.argv[1:] or ["."]:
    p = Path(arg)
    logs += sorted(p.rglob("*.log.jsonl")) if p.is_dir() else [p]
for log in logs:
    lines = log.read_text(encoding="utf-8").strip().splitlines()
    if not lines:
        continue
    last = json.loads(lines[-1])
    stamp = last["t"].rstrip("Z")  # run logs are written in UTC
    age = time.time() - calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%S"))
    counts = next((json.loads(x).get("counts") for x in reversed(lines) if '"counts"' in x), {})
    state = last["event"]
    if state not in ("finish", "abort") and age > STALE_S:
        state = "STALLED"
        problems += 1
    elif state == "abort":
        problems += 1
    print(f"{state:9} {age / 60:6.1f} min ago  {counts}  {log}")
sys.exit(1 if problems else 0)
