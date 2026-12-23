"""Recompute the prescribed rounding allowance for a small historical sample."""
from fractions import Fraction as F
from pathlib import Path
import csv,json,math
from fiber_curves import new_pari
from lcert_census import curve_for
from lcert import bounds,run_sum,ALLOWANCE,U
root=Path(__file__).parent/'snapshot/data/lvalues'
r=sorted([(int(row['terms']),f.name,row) for f in (root/'lcert_m101_150.csv',root/'lcert_c15_open_m101_150.csv') for row in csv.DictReader(f.open()) if row['certified']=='True'],key=lambda v:v[0])[:15]
p=new_pari(10**8,38)
for B,name,row in r:
 E=p.ellminimalmodel(curve_for(p,int(row['m']),int(row['n']),row['curve']));N=int(p.ellglobalred(E)[0]);Q,_=bounds(p,N,B)
 out,err,code=run_sum(p,E,N,B,Q);assert code==0,err
 v=dict(line.split() for line in out.splitlines());s=F(v['S']);a=F(v['ABSUM'])
 R=ALLOWANCE*(B+2)*U*a*(1+F(1,10**18))+abs(s)/10**20
 stored=F(float(row['round_bound'])); ulp=F(math.ulp(float(row['round_bound'])))
 sd=abs(float(s)-float(row['S']))
 print(name,row['m'],row['n'],row['curve'],'Sdiff',sd,'stored_vs_recomputed_ulps',float((stored-R)/ulp),'plus_ulp_covers',stored+ulp>=R,flush=True)
