"""Compare independent long sums against the stored sample.
Usage: python compare.py sample.csv bounds.json evidence-directory output.json
"""
import csv,json,sys
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal,localcontext
sample,bounds,folder,out=sys.argv[1:5];root=Path(folder)
rows=list(csv.DictReader(open(sample)));bs=json.load(open(bounds));periods=json.load(open(root/'periods.json'))
def dec(x):
    with localcontext() as c:
        c.prec=24
        return str(Decimal(x.numerator)/Decimal(x.denominator))
def get(r,d):
    f=root/d/(r['m']+'-'+r['n']+'-'+r['curve']+'.json')
    return json.load(f.open()) if f.exists() else None
results=[]
for r,b,per in zip(rows,bs,periods):
    assert (r['m'],r['n'],r['curve'])==(str(b['m']),str(b['n']),b['curve'])==(per['m'],per['n'],per['curve'])
    S=F(r['S']); T=F(r['tail_bound']); R=F(r['round_bound'])
    rec=dict(m=r['m'],n=r['n'],curve=r['curve'],stored_S=r['S'],stored_T=r['tail_bound'],stored_R=r['round_bound'],
             omega=per['omega'],stored_ratio=per['stored_S_over_omega'])
    run=get(r,'sums-ledger') or get(r,'sums-rest')
    if run:
        rec['sum_status']=run['status']
        if run['status']=='ok':
            v=dict(x.split(' ',1) for x in run['stdout'].splitlines())
            s,a=F(v['S']),F(v['ABSUM']);B=int(r['terms'])
            rr=32*(B+2)*F(1,2**64)*a*(1+F(1,10**18))+abs(s)/10**20
            om=F(per['omega']);den=int(r['torsion'])**2
            candidate=F(round(s/om*den),den)
            rec.update(independent_S=dec(s),difference=dec(abs(s-S)),independent_R=dec(rr),
                consistent=abs(s-S)<=R+rr,nonzero=abs(s)>T+rr,
                L_interval=[dec(s-1-rr),dec(s+1+rr)],
                coarse_ratio=dec(s/om),coarse_ratio_error=dec((1+rr)/om),
                nearest_grid_point=str(candidate))
    else:rec['sum_status']='no output'
    tight=get(r,'tight-sums')
    if tight:
        rec['tight_status']=tight['status']
        if tight['status']=='ok':
            v=dict(x.split(' ',1) for x in tight['stdout'].splitlines())
            s=F(v['S']);t=F(tight['tail_upper_fraction']);rr=F(tight['round_bound_fraction'])
            om=F(per['omega']);ratio=s/om;den=int(r['torsion'])**2
            cand=F(round(ratio*den),den)
            rec.update(tight_S=dec(s),tight_T=dec(t),tight_R=dec(rr),
                 tight_L_interval=[dec(s-t-rr),dec(s+t+rr)],
                 ratio=dec(ratio),ratio_uncertainty=dec((t+rr)/om),
                 nearest_allowed_ratio=str(cand),ratio_distance=dec(abs(ratio-cand)),
                 candidate_in_interval=abs(ratio-cand)<=(t+rr)/om,
                 unique_grid_point=(abs(ratio-cand)+(t+rr)/om < F(1,2*den)))
    results.append(rec)
json.dump(results,open(out,'w'),indent=2)
print(json.dumps(results,indent=2))
