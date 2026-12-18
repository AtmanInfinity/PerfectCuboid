#!/usr/bin/env python3
"""Audit ABC applications to cuboids. Python 3, standard library only."""
import csv
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent

@lru_cache(None)
def primes(n):
    if n < 1:
        raise ValueError("positive integers required")
    out = set()
    d = 2
    while d * d <= n:
        if n % d == 0:
            out.add(d)
            while n % d == 0:
                n //= d
        d = 3 if d == 2 else d + 2
    if n > 1:
        out.add(n)
    return frozenset(out)

def radical(*ns):
    return math.prod(set().union(*(primes(n) for n in ns)))

def square(n):
    r = math.isqrt(n)
    return r if r*r == n else None

def check_gcd_lemma(limit=100):
    # Independent test on primitive integer boxes with integral space diagonal.
    # A face need not be integral for the first two identities.
    boxes = face_tests = 0
    for a in range(1, limit+1):
        for b in range(a, limit+1):
            for c in range(b, limit+1):
                if math.gcd(a, math.gcd(b,c)) != 1:
                    continue
                g = square(a*a+b*b+c*c)
                if g is None:
                    continue
                boxes += 1
                hs = [math.gcd(x,g) for x in (a,b,c)]
                assert all(math.gcd(hs[i],hs[j]) == 1
                           for i in range(3) for j in range(i))
                assert g % math.prod(hs) == 0
                assert min(hs)**3 <= g
                for x, y, z, h in ((a,b,c,hs[0]),(b,a,c,hs[1]),(c,a,b,hs[2])):
                    f = square(y*y+z*z)
                    if f is None:
                        continue
                    face_tests += 1
                    assert math.gcd(x,f) == h
                    u,v,w = x//h, f//h, g//h
                    assert u*u+v*v == w*w
                    assert math.gcd(u,v) == math.gcd(u,w) == math.gcd(v,w) == 1
    return {"limit_each_edge":limit, "primitive_boxes_with_integer_space_diagonal":boxes,
            "integral_opposite_face_triangles_checked":face_tests}

def run():
    source = ROOT / "euler_bricks.csv"
    rows = list(csv.DictReader(source.open(newline="")))
    triangles = []
    for row in rows:
        a,b,c = (int(row[k]) for k in ("odd_edge","even_edge_1","even_edge_2"))
        ab,ac,bc = (int(row[k]) for k in ("d_ab","d_ac","d_bc"))
        assert math.gcd(a,math.gcd(b,c)) == 1
        assert (a*a+b*b, a*a+c*c, b*b+c*c) == (ab*ab,ac*ac,bc*bc)
        assert square(a*a+b*b+c*c) is None
        for label,x,y,z in (("ab",a,b,ab),("ac",a,c,ac),("bc",b,c,bc)):
            h = math.gcd(x,y)
            u,v,w = x//h,y//h,z//h
            assert math.gcd(u,v) == math.gcd(u,w) == math.gcd(v,w) == 1
            r = radical(u,v,w)
            q = math.log(w*w)/math.log(r)
            triangles.append({"a":a,"b":b,"c":c,"face":label,"u":u,"v":v,"w":w,
                              "rad_uvw":r,"quality":q})
    ordered = sorted(triangles, key=lambda t:t["quality"], reverse=True)
    with (ROOT / "face_quality.csv").open("w",newline="") as f:
        out = csv.DictWriter(f,fieldnames=triangles[0].keys())
        out.writeheader()
        out.writerows(triangles)
    thresholds = {}
    for p,d in ((1,1),(21,20),(11,10),(6,5),(4,3)):
        # Exact comparison q > p/d, no floating-point decisions.
        thresholds[f"{p}/{d}"] = sum((t["w"]**2)**d > t["rad_uvw"]**p for t in triangles)
    summary = {"input_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
               "brick_rows":len(rows), "face_triangle_observations":len(triangles),
               "distinct_normalized_triangles":len({(min(t["u"],t["v"]),max(t["u"],t["v"]),t["w"]) for t in triangles}),
               "quality_strictly_above":thresholds,
               "highest_quality":ordered[:5], "gcd_lemma_test":check_gcd_lemma()}
    (ROOT / "audit_results.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))

if __name__ == "__main__":
    run()
