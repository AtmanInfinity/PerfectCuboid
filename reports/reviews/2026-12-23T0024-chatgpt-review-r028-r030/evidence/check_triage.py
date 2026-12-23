import csv,math,collections,json
from independent_models import p,model
from lcert import terms_for
def rows(path):
    with open(path) as f: return list(csv.DictReader(f))
r=rows('data/census/parity_triage_m101_150.csv')
groups=collections.defaultdict(list)
for x in r: groups[int(x['m']),int(x['n'])].append(x)
expected={(int(x['m']),int(x['n'])) for x in rows('data/census/jobs/undecided_after_r029_m101_150.csv')}
print('groups',len(groups),'rows',len(r),'same fibers',set(groups)==expected,'group lengths',sorted(set(map(len,groups.values()))))
errors=[]; eligible=[]
for (m,n),group in sorted(groups.items()):
    E=p.ellminimalmodel(model(m,n,'e2b'))
    w=int(p.ellrootno(E)); N=int(p.ellglobalred(E)[0]); tors=p.elltors(E)
    x=next(x for x in group if x['curve']=='e2b')
    B=terms_for(N,1e-3)
    if (w,N,int(tors[0]),B)!=(int(x['root_number']),int(x['conductor']),int(x['torsion']),int(x['terms_needed'])):
        errors.append([m,n,w,N,str(tors),B])
    if w==1 and int(tors[0])==16 and B<=4*10**9: eligible.append([m,n])
print('e2b errors',errors,'eligible',eligible)
print('negative rows',sum(x['root_number']=='-1' for x in r))
print('all negative fibers',sorted(k for k,g in groups.items() if all(x['root_number']=='-1' for x in g)))
print('sample BSD floors',[(x['m'],x['n'],x['curve'],x['bsd_floor'],x['best_abs_S']) for x in r if x['best_abs_S']][:5])
