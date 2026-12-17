"""Compare the descent implementation with Peschmann's published dataset."""
import csv
from collections import Counter
from novelty_audit import audit
with open("prior.csv",newline="") as f:
    rows=[r for r in csv.DictReader(f)
          if r["quotient"]=="E_3" and r["rank_resolution"]=="ellrank"]
counts=Counter()
for r in rows:
    a=audit(int(r["m"]),int(r["n"]))
    counts[(a["selmer_size"],a["torsion_upper"])]+=1
print("Peschmann E3 ellrank cases:",len(rows))
print("(2-Selmer size, torsion upper bound) counts:",dict(sorted(counts.items())))
print("Positive-rank control (5,2):",audit(5,2))
