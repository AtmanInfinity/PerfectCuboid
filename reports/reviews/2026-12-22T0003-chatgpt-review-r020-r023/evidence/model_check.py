"""Compare covering roots and quadratic twists against the written formulas."""
import json,sys
from pathlib import Path
import audit as a
def squarefree(n):
    r=1;p=2
    while p*p<=n:
        e=0
        while n%p==0:n//=p;e+=1
        if e%2:r*=p
        p+=1
    return r*n
out=[]
for row in a.rows("data/census/covering_m101_150.csv"):
    m,n=int(row["m"]),int(row["n"]);u,v,w=m*m-n*n,2*m*n,m*m+n*n
    d=squarefree(2*u*v)
    expected={"e_plus":(2*w*(u+v),-2*w*(u+v),w*w+(u+v)**2),
              "e_minus":(2*w*(u-v),-2*w*(u-v),w*w+(u-v)**2),
              "e_tr":(0,-d*(u-v)**2,d*(u+v)**2),
              "e_tr_m1":(0,d*(u-v)**2,-d*(u+v)**2)}
    for curve,rs in expected.items():
        got=a.covering_curve_roots(m,n,curve)
        out.append(dict(m=m,n=n,curve=curve,d=d,match=sorted(got)==sorted(rs)))
Path(sys.argv[2],"covering-models.json").write_text(json.dumps(out,indent=2)+"\n")
print("models matched",sum(r["match"] for r in out),"of",len(out))
