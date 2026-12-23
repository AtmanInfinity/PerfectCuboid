import csv,json,subprocess,time
from independent_models import p,model
import lcert
with open('data/lvalues/lcert_c18_batch2_m151_250.csv') as f:
    rows=[r for r in csv.DictReader(f) if r['certified']=='True'][:9]
for r in rows:
    m,n,c=int(r['m']),int(r['n']),r['curve']; E=p.ellminimalmodel(model(m,n,c))
    head=[lcert.build_apgen(),*lcert.short_model_roots(p,E),str(E[9]),str(E[10]),str(int(p.elltors(E)[0]))]
    sp=sorted({2,3}|{int(z) for z in p.factor(abs(int(E[11])))[0]})
    tail=[v for z in sp if z<=2000000 for v in (str(z),str(int(p.ellap(E,z))))]
    data=subprocess.run(head+['2','2000000']+tail,check=True,capture_output=True,text=True)
    actual=list(map(int,data.stdout.split()))
    reference=list(map(int,p('(E)->my(v=List()); forprime(l=2,2000000,listput(v,ellap(E,l))); Vec(v)')(E)))
    mismatches=sum(a!=b for a,b in zip(actual,reference))+abs(len(actual)-len(reference))
    print(json.dumps(dict(m=m,n=n,curve=c,primes=len(actual),mismatches=mismatches)),flush=True)
