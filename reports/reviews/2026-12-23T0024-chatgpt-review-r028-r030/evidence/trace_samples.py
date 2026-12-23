"""Compare apgen to PARI ellap on deterministic windows for all certified rows and six E2b rows."""
import csv, json, subprocess
from cypari2 import Pari
import lcert
from independent_models import p,model
def rows(path):
    with open(path) as f: return list(csv.DictReader(f))
r=rows('data/lvalues/lcert_c18_e2b_m101_150.csv')
r += [x for x in rows('data/lvalues/lcert_c18_batch2_m151_250.csv') if x['certified']=='True']
total=0
for row in r:
    m,n,c=int(row['m']),int(row['n']),row['curve']; B=int(row['terms'])
    E=p.ellminimalmodel(model(m,n,c))
    head=[lcert.build_apgen(),*lcert.short_model_roots(p,E),str(E[9]),str(E[10]),str(int(p.elltors(E)[0]))]
    sp=sorted({2,3}|{int(z) for z in p.factor(abs(int(E[11])))[0]})
    tail=[v for z in sp for v in (str(z),str(int(p.ellap(E,z))))]
    checked=0; mismatches=[]
    for frac in (0,1,2,3,4):
        lo=max(2,1+(B-1000)*frac//4); hi=min(B,lo+999)
        data=subprocess.run(head+[str(lo),str(hi)]+tail,check=True,capture_output=True,text=True)
        got=list(map(int,data.stdout.split()))
        primes=list(map(int,p.primes([lo,hi])))
        if len(got)!=len(primes): raise RuntimeError('length')
        for q,a in zip(primes,got):
            expected=int(p.ellap(E,q)); checked+=1
            if a!=expected: mismatches.append([q,a,expected])
    total+=checked
    print(json.dumps(dict(m=m,n=n,curve=c,checked=checked,mismatches=mismatches)),flush=True)
print('total',total)
