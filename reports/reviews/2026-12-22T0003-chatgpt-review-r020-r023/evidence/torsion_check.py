"""Check exact torsion of each rerun curve using good reduction and rational halves.
Run python3 torsion_check.py REPO OUT (requires audit.py next to this file).
"""
import json,math,sys
from fractions import Fraction
from pathlib import Path
import audit as a
def square(x):
    return x>=0 and math.isqrt(x)**2==x
def halved_root(rs):
    return [r for r in rs if all(square(r-s) for s in rs if s!=r)]
def main():
    out=[]
    for row in a.rows("data/census/magma_descent_m101_150.csv"):
        if row["rank_bound"]!="0":continue
        m,n,c=int(row["m"]),int(row["n"]),row["curve"]
        rs=a.roots(m,n,c);g,red=a.torsion_bound(rs); halves=halved_root(rs)
        # Full rational 2-torsion gives order >=4. If reduction bounds it by 8
        # and a 2-torsion point is divisible by 2, order is exactly 8.
        exact=4 if g==4 or (g==8 and not halves) else 8 if g==8 and halves else None
        expected=int(row["required_torsion"])
        out.append(dict(m=m,n=n,curve=c,roots=rs,reduction_gcd=g,
                        divisible_2torsion_roots=halves,exact=exact,expected=expected,ok=exact==expected))
    (Path(sys.argv[2])/"torsion-r022.json").write_text(json.dumps(out,indent=2)+"\n")
    print("verified",sum(r["ok"] for r in out),"of",len(out))
if __name__=="__main__":main()
