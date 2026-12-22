"""Audit the supplied snapshot. Run: PYTHONPATH=REPO/src python3 audit.py REPO OUT
Outputs JSON with per-fiber records and a deterministic R-023 sample.
Requires only Python 3 for the core checks.
"""
import csv, hashlib, json, math, random, sys, multiprocessing as mp
from pathlib import Path
ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))
from covering_census import verify_covering_classes, covering_curve_roots
from fiber_status import collect, summary
from descent_cert import certify_isogeny_graph_2selmer, verify_isogeny_graph_certificate

def rows(p):
    with (ROOT / p).open(newline="") as f:
        return list(csv.DictReader(f))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")
def inv(a):
    a1,a2,a3,a4,a6=a
    b2=a1*a1+4*a2; b4=a1*a3+2*a4; b6=a3*a3+4*a6
    c4=b2*b2-24*b4; c6=-b2**3+36*b2*b4-216*b6
    return c4,c6
def root4(n):
    if n<0: return None
    r=math.isqrt(math.isqrt(n))
    return r if r**4==n else None
def iso_cubics(roots, a):
    e,f,g=roots
    target=inv([0,-(e+f+g),0,e*f+e*g+f*g,-e*f*g])
    actual=inv(a)
    if not target[0] or not target[1] or not actual[0]: return target==actual
    from fractions import Fraction
    r=Fraction(actual[0],target[0])
    u,v=root4(r.numerator),root4(r.denominator)
    return u is not None and v is not None and Fraction(u,v)**6*target[1] in (actual[1],-actual[1]) and (Fraction(u,v)**6*target[1]==actual[1])
def pairroots(m,n,c):
    u,v,w=m*m-n*n,2*m*n,m*m+n*n
    a,b={"uv":(u,v),"uw":(u,w),"vw":(v,w)}[c]
    return (0,(a-b)**2,(a+b)**2)
def roots(m,n,c):
    if c in ("uv","uw","vw"): return pairroots(m,n,c)
    return covering_curve_roots(m,n,c)
def count_mod(rs,p):
    return 1+sum(1 if (z:=math.prod(x-r for r in rs)%p)==0 else 2 if pow(z,(p-1)//2,p)==1 else 0 for x in range(p))
def torsion_bound(rs):
    d=0; witnesses=[]
    for p in (5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101):
        if any((rs[i]-rs[j])%p==0 for i in range(3) for j in range(i)): continue
        n=count_mod(rs,p); d=math.gcd(d,n); witnesses.append([p,n])
        if d==4: break
    return d,witnesses
def cert_worker(rs, q):
    try:
        c=certify_isogeny_graph_2selmer(*rs)
        q.put({"verified":verify_isogeny_graph_certificate(c),"rank_upper":c["rank_upper"],"certificate":c})
    except Exception as e: q.put({"error":repr(e)})
def cert(rs, seconds=25):
    q=mp.Queue(); p=mp.Process(target=cert_worker,args=(rs,q));p.start()
    try: result=q.get(timeout=seconds)
    except Exception: result={"error":"timeout"}
    p.join(1)
    if p.is_alive():p.terminate();p.join()
    return result

def main():
    reqpath=Path(sys.argv[3]) if len(sys.argv)>3 else ROOT.parent/"review-package-2026-12-22T0427Z/review-request.json"
    req=json.loads(reqpath.read_text())
    hashes=[{"path":r["path"],"ok":sha(ROOT/r["path"])==r["sha256"]} for r in req["files"]]
    dump("file-checks.json",hashes)
    cv=rows("data/census/covering_m101_150.csv"); et=rows("data/census/covering_etr_m101_150.csv")
    em={(int(r["m"]),int(r["n"])):r for r in et}; results=[]
    for r in cv:
        m,n=int(r["m"]),int(r["n"]); got=verify_covering_classes(m,n)
        expected={k:int(r[k]) for k in ("selmer_dim","survivors","id_classes","inf_classes","other_classes")}
        expected["good_primes_used"]=list(map(int,r["good_primes_used"].split()))
        results.append({"m":m,"n":n,"match":got==expected,"other_classes":got["other_classes"],
                        "trace_other_classes":int(em[m,n]["other_classes"])})
    dump("covering-replay.json",results)
    base=dict(e3_census=str(ROOT/"data/census/fiber_census_m101_150.json"),
      e3_lvalues=str(ROOT/"data/lvalues/e3_lvalues_ambiguous_m2_150.csv"),
      pair_census=str(ROOT/"data/census/pair_census_m101_150.csv"),
      e2_census=str(ROOT/"data/census/e2_census_undecided_m101_150.csv"),
      isogeny_rank=[str(ROOT/"data/census/isogeny_rank_m101_150_complete.csv")],
      lcert=[str(ROOT/("data/lvalues/"+f)) for f in ("lcert_m101_150.csv","covering_lcert_m101_150.csv","covering_lcert_r019_m101_150.csv")],
      covering=[str(ROOT/("data/census/"+f)) for f in ("covering_m101_150.csv","covering_etr_m101_150.csv")])
    s20=summary(collect(101,150,**base))
    base["lcert"].append(str(ROOT/"data/lvalues/lcert_c15_open_m101_150.csv"))
    s21=summary(collect(101,150,**base))
    s22=summary(collect(101,150,**base,magma_descent=[str(ROOT/"data/census/magma_descent_m101_150.csv")]))
    s23=summary(collect(151,250,pair_census=str(ROOT/"data/census/pair_census_m151_250.csv"),
                      e2_census=str(ROOT/"data/census/e2_census_undecided_m151_250.csv")))
    dump("counts.json",dict(R020=s20,R021=s21,R022_conditional=s22,R023=s23))
    magma=rows("data/census/magma_descent_m101_150.csv")
    rr=[]
    for r in magma:
        if r["rank_bound"]!="0":continue
        m,n,c=int(r["m"]),int(r["n"]),r["curve"]; rs=roots(m,n,c)
        d,w=torsion_bound(rs)
        rr.append({"m":m,"n":n,"curve":c,"model_isomorphic":iso_cubics(rs,list(map(int,r["a_invariants"].split()))),
                   "torsion_reduction_gcd":d,"reductions":w,"descent":cert(rs)})
        dump("magma-independent.json",rr)
if __name__=="__main__":main()
