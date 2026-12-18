#!/usr/bin/env python3
"""Independent verifier for rank-zero/torsion-four certificates; stdlib only."""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def prime_divisors(n):
    n=abs(n); out=[]; d=2
    while d<=n:
        if n%d==0:
            out.append(d)
            while n%d==0: n//=d
        d+=1
    return out

def classes_from_square_root(b, negatives):
    r=math.isqrt(b)
    assert r*r==b
    out={1}
    for p in prime_divisors(r): out |= {x*p for x in out}
    return out|{-x for x in out} if negatives else out

@lru_cache(None)
def prime(p):
    return p>=2 and all(p%d for d in range(2,math.isqrt(p)+1))

def has_projective_square(d,a,e,q):
    # q is a power of two or an odd prime denoting a test mod q².
    if q%2==0:
        assert q>=2 and q&(q-1)==0
        squares={i*i%q for i in range(q)}
        return any((d*pow(t,4,q)+a*t*t+e)%q in squares or
                   (d+a*t*t+e*pow(t,4,q))%q in squares for t in range(q))
    assert prime(q)
    p=q
    sq={i*i%p for i in range(p)}
    # The point at infinity in the v=1 affine chart is (u,v)=(1,0).
    # Its lifts have f(1,p*k)=d mod p².
    if d%p in sq and (d%p!=0 or d%(p*p)==0):
        return True
    # f(t,1) at residues t mod p. If f is zero mod p,
    # a nonzero derivative permits a lift to zero mod p².
    for t in range(p):
        value=((d*t*t+a)*t*t+e)
        residue=value%p
        if residue and residue in sq: return True
        if residue==0 and (value%(p*p)==0 or (4*d*t*t*t+2*a*t)%p!=0):
            return True
    return False

def verify(c):
    m,n=c['m'],c['n']
    assert m>n>0 and math.gcd(m,n)==1 and (m-n)%2==1
    u,v,w=m*m-n*n,2*m*n,m*m+n*n
    a=v*v+w*w; b=(v*w)**2
    ap=-2*a; bp=u**4
    assert a*a-4*b==bp
    for i,aa,bb,signed in ((1,a,b,True),(2,ap,bp,False)):
        good=c[f'alpha{i}_allowed']; bad=c[f'alpha{i}_excluded']
        ds=good+[d for d,q in bad]
        assert len(ds)==len(set(ds))
        assert set(ds)==classes_from_square_root(bb,signed)
        for d,q in bad:
            assert bb%d==0
            assert not has_projective_square(d,aa,bb//d,q),(m,n,i,d,q)
    # Upper bound by cardinalities of the two isogeny descent images.
    assert len(c['alpha1_allowed'])*len(c['alpha2_allowed'])==4
    assert c['rank_upper']==0
    # Independently count reductions of E0' and bound its rational torsion.
    counts=c['good_prime_counts']; assert len({p for p,_ in counts})>=2
    for p,expected in counts:
        assert prime(p) and p>2 and (bp*(ap*ap-4*bp))%p
        squares={i*i%p for i in range(p)}
        actual=1
        for x in range(p):
            y2=(x*(x*x+ap*x+bp))%p
            actual += 1 if y2==0 else 2 if y2 in squares else 0
        assert actual==expected,(p,actual,expected)
    candidates=set(prime_divisors(counts[0][1]))|{counts[0][0]}
    bound=1
    for ell in candidates:
        valuations=[]
        for p,order in counts:
            if p==ell: continue
            v_ell=0
            while order%ell==0: order//=ell; v_ell+=1
            valuations.append(v_ell)
        bound*=ell**min(valuations)
    # Halving a 2-torsion point on the split cubic requires both root
    # differences to be squares. Only the largest root can qualify;
    # its differences are (w+v)^2 and 4wv.
    assert math.isqrt(w*v)**2 != w*v
    while bound%8==0: bound//=2
    assert bound==4 and c['torsion_order_upper']==4
    # E0' already has four rational points of order dividing two.
    assert len({0,(w-v)**2,(w+v)**2})==3

def main():
    paths=[Path(x) for x in sys.argv[1:]] or sorted(Path(__file__).parent.glob('*_certificates.json'))
    total=0
    for p in paths:
        data=json.loads(p.read_text())
        for c in data: verify(c)
        print(p.name,len(data),'PASS')
        total+=len(data)
    assert total>0
    print('Certificates verified:',total)

if __name__=='__main__': main()
