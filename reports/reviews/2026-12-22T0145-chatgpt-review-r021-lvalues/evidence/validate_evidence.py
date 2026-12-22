"""Validate the response schema, invariant matches and completed sum comparisons."""
import json
from pathlib import Path
import jsonschema
p=Path(__file__).resolve().parents[1]
schema=json.loads((p/'inputs/review-response.schema.json').read_text())
response=json.loads((p/'review-response.json').read_text())
jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker()).validate(response)
inv=[json.loads(l) for l in (p/'evidence/invariants.jsonl').read_text().splitlines()]
assert len(inv)==896 and all(r['status']=='ok' and r['match'] for r in inv)
comp=json.loads((p/'evidence/comparison.json').read_text())
assert len(comp)==7
assert all(r['sum_status']=='ok' and r.get('consistent') and r.get('nonzero') for r in comp)
assert sum(r.get('tight_status')=='ok' for r in comp)==2
assert all(r.get('unique_grid_point') and r.get('candidate_in_interval') for r in comp if r.get('tight_status')=='ok')
print('Schema and completed evidence checks passed')
