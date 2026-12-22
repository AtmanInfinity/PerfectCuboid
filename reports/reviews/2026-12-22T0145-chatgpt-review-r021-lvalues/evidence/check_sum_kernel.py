"""Compare the C sum kernel at B=10000 with GP ellan and Decimal arithmetic.
Usage: python check_sum_kernel.py REPO SAMPLE GP CERT_BOUNDS OUT
"""
import csv,json,subprocess,sys,tempfile
from pathlib import Path
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
repo,sample,gp,bounds,out=sys.argv[1:6]
rows=list(csv.DictReader(open(sample)))
qb=json.load(open(bounds))
B=10000
with tempfile.TemporaryDirectory() as tmp:
    exe=str(Path(tmp)/'lcert')
    subprocess.run(['gcc','-O2','-o',exe,str(Path(repo)/'src/lcert/lcert.c'),'-lm'],check=True)
    results=[]
    for r,b in zip(rows,qb):
        a=json.loads(r['a_invariants']);N=int(r['conductor']);qd=b['qd']
        inp=f'E=ellinit({a});print(ellan(E,{B}));quit;\n'
        p=subprocess.run([gp,'-q','-f'],input=inp,text=True,capture_output=True,timeout=120,check=True)
        coeff=json.loads(p.stdout.strip())
        assert len(coeff)==B
        primes=[p for p in range(2,B+1) if all(p%d for d in range(2,int(p**.5)+1))]
        data=f'{N} {B} {len(primes)} {qd}\n'+' '.join(str(coeff[p-1]) for p in primes)+'\n'
        c=subprocess.run([exe],input=data,text=True,capture_output=True,check=True)
        vals=dict(x.split(' ',1) for x in c.stdout.splitlines())
        with localcontext() as ctx:
            ctx.prec=70
            q=D(qd)/D(2**63);power=D(1);s=D(0);ab=D(0)
            for n,an in enumerate(coeff,1):
                power*=q;t=D(2)*an/D(n)*power;s+=t;ab+=abs(t)
            cs,ca=D(vals['S']),D(vals['ABSUM'])
            # Covers each term and sequential addition under the tested normal-range conditions.
            tol=D(3*(B+2))*D(2)**-64*ab
            assert abs(cs-s)<tol and abs(ca-ab)<tol
            results.append(dict(m=int(r['m']),n=int(r['n']),curve=r['curve'],B=B,
                c_S=str(cs),decimal_S=str(s),absolute_error=str(abs(cs-s)),
                c_ABSUM=str(ca),decimal_ABSUM=str(ab),tolerance=str(tol)))
json.dump(results,open(out,'w'),indent=2)
print('All',len(results),'short-kernel checks passed')
