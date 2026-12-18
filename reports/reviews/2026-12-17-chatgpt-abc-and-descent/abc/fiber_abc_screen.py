#!/usr/bin/env python3
"""Exploratory ABC quality of the input Pythagorean triples of E3 fibers."""
import csv
import json
import math
from pathlib import Path
from abc_cuboid_audit import radical

ROOT = Path(__file__).resolve().parent

def auc(p, n):
    if not p or not n:
        return None
    # Probability positive has larger score than negative, half credit ties.
    from bisect import bisect_left, bisect_right
    n = sorted(n)
    return sum((bisect_left(n,x)+bisect_right(n,x))/2 for x in p)/(len(p)*len(n))

def evaluate(rows):
    z = [r for r in rows if r["status"]=="rank0_descent"]
    p = [r for r in rows if r["status"]=="positive_rank_lower"]
    by_m = {}
    for r in z+p:
        by_m.setdefault(r["m"],{"z":[],"p":[]})["z" if r["status"]=="rank0_descent" else "p"].append(r["q"])
    wins = pairs = 0
    for g in by_m.values():
        if g["z"] and g["p"]:
            k = len(g["z"])*len(g["p"])
            wins += k * auc(g["z"],g["p"])
            pairs += k
    return {"rank0":len(z),"positive_lower":len(p),
            "unresolved":sum(r["status"]=="unresolved" for r in rows),
            "auc_higher_q_predicts_rank0":auc([r["q"] for r in z],[r["q"] for r in p]),
            "within_m_pair_weighted_auc":wins/pairs if pairs else None,"within_m_pairs":pairs}

def main():
    allrows = []
    for file in ("fiber_census_m2_100.json","fiber_census_m101_150.json"):
        data = json.loads((ROOT/file).read_text())
        for key,(tors,lo,hi,conductor) in data.items():
            m,n = map(int,key.split(","))
            assert math.gcd(m,n)==1 and (m-n)%2==1 and m>n>0
            u,v,w=m*m-n*n,2*m*n,m*m+n*n
            assert u*u+v*v==w*w and math.gcd(u,v)==1
            rad=radical(u,v,w)
            q=math.log(w*w)/math.log(rad)
            status=("rank0_descent" if tors==4 and hi==0 else
                    "positive_rank_lower" if lo>0 else "unresolved")
            allrows.append({"m":m,"n":n,"U":u,"V":v,"W":w,"rad_UVW":rad,
                            "q":q,"torsion":tors,"rank_lower":lo,"rank_upper":hi,
                            "conductor":conductor,"status":status})
    assert len({(r["m"],r["n"]) for r in allrows}) == len(allrows)
    with (ROOT/"fiber_abc_scores.csv").open("w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=allrows[0].keys())
        out.writeheader()
        out.writerows(allrows)
    expected={(m,n) for m in range(2,151) for n in range(1,m)
              if math.gcd(m,n)==1 and (m-n)%2==1}
    assert {(r["m"],r["n"]) for r in allrows} == expected
    thresholds={}
    for p,d in ((1,1),(21,20),(11,10),(6,5),(4,3)):
        selected=[r for r in allrows if (r["W"]**2)**d > r["rad_UVW"]**p]
        thresholds[f"{p}/{d}"]={"count":len(selected),
            "rank0_descent":sum(r["status"]=="rank0_descent" for r in selected),
            "positive_rank_lower":sum(r["status"]=="positive_rank_lower" for r in selected),
            "unresolved":sum(r["status"]=="unresolved" for r in selected)}
    result={"quality_strictly_above":thresholds,"all":evaluate(allrows),
            "m_le_100":evaluate([r for r in allrows if r["m"]<=100]),
            "m_101_150":evaluate([r for r in allrows if 101<=r["m"]<=150]),
            "highest_q":sorted(allrows,key=lambda r:r["q"],reverse=True)[:5]}
    (ROOT/"fiber_abc_summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
