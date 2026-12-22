"""Replay the project's covering sieve on (109,84).
Usage: PYTHONPATH=repo/src python covering_replay.py output.json
"""
import json,sys
from covering_census import verify_covering_classes
r=verify_covering_classes(109,84)
assert (r['id_classes'],r['inf_classes'],r['other_classes'])==(1,1,0)
json.dump(r,open(sys.argv[1],'w'),indent=2);print()
