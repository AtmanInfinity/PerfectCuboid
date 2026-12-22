"""Verify the recorded Magma transcripts and exact model comparisons."""
import json,re,sys
from pathlib import Path
import audit as a
p=Path(__file__).resolve().parent
records=json.loads((p/"magma-rerun.json").read_text())
for r in records:
    assert [(x["point"],x["bound"]) for x in r["observed"]]==[(x["point"],x["bound"]) for x in r["archived"]]
    assert any(x["bound"]==0 for x in r["observed"])
    co=list(map(int,re.search(r"EllipticCurve\(\[([^]]+)\]",r["input"]).group(1).split(",")))
    assert a.iso_cubics(a.roots(r["m"],r["n"],r["curve"]),co)
sample=json.loads((p/"magma-sample-r023.json").read_text())
for r in sample:
    m,n=r["m"],r["n"];u,v,w=m*m-n*n,2*m*n,m*m+n*n
    original=(-v*v*w*w,-u*u*w*w,-u*u*v*v)
    co=[0,u**4+v**4,0,u**4*v**4,0]
    assert a.iso_cubics(original,co)
    assert len(r["output"])==3 and all("bound 0" in x for x in r["output"])
    assert str(u**4+v**4) in r["input"] and str(u**4*v**4) in r["input"]
print("Verified",len(records),"archived-curve records and",len(sample),"sample-curve records")
