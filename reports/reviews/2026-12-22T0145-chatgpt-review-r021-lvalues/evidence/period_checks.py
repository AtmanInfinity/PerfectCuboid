"""Compute real periods and diagnostic ratios of stored S, not full L-values.
Usage: python period_checks.py sample.csv /path/to/gp output.json
"""
import csv,json,subprocess,sys
from fractions import Fraction
from decimal import Decimal,localcontext
sample,gp,out=sys.argv[1:4]
records=[]
for r in csv.DictReader(open(sample)):
    a=r['a_invariants']; inp=f'default(realprecision,50);\nE=ellminimalmodel(ellinit({a}));print("OMEGA|",abs(E.omega[1])*(if(E.disc>0,2,1)));print("DISC|",sign(E.disc));\n'
    p=subprocess.run([gp,'-q','-f'],input=inp,text=True,capture_output=True,timeout=60,check=True)
    vals=dict(x.split('|',1) for x in p.stdout.splitlines() if '|' in x)
    om=Fraction(vals['OMEGA'].strip().replace(' E','E')); s=Fraction(r['S']); tors=int(r['torsion'])
    ratio=s/om; k=round(ratio*tors**2); candidate=Fraction(k,tors**2)
    def dec(f):
        with localcontext() as c:
            c.prec=20
            return str(Decimal(f.numerator)/Decimal(f.denominator))
    records.append(dict(m=r['m'],n=r['n'],curve=r['curve'],omega=vals['OMEGA'].strip(),
        discriminant_sign=vals['DISC'].strip(),stored_S_over_omega=dec(ratio),
        nearest_k_over_torsion_squared=str(candidate),distance=dec(abs(ratio-candidate)),
        input=inp,stderr=p.stderr,qualification='S is a truncated stored sum, not independently computed L; T/omega uncertainty must be included.'))
json.dump(records,open(out,'w'),indent=2);print('Computed',len(records),'period diagnostics')
