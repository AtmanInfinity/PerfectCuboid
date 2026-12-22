"""Replay all positive-witness certificates identified as PARI-free in R-020."""
import json,sys
from pathlib import Path
import audit as a
out=[]
for file,curves in (("data/census/covering_m101_150.csv",("e_plus","e_minus")),("data/census/covering_etr_m101_150.csv",("e_tr",))):
    for row in a.rows(file):
        m,n=int(row["m"]),int(row["n"])
        for curve in curves:
            if row[curve+"_pf_rank0"]!="True":continue
            c=a.cert(a.roots(m,n,curve))
            out.append(dict(m=m,n=n,curve=curve,verified=c.get("verified",False),rank_upper=c.get("rank_upper"),error=c.get("error")))
Path(sys.argv[2],"pf-replay.json").write_text(json.dumps(out,indent=2)+"\n")
print("replayed",len(out),"verified rank 0",sum(r["verified"] and r["rank_upper"]==0 for r in out))
