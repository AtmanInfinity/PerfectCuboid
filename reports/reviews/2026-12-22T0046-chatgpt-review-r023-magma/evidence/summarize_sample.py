"""Audit the merged Magma and GP sample and write per-row evidence.
Usage: python3 summarize_sample.py EVIDENCE
"""
import json,sys,csv
from pathlib import Path
d=Path(sys.argv[1])
magma=sorted(json.loads((d/'magma-results.json').read_text()),key=lambda r:r['index'])
pari={r['index']:r for r in map(json.loads,(d/'pari-sample.jsonl').read_text().splitlines())}
request=list(csv.DictReader((d.parent/'inputs'/'r023-magma-sample.csv').open())) if (d.parent/'inputs'/'r023-magma-sample.csv').exists() else None
assert len(magma)==len(pari)==40
table=[]
for r in magma:
    p=pari[r['index']]
    assert p['status']=='ok' and p['rational_isomorphism']
    assert r['torsion']==r['required_torsion']==p['torsion']
    assert len(r['points'])==3 and len({q['point'] for q in r['points']})==3
    assert all(q['valid_2torsion'] for q in r['points'])
    assert r['best_bound']>=p['rank_lower']
    if r['role']=='excluded': assert r['best_bound']==p['rank_upper']==0
    else: assert r['best_bound']>=1 and p['rank_lower']>=1
    if r['rankbounds'] is not None:
        assert r['rankbounds'][0]<=p['rank_upper'] and r['rankbounds'][1]>=p['rank_lower']
    if request:assert p['conductor']==int(request[r['index']]['conductor'])
    table.append(dict(index=r['index'],m=r['m'],n=r['n'],curve=r['curve'],role=r['role'],
       torsion=r['torsion'],bound=r['best_bound'],rankbounds=r['rankbounds'],
       pari_rank=[p['rank_lower'],p['rank_upper']],pari_iso=p['rational_isomorphism'],
       settling_bound='TwoPowerIsogenyDescentRankBound, minimum over three nonzero rational 2-torsion points',
       rankbounds_retry_status=r['rankbounds_retry_status']))
(d/'sample-summary.json').write_text(json.dumps(table,indent=2)+'\n')
print('40 sample curves checked, all torsion and rank comparisons consistent')
