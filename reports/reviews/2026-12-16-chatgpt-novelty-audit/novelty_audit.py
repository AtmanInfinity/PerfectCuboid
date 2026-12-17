#!/usr/bin/env python3
"""Independent 2-descent upper bounds for split cuboid E3. Python 3, stdlib only."""
import csv, json, math, sys
from functools import lru_cache
from itertools import product

@lru_cache(None)
def primes(n):
    n = abs(n)
    out = set()
    d = 2
    while d*d <= n:
        if n % d == 0:
            out.add(d)
            while n % d == 0: n //= d
        d += 1 if d == 2 else 2
    if n > 1: out.add(n)
    return frozenset(out)

def divisors(ps):
    ds = [1]
    for p in sorted(ps): ds += [d*p for d in ds]
    return ds

@lru_cache(None)
def sc(x,p):
    if not x: raise ValueError("zero squareclass")
    v = 0
    while x % p == 0:
        x //= p
        v ^= 1
    if p == 2:
        return (v << 2) | {1:0,3:1,5:2,7:3}[x%8]
    return (v << 1) | int(pow(x%p,(p-1)//2,p) != 1)

def local_image(roots,p):
    # The Kummer map is a homomorphism. A subgroup of the known full
    # cardinality must be the entire image. Every generator is a witnessed
    # local point, using the Q_p square criterion.
    zero = (0,0,0)
    group = {zero}
    generators = []
    target = 8 if p == 2 else 4
    def add(t, witness):
        nonlocal group
        if t not in group:
            generators.append(witness)
            group |= {tuple(a^b for a,b in zip(g,t)) for g in list(group)}
    for i,r in enumerate(roots):
        vals = [r-s if j!=i else math.prod(r-t for k,t in enumerate(roots) if k!=i)
                for j,s in enumerate(roots)]
        add(tuple(sc(v,p) for v in vals), ["torsion",i])
    if len(group) == target: return group,generators
    diffs = [abs(a-b) for a in roots for b in roots if a!=b]
    maxv = 0
    for d in diffs:
        v=0
        while d%p==0: d//=p; v+=1
        maxv=max(maxv,v)
    units = list(range(1, min(p,33))) if p != 2 else [1,3,5,7]
    units = list(dict.fromkeys(units + [-u for u in units]))
    # x integer gives a Q_p point if f(x) is a local square.
    def candidates():
        yield from range(-32,65)
        for k in range(maxv+5):
            pk=p**k
            for r in roots:
                for u in units: yield r+pk*u
    for x in candidates():
        ds = [x-r for r in roots]
        if 0 in ds: continue
        if sc(math.prod(ds),p) != 0: continue
        add(tuple(sc(d,p) for d in ds),["x",x])
        if len(group)==target: return group,generators
    raise ArithmeticError(f"could not span local image at {p}: {len(group)}")

def count_mod_p(B,A,p):
    return p+1+sum(0 if (z:=x*(x-B)*(x-A)%p)==0 else
                    (1 if pow(z,(p-1)//2,p)==1 else -1) for x in range(p))

def audit(m,n,details=False):
    assert m>n>0 and math.gcd(m,n)==1 and (m-n)%2
    B,A=(m-n)**4,(m+n)**4
    roots=(0,B,A)
    s1=primes(B)|primes(A)
    s2=primes(B)|primes(A-B)
    s3=primes(A)|primes(A-B)
    ps=sorted({2}|s1|s2|s3)
    images={}
    witnesses={}
    for p in ps:
        images[p],witnesses[p]=local_image(roots,p)
    survivors=[]
    for d1 in divisors(s1):
        f1=primes(d1)
        for d2abs in divisors(s2):
            f3=f1 ^ primes(d2abs)
            if not f3 <= s3: continue
            d3abs=math.prod(f3)
            for sign in (1,-1):
                ds=(d1,sign*d2abs,sign*d3abs)
                if all(tuple(sc(d,p) for d in ds) in images[p] for p in ps):
                    survivors.append(ds)
    size=len(survivors)
    if size<4 or size&(size-1): raise ArithmeticError(f"invalid Selmer size {size}")
    # Good reduction at odd primes bounds rational torsion by injection.
    g=0
    orders=[]
    for p in [3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113,127,131,137,139,149,151,157,163,167,173,179,181,191,193,197,199]:
        if B*A*(A-B)%p==0: continue
        N=count_mod_p(B,A,p)
        orders.append((p,N))
        g=math.gcd(g,N)
        if g and g & (g-1) == 0 and g <= 16: break
    def square(z):
        return z >= 0 and math.isqrt(z)**2 == z
    has_half = any(all(square(r-s) for s in roots if s != r) for r in roots)
    tors_bound = 4 if g and g & (g-1) == 0 and not has_half else g
    result={"m":m,"n":n,"selmer_size":size,"rank_upper":size.bit_length()-3,
            "torsion_upper":tors_bound,"certified":int(size==4 and tors_bound==4)}
    if details:
        result.update({"selmer_classes":survivors,"local_generators":witnesses,"good_reductions":orders})
    return result

def main():
    if len(sys.argv)>1 and sys.argv[1]=="test":
        for m,n in [(2,1),(3,2),(5,2),(101,6),(101,2)]:
            print(audit(m,n,True),flush=True)
        return
    with open("census.json") as f: census=json.load(f)
    fields=["m","n","selmer_size","rank_upper","torsion_upper","certified"]
    with open("audit_all.csv","w",newline="") as out, \
         open("certificates.jsonl","w") as cert, \
         open("certified.csv","w",newline="") as subset:
        writer=csv.DictWriter(out,fields,extrasaction="ignore")
        good=csv.DictWriter(subset,fields,extrasaction="ignore")
        writer.writeheader(); good.writeheader()
        for key in census:
            m,n=map(int,key.split(","))
            result=audit(m,n)
            writer.writerow(result)
            if result["certified"]:
                good.writerow(result)
                result=audit(m,n,True)
                cert.write(json.dumps(result,separators=(",",":"))+"\n")
    with open("excluded.csv",newline="") as f:
        claimed={(int(r["m"]),int(r["n"])) for r in csv.DictReader(f)}
    with open("certified.csv",newline="") as f:
        verified={(int(r["m"]),int(r["n"])) for r in csv.DictReader(f)}
    print("Claimed:",len(claimed),"independently certified:",len(verified),
          "outside claim:",len(verified-claimed))
if __name__=="__main__": main()
