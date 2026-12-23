"""Summarize completed review runs and check their coverage."""
import json,ast,csv
from pathlib import Path
D=Path('out/evidence')
def jl(f):return [json.loads(s) for s in (D/f).read_text().splitlines()]
q=[r['result'] for r in jl('q2-batch.jsonl')]
q += [r['result'] for r in jl('q2-remainder.jsonl') if 'result' in r]
for line in (D/'q2-128-classes.log').read_text().splitlines():
 if line.startswith('RESULT'): cls=json.loads(line[6:])
tails=next(ast.literal_eval(s) for s in (D/'q2-tails-128.log').read_text().splitlines() if s.startswith('{'))
q.append(dict(classes=cls,tails=tails))
assert len(q)==59
cs=[v for r in q for v in r['classes']['by_k'].values()]
ts=[v for r in q for v in r['tails']['by_k'].values()]
assert len(cs)==len(ts)==118
odd=jl('odd-classes-audit.jsonl');bp=jl('breakpoint-audit.jsonl');tab=jl('q2-table-proof.jsonl')
assert len(odd)==1248 and len(bp)==59 and len(tab)==118
res=dict(fibers=59,odd_prime_k_rows=len(odd),odd_outside=sum(bool(r['outside']) for r in odd),
 odd_tail_branches=sum(r['rows'] for r in bp),tail_nonconstant=sum(len(r['nonconstant']) for r in bp),
 tail_outside_enumeration=sum(len(r['over']) for r in bp),max_breakpoint_steps=max(r['max_breakpoint_bound_steps'] for r in bp),
 max_start_abs_w=max(r['max_start_abs_w'] for r in bp),max_m=max(r['max_m'] for r in bp),
 max_least_nonresidue=max(r['max_least_nonresidue'] for r in bp),nonaffine=sum(r['nonaffine_count'] for r in bp),
 q2_classes=sum(r['leaves'] for r in cs),q2_unresolved=sum(r['unresolved'] for r in cs),
 q2_outside=sum(r['n_outside'] for r in cs)+sum(len(r['outside']) for r in ts),
 q2_tail_failures=sum(len(r['failed']) for r in ts),q2_table_inclusions=sum(r['inclusion'] for r in tab))
assert not any(res[k] for k in ['odd_outside','tail_nonconstant','tail_outside_enumeration','nonaffine','q2_unresolved','q2_outside','q2_tail_failures'])
(D/'summary.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
