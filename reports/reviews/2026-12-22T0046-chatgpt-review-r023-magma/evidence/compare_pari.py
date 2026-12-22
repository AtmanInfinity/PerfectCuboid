"""Compare the independent GP census to the supplied CSVs.
Usage: python3 compare_pari.py REPO EVIDENCE
"""
import csv,json,sys
from pathlib import Path
repo,out=map(Path,sys.argv[1:3])
def csvrows(name):
    with (repo/'data/census'/name).open() as f:return list(csv.DictReader(f))
def load(name):
    rows=[json.loads(s) for s in (out/name).read_text().splitlines()]
    good=[r for r in rows if r['status']=='ok']
    assert len(good)==len(rows), 'Incomplete or failed GP job'
    d={(r['m'],r['n']):r['values'] for r in good}
    assert len(d)==len(good), 'Duplicate GP job'
    return d
pairs=load('pari-pairs.jsonl'); e2=load('pari-e2b.jsonl')
diff=[]
def key(r):return int(r['m']),int(r['n'])
def compare(k,curve,actual,r,prefix):
    expected=[int(r[prefix+x]) for x in ('torsion','rank_lower','rank_upper')]
    if actual!=expected:diff.append(dict(fiber=k,curve=curve,actual=actual,expected=expected))
pr=csvrows('pair_census_m151_250.csv')
er=csvrows('e2_census_undecided_m151_250.csv')
assert set(pairs)=={key(r) for r in pr}
assert set(e2)=={key(r) for r in er}
for r in pr:
    k=key(r)
    for i,c in enumerate(('uv','uw','vw')):compare(k,c,pairs[k][i],r,c+'_')
    expected={c for i,c in enumerate(('uv','uw','vw')) if pairs[k][i][0]==4 and pairs[k][i][2]==0}
    assert set(r['excluded_by'].split())==expected, ('pair flags',k)
    assert not r['flag_extra_torsion'], ('extra torsion flag',k)
for r in er:
    k=key(r);compare(k,'e2b',e2[k][0],r,'e2b_')
    assert e2[k][0][0]==16, ('unexpected torsion',k)
    assert ('e2b' in r['excluded_by'].split())==(e2[k][0][2]==0), ('E2b flags',k)
    assert 'e2a' not in r['excluded_by'].split(), ('unexpected E2a exclusion',k)
remaining={k for k,vs in pairs.items() if not any(t==4 and hi==0 for t,lo,hi in vs)}
assert remaining==set(e2), 'E2b input set differs from independently computed remainder'
with (repo/'data/census/open_fibers_m151_250.csv').open() as f:
    saved_open={key(r) for r in csv.DictReader(f)}
assert saved_open=={k for k in remaining if e2[k][0][2]!=0}, 'Open fiber set differs'
(out/'pari-table-differences.json').write_text(json.dumps(diff,indent=2)+'\n')
print(f'{len(pairs)} pair fibers, {len(e2)} E2b fibers, {3*len(pairs)+len(e2)} curves, {len(diff)} differences')
assert not diff
