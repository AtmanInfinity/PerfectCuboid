import collections
import covering_qc_series as cs
from fiber_curves import new_pari
p=new_pari(10**9,38)
orig=cs.compose_small
seen=collections.Counter()
def wrapped(u,fn,*args,**kw):
    ae=kw.get('a_e', args[0] if args else 1)
    drop=kw.get('drop_constant',False)
    result=orig(u,fn,*args,**kw)
    seen[(str(u.s),str(u.b),ae,drop,result.neglected_from,cs.N,cs.PREC)]+=1
    return result
cs.compose_small=wrapped
for kind,n,prec,x in [('ordinary',18,30,2),('weierstrass',40,40,4)]:
    cs.configure(p,n,prec)
    r=getattr(cs,kind+'_disk')(101,4,'X_pm',11,x)
    print(kind,'targets',len(r['targets']),'unproved',sum(t['classes'] is None or t['bound'] is None for t in r['targets']),
          'different',sum(not t['same'] for t in r['targets']),'envelope',r['envelope'],flush=True)
for k,n in sorted(seen.items(),key=str): print(k,n)
