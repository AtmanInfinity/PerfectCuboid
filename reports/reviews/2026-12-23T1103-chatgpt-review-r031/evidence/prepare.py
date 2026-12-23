import csv,json,sys
from pathlib import Path
from fiber_curves import new_pari
from lcert_census import curve_for, EXPECTED_TORSION
from lcert import build_apgen,short_model_roots,bounds
p=new_pari(10**8,38)
root=Path(__file__).parent/'snapshot'
rows=list(csv.DictReader((root/'data/lvalues/lcert_c18_batch3_m151_250.csv').open()))
out=[]
for row in rows:
 m,n,c=int(row['m']),int(row['n']),row['curve']
 E=p.ellminimalmodel(curve_for(p,m,n,c))
 N=int(p.ellglobalred(E)[0]); w=int(p.ellrootno(E)); t=int(p.elltors(E)[0]); B=int(row['terms'])
 assert N==int(row['conductor']) and w==1 and t==EXPECTED_TORSION[c], (row,N,w,t)
 Q,T=bounds(p,N,B)
 special=sorted({2,3}|{int(z) for z in p.factor(abs(int(E[11])))[0]})
 tail=[]
 for z in special:
  if z<=B: tail += [str(z),str(int(p.ellap(E,z)))]
 args=[build_apgen(),*short_model_roots(p,E),str(E[9]),str(E[10]),str(t)]
 out.append(dict(m=m,n=n,curve=c,N=N,w=w,t=t,model=[str(E[i]) for i in range(5)],B=B,Q=Q,tail_exact=str(T),S=row['S'],certified=row['certified']=='True',args=args,special=tail))
Path(__file__).with_name('jobs.json').write_text(json.dumps(out,indent=2))
print('prepared',len(out),'models, conductors, signs, torsion and exact tails')
