"""Check candidate selection, archived summaries and conditional fiber counts."""
import csv,json,sys
from pathlib import Path
import audit as a
def key(r):return int(r["m"]),int(r["n"]),r["curve"]
base={key(r) for r in a.rows("data/census/open_invariants_m101_150.csv") if r["lcert_candidate"]=="True"}
prev=set()
for name in ("lcert_uv_cycle9_m101_150.csv","covering_lcert_m101_150.csv","covering_lcert_r019_m101_150.csv","lcert_m101_150.csv"):
    with (a.ROOT/"data/lvalues"/name).open() as f:
        for r in csv.DictReader(f):
            if "curve" in r:prev.add(key(r))
jobs=a.rows("data/lvalues/jobs/lcert_c15_open_jobs.csv")
results=a.rows("data/lvalues/lcert_c15_open_m101_150.csv")
jobkeys={key(r) for r in jobs}
assert jobkeys==base-prev
assert all(key(r) in jobkeys for r in results)
assert len({key(r) for r in results})==len(results)
assert all(r["certified"]=="True" or abs(float(r["S"]))<1e-4 for r in results)
mag=a.rows("data/census/magma_descent_m101_150.csv")
zero=[r for r in mag if r["rank_bound"]=="0" and (r["m"],r["n"],r["curve"])!=("136","135","e_plus")]
r021={(r["m"],r["n"]) for r in results if r["certified"]=="True"}
zf={(r["m"],r["n"]) for r in zero}
pair=a.rows("data/census/pair_census_m151_250.csv")
e2=a.rows("data/census/e2_census_undecided_m151_250.csv")
out=dict(eligible_before_prior_runs=len(base),previously_run=len(base&prev),eligible=len(jobkeys),
    evaluated=len(results),certified=sum(r["certified"]=="True" for r in results),
    numeric_small_uncertified=sum(r["certified"]=="False" and abs(float(r["S"]))<1e-4 for r in results),
    magma_zero_curves=len(zero),magma_zero_fibers=len(zf),overlap_with_r021=len(zf&r021),
    pair_rows=len(pair),pair_excluded=sum(bool(r["excluded_by"].strip()) for r in pair),
    e2_rows=len(e2),e2b_excluded=sum("e2b" in r["excluded_by"].split() for r in e2),
    negative_rank_upper_entries=sum(int(r[c])<0 for r in pair+e2 for c in r if c.endswith("_rank_upper")))
Path(sys.argv[2],"metadata-check.json").write_text(json.dumps(out,indent=2)+"\n")
print(out)
