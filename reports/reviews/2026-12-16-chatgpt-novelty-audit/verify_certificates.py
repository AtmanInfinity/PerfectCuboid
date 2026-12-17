#!/usr/bin/env python3
"""Verify the bundled rank-zero certificates without importing the generator."""
import csv, json, math, sys
from itertools import product

def factors(n):
    n=abs(n); result=set(); d=2
    while d*d<=n:
        if n%d==0:
            result.add(d)
            while n%d==0: n//=d
        d+=1
    if n>1: result.add(n)
    return result

def localclass(n,p):
    assert n!=0
    v=0
    while n%p==0:
        n//=p; v+=1
    if p==2:
        # Unit classes encoded by the sign and the factor 5 modulo 8.
        return ((v%2)<<2) + {1:0,3:1,5:2,7:3}[n%8]
    return ((v%2)<<1) + (pow(n%p,(p-1)//2,p)!=1)

def all_divisors(ps):
    return [math.prod(p for p,b in zip(sorted(ps),bits) if b)
            for bits in product((0,1),repeat=len(ps))]

def verify(c):
    m,n=c["m"],c["n"]
    assert m>n>0 and math.gcd(m,n)==1 and (m-n)%2==1
    B,A=(m-n)**4,(m+n)**4
    e=[0,B,A]
    S=[factors(B)|factors(A), factors(B)|factors(A-B),
       factors(A)|factors(A-B)]
    places={2}|set.union(*S)
    assert set(map(int,c["local_generators"]))==places
    images={}
    for p in places:
        basis=[]
        for kind,arg in c["local_generators"][str(p)]:
            if kind=="torsion":
                r=e[arg]
                vals=[r-s if j!=arg else math.prod(r-t for k,t in enumerate(e) if k!=arg)
                      for j,s in enumerate(e)]
            else:
                assert kind=="x"
                vals=[arg-r for r in e]
                assert all(vals) and localclass(math.prod(vals),p)==0
            basis.append(tuple(localclass(x,p) for x in vals))
        image={(0,0,0)}
        for b in basis:
            image |= {tuple(x^y for x,y in zip(a,b)) for a in image}
        # |E(Q_p)/2E(Q_p)| is 8 at 2, 4 at odd p, since E[2] is split.
        assert len(image)==(8 if p==2 else 4)
        images[p]=image
    survivors=set()
    for d0 in all_divisors(S[0]):
        for d1abs in all_divisors(S[1]):
            d2abs=math.prod(factors(d0)^factors(d1abs))
            if not factors(d2abs)<=S[2]: continue
            for sign in (1,-1):
                d=(d0,sign*d1abs,sign*d2abs)
                if all(tuple(localclass(x,p) for x in d) in images[p] for p in places):
                    survivors.add(d)
    assert len(survivors)==4 and survivors==set(map(tuple,c["selmer_classes"]))
    # Good reduction injects rational torsion at odd p.
    bound=0
    for p,N in c["good_reductions"]:
        assert p in factors(p) and len(factors(p))==1 and p%2 and (A*B*(A-B))%p
        count=p+1
        for x in range(p):
            v=x*(x-B)*(x-A)%p
            if v: count += 1 if pow(v,(p-1)//2,p)==1 else -1
        assert count==N
        bound=math.gcd(bound,N)
    assert bound and bound & (bound-1)==0
    # No rational 2-torsion point is divisible by 2.
    def sq(x): return x>=0 and math.isqrt(x)**2==x
    assert not any(all(sq(r-s) for s in e if s!=r) for r in e)
    assert c["certified"]==1 and c["rank_upper"]==0 and c["torsion_upper"]==4

def main():
    with open("certificates.jsonl") as f: certs=[json.loads(s) for s in f]
    for c in certs: verify(c)
    with open("certified.csv",newline="") as f:
        pairs={(int(r["m"]),int(r["n"])) for r in csv.DictReader(f)}
    assert len(certs)==len(pairs) and pairs=={(c["m"],c["n"]) for c in certs}
    with open("excluded.csv",newline="") as f:
        claimed={(int(r["m"]),int(r["n"])) for r in csv.DictReader(f)}
    with open("census.json") as f:
        census={tuple(map(int,k.split(","))) for k in json.load(f)}
    assert pairs <= claimed <= census
    print("Verified",len(certs),"rank-zero, torsion-four certificates.")
if __name__=="__main__": main()
