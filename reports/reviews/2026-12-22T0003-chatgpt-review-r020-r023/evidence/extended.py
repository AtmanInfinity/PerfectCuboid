"""Additional checks: python3 extended.py REPO OUT. Requires SymPy for symbolic tests.
Uses fixed seed 230023 and compares independent 2-Selmer bounds with stored PARI bounds.
"""
import ast,csv,hashlib,json,math,random,sys
from pathlib import Path
from fractions import Fraction
ROOT=Path(sys.argv[1]).resolve(); OUT=Path(sys.argv[2]).resolve()
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit as a
from covering_census import good_prime_image,covering_curve_roots
from descent_cert import legendre
from fiber_curves import sides
def dump(n,x): (OUT/n).write_text(json.dumps(x,indent=2)+"\n")
def is_square(n): return n>=0 and math.isqrt(n)**2==n
def pair_tors(rs):
    return not any(all(is_square(r-s) for s in rs if s!=r) for r in rs)
def add(P,Q,rs):
    if P is None:return Q
    if Q is None:return P
    x,y=P;z,w=Q
    if x==z and y==-w:return None
    if x==z:
        if not y:return None
        t=Fraction(3*x*x-2*sum(rs)*x+sum(rs[i]*rs[j] for i in range(3) for j in range(i)),2*y)
    else:t=Fraction(w-y,z-x)
    xx=t*t+sum(rs)-x-z
    return (xx,-y+t*(x-xx))
def e2_tors(m,n):
    u,v,w=sides(m,n);rs=(-v*v*w*w,-u*u*w*w,-u*u*v*v)
    A,B,C=v*w,u*w,u*v
    q=(Fraction(A*B+A*C+B*C),Fraction((A+B)*(A+C)*(B+C)))
    assert q[1]**2==math.prod(q[0]-r for r in rs)
    pts=set();p=None
    for i in range(8):
        pts.add(p);pts.add(add(p,(Fraction(rs[0]),Fraction(0)),rs));p=add(p,q,rs)
    assert p is None and len(pts)==16
    return rs
def main():
    # Execute exact identity tests without requiring the pytest runner.
    import sympy
    tree=ast.parse((ROOT/"tests/test_covering_census.py").read_text())
    names={"_eval_identities_over_rational_curves","test_exact_algebraic_identities",
           "test_symbolic_etr_resultants_optional","test_good_prime_image_contains_boundary_signatures",
           "test_covering_curve_roots_distinct"}
    class Pytest:
        @staticmethod
        def importorskip(name):return __import__(name)
    env=dict(Fraction=Fraction,sides=sides,legendre=legendre,good_prime_image=good_prime_image,
             covering_curve_roots=covering_curve_roots,pytest=Pytest)
    module=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[])
    exec(compile(module,"selected_repository_tests","exec"),env)
    tests={}
    for name in sorted(names):
        if name.startswith("test_"):
            env[name]();tests[name]="PASS"
    dump("identity-tests.json",dict(tests=tests,sympy=sympy.__version__))
    pairs=a.rows("data/census/pair_census_m151_250.csv")
    e2=a.rows("data/census/e2_census_undecided_m151_250.csv")
    rng=random.Random(230023)
    ps=rng.sample(pairs,15);used={(r["m"],r["n"]) for r in ps}
    es=rng.sample([r for r in e2 if (r["m"],r["n"]) not in used],15)
    out=[]
    for kind,group,curves in (("pair",ps,("uv","uw","vw")),("e2",es,("e2a","e2b"))):
        for row in group:
            m,n=int(row["m"]),int(row["n"]);u,v,w=sides(m,n)
            for c in curves:
                if c in ("uv","uw","vw"):rs=a.pairroots(m,n,c)
                elif c=="e2a":rs=(-u*u,-v*v,-w*w)
                else:rs=e2_tors(m,n)
                d,red=a.torsion_bound(rs)
                expected=int(row[c+"_torsion"])
                if c=="e2b": tors_ok=d==16
                else:tors_ok=(d==4 or (d==8 and pair_tors(rs))) and expected==4
                cert=a.cert(rs)
                out.append(dict(m=m,n=n,curve=c,stored_torsion=expected,reduction_gcd=d,
                    torsion_verified=bool(tors_ok),reductions=red,stored_rank_upper=int(row[c+"_rank_upper"]),
                    rank_certificate=cert))
            dump("sample-r023-all-curves.json",out)
    # Aggregate the corrected trace rows and avoid counting withdrawn trace columns.
    c=a.rows("data/census/covering_m101_150.csv");t=a.rows("data/census/covering_etr_m101_150.csv")
    key=lambda r:(int(r["m"]),int(r["n"]))
    plus={key(r) for r in c if r["e_plus_rank0"]=="True"}
    minus={key(r) for r in c if r["e_minus_rank0"]=="True"}
    trace={key(r) for r in t if r["e_tr_rank0"]=="True"}
    pf={key(r) for r in c if r["e_plus_pf_rank0"]=="True" or r["e_minus_pf_rank0"]=="True"}|{key(r) for r in t if r["e_tr_pf_rank0"]=="True"}
    dump("r020-rank-counts.json",dict(plus=len(plus),minus=len(minus),trace=len(trace),
       union=len(plus|minus|trace),trace_only=len(trace-plus-minus),pari_free_union=len(pf)))
if __name__=="__main__":main()
