import csv, math, random, json
from cypari2 import Pari
from sympy import factorint
from lcert_census import curve_for
p=Pari(); p.allocatemem(400000000,1500000000)
def roots_model(roots):
    a,b,c=roots
    return p.ellinit([0,-a-b-c,0,a*b+a*c+b*c,-a*b*c])
def model(m,n,c):
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    if c=='e2b': return roots_model([-V*V*W*W,-U*U*W*W,-U*U*V*V])
    if c in ('uv','uw','vw'):
        A,B={'uv':(U,V),'uw':(U,W),'vw':(V,W)}[c]
        return roots_model([0,(A-B)**2,(A+B)**2])
    if c in ('e_plus','e_minus'):
        R=U+V if c=='e_plus' else U-V
        return roots_model([2*W*R,-2*W*R,W*W+R*R])
    d=math.prod(int(q) for q,e in factorint(2*U*V).items() if e%2)
    return roots_model([0,-d*(U-V)**2,d*(U+V)**2] if c=='e_tr' else [0,d*(U-V)**2,-d*(U+V)**2])
def inv(E):
    E=p.ellminimalmodel(E)
    return tuple(int(E[i]) for i in (9,10,11))
def rows(path):
    with open(path,newline='') as f: return list(csv.DictReader(f))
eight=[(101,4),(107,28),(113,58),(113,80),(116,37),(127,46),(134,49),(139,28)]
names=['uv','uw','vw','e_plus','e_minus','e_tr','e_tr_m1','e2b']
table={(int(r['m']),int(r['n']),r['curve']):r for r in rows('data/census/parity_triage_m101_150.csv')}
sample=[(*mn,c) for mn in eight for c in names]
sample+=random.Random(20261223).sample(sorted(set(table)-set(sample)),24)
out=[]
for m,n,c in sample:
    E=model(m,n,c)
    same=inv(E)==inv(curve_for(p,m,n,c))
    w=int(p.ellrootno(E)); N=int(p.ellglobalred(E)[0]); t=int(p.elltors(E)[0])
    r=table[m,n,c]
    out.append(dict(m=m,n=n,curve=c,root=w,conductor=N,torsion=t,model_matches=same,
                    stored_matches=(w==int(r['root_number']) and N==int(r['conductor']) and t==int(r['torsion']))))
    print(m,n,c,w,N,t,same,out[-1]['stored_matches'],flush=True)
with open('../out/evidence/curve-checks.json','w') as f: json.dump(out,f,indent=2)
print('eight all negative',all(r['root']==-1 for r in out[:64]),'all match',all(r['model_matches'] and r['stored_matches'] for r in out))
for r in rows('data/lvalues/lcert_c18_e2b_m101_150.csv'):
    m,n=int(r['m']),int(r['n']); E=model(m,n,'e2b')
    print('E2b',m,n,'model',inv(E)==inv(curve_for(p,m,n,'e2b')),'N',int(p.ellglobalred(E)[0]),'w',int(p.ellrootno(E)),'tors',p.elltors(E)[0],flush=True)
