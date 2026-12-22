"""Compare archived PARI effort-3 bounds with the earlier isogeny-class bounds."""
import json,sys
from pathlib import Path
import audit as a
def key(r):return r["m"],r["n"],r["curve"]
eff={key(r):r for r in a.rows("data/census/open_rank_effort3_m101_150.csv")}
old={key(r):r for r in a.rows("data/census/open_invariants_m101_150.csv")}
jobs=a.rows("data/census/jobs/magma_descent_c15_jobs.csv")
mag={key(r):r for r in a.rows("data/census/magma_descent_m101_150.csv")}
out=[]
for r in jobs:
    k=key(r)
    if k in eff and int(eff[k]["rank_upper"])>2:
        out.append(dict(m=int(k[0]),n=int(k[1]),curve=k[2],
            effort3=[int(eff[k]["rank_lower"]),int(eff[k]["rank_upper"])],
            earlier_isogeny=[int(old[k]["rank_lower"]),int(old[k]["rank_upper"])],
            later_magma=int(mag[k]["rank_bound"])))
Path(sys.argv[2],"pari-bound-discrepancy.json").write_text(json.dumps(out,indent=2)+"\n")
print(out)
