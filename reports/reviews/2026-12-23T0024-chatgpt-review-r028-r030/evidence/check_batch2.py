import csv, json, decimal, collections
from decimal import Decimal as D, localcontext
from independent_models import p, model
from lcert_census import curve_for
def rows(f):
    with open(f,newline='') as h: return list(csv.DictReader(h))
def key(r): return (int(r['m']),int(r['n']),r['curve'])
with localcontext() as ctx:
    ctx.prec=70
    pi=D('3.141592653589793238462643383279502884197169399375105820974944592307816')
    for filename in ['data/lvalues/lcert_c18_batch2_m151_250.csv','data/lvalues/lcert_c18_e2b_m101_150.csv']:
        records=rows(filename); errors=[]; certified=0; minmargin=None
        for r in records:
            m,n,c=key(r); E=p.ellminimalmodel(model(m,n,c))
            F=p.ellminimalmodel(curve_for(p,m,n,c))
            match=tuple(E[i] for i in (9,10,11))==tuple(F[i] for i in (9,10,11))
            N=int(p.ellglobalred(E)[0]); w=int(p.ellrootno(E)); t=int(p.elltors(E)[0])
            expected={'uv':4,'uw':4,'vw':4,'e_plus':8,'e_minus':8,'e_tr':4,'e_tr_m1':4,'e2b':16}[c]
            B=int(r['terms']); S=abs(D(r['S'])); tb=D(r['tail_bound']); rb=D(r['round_bound'])
            q=(-2*pi/D(N).sqrt()).exp(); qh=((q*D(2)**63).to_integral_value(rounding=decimal.ROUND_FLOOR)+1)/D(2)**63
            tail=4*qh**(B+1)/(1-qh)
            # Stored decimal is a repr of binary64, so examine the binary64 itself.
            tail_ok=D.from_float(float(r['tail_bound']))>=tail
            decision=(S>tb+rb and t==expected and w==1)
            if not (match and N==int(r['conductor']) and w==1 and t==expected and tail_ok and decision==(r['certified']=='True')):
                errors.append(dict(key=key(r),model=match,N=N,w=w,t=t,tail_ok=tail_ok,decision=decision))
            if decision:
                certified+=1; margin=S-tb-rb
                minmargin=margin if minmargin is None else min(minmargin,margin)
        print(json.dumps(dict(file=filename,rows=len(records),certified=certified,min_margin=str(minmargin),errors=errors)),flush=True)
