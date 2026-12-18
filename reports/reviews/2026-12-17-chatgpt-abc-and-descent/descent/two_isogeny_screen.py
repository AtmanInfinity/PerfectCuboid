#!/usr/bin/env python3
"""Exact local 2-isogeny upper bounds for master-tuple E3 ranks."""
import argparse
import csv
import json
import math
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def factors(n):
    n=abs(n); out=[]; p=2
    while p*p<=n:
        if n%p==0:
            out.append(p)
            while n%p==0: n//=p
        p=3 if p==2 else p+2
    if n>1: out.append(n)
    return tuple(out)

def squarefree_divisors(n, signed):
    ds=[1]
    for p in factors(n): ds += [d*p for d in ds]
    if signed: ds += [-d for d in ds]
    return sorted(ds)

MODULI=(8,16,32,64,128,256,512,1024)
SQUARES={q:{i*i%q for i in range(q)} for q in MODULI}

def locally_possible(d,a,b,q):
    # Primitive (u,v) has a unit coordinate modulo each prime power q.
    # In the unit-v chart N²=d*t^4+a*t²+b/d.
    # In the unit-u chart N²=d+a*t²+(b/d)*t^4.
    e=b//d
    squares=SQUARES[q]
    d%=q; a%=q; e%=q
    for t in range(q):
        t2=t*t%q
        t4=t2*t2%q
        if (d*t4+a*t2+e)%q in squares or (d+a*t2+e*t4)%q in squares:
            return True
    return False

@lru_cache(None)
def odd_local_possible(d,a,b,p):
    # On P^1(F_p) use (t,1), plus (1,0). A nonsingular square
    # value, a simple root, or a singular root vanishing mod p²
    # is necessary for a Q_p point. The last condition is conservative.
    e=b//d
    dm,am,em=d%p,a%p,e%p
    if dm and pow(dm,(p-1)//2,p)==1: return True
    if dm==0 and d%(p*p)==0: return True
    for t in range(p):
        t2=t*t
        val=(d*t2*t2+a*t2+e)%(p*p)
        v=val%p
        if v:
            if pow(v,(p-1)//2,p)==1: return True
        elif (4*d*t*t*t+2*a*t)%p or val==0:
            return True
    return False

def alpha_upper(a,b,signed,bad_primes):
    good=[]; excluded=[]
    for d in squarefree_divisors(b,signed):
        for q in MODULI:
            if not locally_possible(d,a,b,q):
                excluded.append([d,q]); break
        else:
            for p in bad_primes:
                if p==2: continue
                if not odd_local_possible(d,a,b,p):
                    excluded.append([d,p]); break
            else: good.append(d)
    return good,excluded

def torsion_bound(a,b):
    # E': x(x²+a x+b). Count at distinct good odd primes >=5.
    disc=16*b*b*(a*a-4*b)
    counts=[]
    for p in (5,7,11,13,17,19,23,29,31,37,41,43):
        if disc%p==0: continue
        squares={i*i%p for i in range(p)}
        n=1
        for x in range(p):
            y2=(x*(x*x+a*x+b))%p
            n += 1 if y2==0 else 2 if y2 in squares else 0
        counts.append([p,n])
        if len(counts)==4: break
    if len(counts)<2: return None,counts
    # For each possible torsion prime ell, use good primes p != ell.
    # Every prime in a torsion order must divide the first count or be its p.
    candidates=set(factors(counts[0][1]))|{counts[0][0]}
    bound=1
    for ell in candidates:
        vals=[]
        for p,n in counts:
            if p==ell: continue
            v=0
            while n%ell==0: v+=1; n//=ell
            vals.append(v)
        bound *= ell**min(vals)
    return bound,counts

def screen(m,n,full=False):
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    a=V*V+W*W; b=V*V*W*W
    # E0: y²=x(x+V²)(x+W²), E0' its 2-isogenous partner.
    # Square factors in the coefficient are retained for descent.
    ap=-2*a; bp=(W*W-V*V)**2
    bad_primes=sorted(set(factors(U))|set(factors(V))|set(factors(W))|{2})
    g1,e1=alpha_upper(a,b,True,bad_primes)
    g2,e2=alpha_upper(ap,bp,False,bad_primes)
    prod=len(g1)*len(g2)
    assert prod>=4 and prod&(prod-1)==0, (m,n,g1,g2)
    rank_upper=prod.bit_length()-1-2
    bound,counts=torsion_bound(ap,bp) if rank_upper==0 else (None,[])
    # E3=E0' has roots 0,(W-V)^2,(W+V)^2. A rational point of
    # order 4 exists iff WV is a rational square (halving 2-torsion).
    # Without 4-torsion the 2-primary subgroup has order at most 4.
    if bound is not None and math.isqrt(W*V)**2 != W*V:
        while bound % 8 == 0: bound //= 2
    result={"m":m,"n":n,"alpha1_upper":len(g1),"alpha2_upper":len(g2),
            "rank_upper":rank_upper,"torsion_order_upper":bound,
            "exclude_fiber_candidate":rank_upper==0 and bound==4}
    if full: result.update({"alpha1_allowed":g1,"alpha1_excluded":e1,
                            "alpha2_allowed":g2,"alpha2_excluded":e2,
                            "good_prime_counts":counts})
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--start",type=int,default=101)
    parser.add_argument("--end",type=int,default=150)
    parser.add_argument("--out",default="screen.csv")
    parser.add_argument("--certificates")
    args=parser.parse_args()
    results=[]
    for m in range(args.start,args.end+1):
        for n in range(1,m):
            if math.gcd(m,n)==1 and (m-n)%2:
                results.append(screen(m,n,bool(args.certificates)))
    fields=["m","n","alpha1_upper","alpha2_upper","rank_upper","torsion_order_upper","exclude_fiber_candidate"]
    with open(args.out,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
        w.writeheader(); w.writerows(results)
    if args.certificates:
        Path(args.certificates).write_text(json.dumps(
            [r for r in results if r["exclude_fiber_candidate"]],separators=(",",":"))+"\n")
    print(json.dumps({"fibers":len(results),"rank0":sum(r["rank_upper"]==0 for r in results),
                     "rank0_tors4":sum(r["exclude_fiber_candidate"] for r in results)},indent=2))

if __name__=="__main__": main()
