"""Compare independent sums to the recorded decisions. Run from source/."""
import csv,json,math
from pathlib import Path
from decimal import Decimal as D
root=Path(__file__).resolve().parents[1]
for data, log in [
 ('data/lvalues/lcert_c18_e2b_m101_150.csv','full-sums.jsonl'),
 ('data/lvalues/lcert_c18_batch2_m151_250.csv','batch2-full-sums.jsonl'),
 ('data/lvalues/lcert_c18_batch2_m151_250.csv','batch2-uncertified-sums.jsonl')]:
 rows={(int(r['m']),int(r['n']),r['curve']):r for r in csv.DictReader(open(data))}
 out=[]
 for line in open(root/'evidence'/log):
  x=json.loads(line); k=(x['m'],x['n'],x.get('curve','e2b')); r=rows[k]
  S=D(x['stdout'].splitlines()[0].split()[1]); old=D(r['S'])
  T=D(r['tail_bound']); R=D(r['round_bound'])
  out.append(dict(key=k,independent_S=str(S),stored_S=str(old),difference=str(abs(S-old)),
                  T=str(T),R=str(R),within_T_R=abs(S-old)<=T+R,
                  stored_certified=r['certified']=='True',independent_margin=str(abs(S)-T-R)))
 print(json.dumps(dict(data=data,log=log,count=len(out),out=out)))
