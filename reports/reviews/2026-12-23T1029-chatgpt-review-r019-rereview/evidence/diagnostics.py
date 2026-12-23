"""Run with PYTHONPATH pointing to the pinned snapshot's src directory."""
import sys
from fractions import Fraction
from fiber_curves import new_pari
from covering_qc import CoveringQC
from bseries import BSeries, compose_small
from local_heights import sigma_series
import covering_qc_series as cs

p = new_pari(10**9, 38)
if sys.argv[1] == 'entry':
    q = CoveringQC(p,101,4,'X_pm',11,prec=14,terms=18)
    print('initial module pari:',cs.pari)
    try:
        cs.run_qc_proved(q)
    except Exception as e:
        print(type(e).__name__,str(e))
    print('module pari afterwards:',cs.pari)
elif sys.argv[1] == 'quotient':
    cs.configure(p)
    g=BSeries(p,11,[p(0),p(1)],1,0)
    L=BSeries(p,11,[p('11+O(11^10)'),p(0)],10,1)
    lg=p('11+O(11^2)')
    print('quotient:',L.c[0]/lg)
    print('refine_for_k:',cs.refine_for_k(11,g,[L],[lg],0,1))
    print('compatible exact denominators 11,132 yield mod 121:',1,p.lift(p(11)/132+p('O(11^2)')))
elif sys.argv[1] == 'sigma':
    q=11
    E=p.ellinit([0,0,0,-1,1])
    print('p, a_p:',q,p.ellap(E,q))
    fn=p("(L,G,N)->my(z=truncate(L)+O('t^N)); z/'t*exp(-subst(truncate(G),'z,z))")
    short,long=[fn(*sigma_series(p,E,q,94,n),120) for n in (36,180)]
    u=BSeries(p,q,[p('11+O(11^150)'),p('121+O(11^150)'),p(0),p(0)],1,1)
    eps=cs.sigma_envelope(q,94)
    a,b=[compose_small(u,lambda n,s=s:s.polcoef(n),a_e=0,n_avail=119,a_s=-eps)
         for s in (short,long)]
    print('first unequal sigma coefficient:',next(n for n in range(119) if short.polcoef(n)!=long.polcoef(n)))
    print('n_stop:',a.neglected_from)
    print('difference valuation:',p.valuation(a.c[0]-b.c[0],q))
    print('reported precision:',p.padicprec(a.c[0],q))
elif sys.argv[1] == 'model':
    cs.configure(p)
    q=CoveringQC(p,101,4,'X_pm',11,prec=14)
    for i in (1,2):
        E=q.Em[i]; S,ch=cs.short_model(E); r=ch[1]
        a=p.ellpadics2(E,11,18); b=p.ellpadics2(S,11,24)
        f,g=p.ellpadicheight(E,11,18,q.G[i]); l=q.logG[i]
        print(i,'r',r,'v(cshort-cmin-r)',p.valuation(b-a-r,11),
              'v(g/logG^2+1)',p.valuation(g/l**2+1,11),
              'logG relative precision',p.padicprec(l,11)-p.valuation(l,11))
