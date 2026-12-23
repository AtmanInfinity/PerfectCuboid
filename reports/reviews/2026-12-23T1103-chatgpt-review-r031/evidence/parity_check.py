import csv,collections
from pathlib import Path
from fiber_curves import new_pari
from lcert_census import curve_for
p=new_pari(10**8,38);f=Path(__file__).parent/'snapshot/data/census/parity_triage_m101_150.csv'
signs=collections.defaultdict(list)
for r in csv.DictReader(f.open()):
 m,n,c=int(r['m']),int(r['n']),r['curve']
 E=curve_for(p,m,n,c);w=int(p.ellrootno(E))
 assert w==int(r['root_number']),(m,n,c,w)
 signs[m,n].append(w)
print('curves',sum(map(len,signs.values())),'negative',sum(w==-1 for v in signs.values() for w in v))
print('all negative fibers',sorted(k for k,v in signs.items() if len(v)==8 and all(w==-1 for w in v)))
