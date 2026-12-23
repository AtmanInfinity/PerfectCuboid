import collections
import covering_qc_series as cs
from bseries import shift
from fiber_curves import new_pari
P=new_pari(10**9,38); orig=cs.refine_for_k; precisions=collections.Counter()
def wrap(p,g,Ls,logGs,a,j,*args,**kw):
    out=orig(p,g,Ls,logGs,a,j,*args,**kw)
    aa,jj,ks=out
    for L,lg in zip(Ls,logGs):
        h=shift(L,aa,jj)
        kv=h.c[0]/lg
        pr=P.padicprec(kv,p)
        precisions[str(pr)]+=1
    return out
cs.refine_for_k=wrap
for kind,n,prec,x in [('ordinary',18,30,2),('weierstrass',40,40,4)]:
    precisions.clear();cs.configure(P,n,prec)
    r=getattr(cs,kind+'_disk')(101,4,'X_pm',11,x)
    print(kind,'quotient precision histogram',dict(precisions),flush=True)
