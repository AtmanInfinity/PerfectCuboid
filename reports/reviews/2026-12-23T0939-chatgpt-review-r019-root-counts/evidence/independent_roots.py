"""Independent truncated-series cross-check. Does not import covering_qc_series.
Uses the historical evaluator at two larger precisions; bounds beyond the truncation
are NOT certified by this script. Root counts below are for the truncated polynomials.
"""
from fiber_curves import new_pari
from covering_qc import CoveringQC,build_W_targets
from collections import Counter
P=new_pari(10**9,38); p=11
q=CoveringQC(P,101,4,'X_pm',p,prec=40,terms=18)
targets,_=build_W_targets(P,101,4,q.E1m,q.ch1,q.E2m,q.ch2,q.c,q.roots,q.k_pair[0],p,40)
def val(x):
    if x==0: return 10**6
    return int(P.valuation(x,p))
def shifted(c,a,j):
    return [sum((c[k]*P.binomial(k,n)*P(a)**(k-n) for k in range(n,len(c))),P(0))*p**(j*n) for n in range(len(c))]
def count(c):
    found=[]
    def walk(a,j):
        h=shifted(c,a,j)
        v=min(map(val,h))
        indices=[i for i,x in enumerate(h) if val(x)==v]
        last=max(indices)
        if last==0: return
        if last==1:
            found.append((a,j)); return
        if j==6: raise RuntimeError(('unresolved',a,j,last))
        for d in range(p): walk(a+d*p**j,j+1)
    walk(0,0)
    return found
for N in (36,60):
    T=P('T')+P(f'O(T^{N})')
    X=P(2)+P(f'O({p}^40)')+P(p)*T
    Y=P.sqrt(P.subst(q.f,'x',X))
    if int(P.valuation(Y.polcoef(0)-P.sqrt(P.subst(q.f,'x',2)+P('O(11^40)')),p))<1: Y=-Y
    rho,L1,L2=q.eval_rho_and_logs(X,Y,q.k_pair[0])
    out=[]
    for tau in targets:
        g=rho-tau
        c=[g.polcoef(k) for k in range(N-4)]
        roots=count(c)
        out.append(len(roots))
    print('N',N,'targets',len(targets),'root-count histogram',dict(sorted(Counter(out).items())),'total',sum(out),flush=True)
