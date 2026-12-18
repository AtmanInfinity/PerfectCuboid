#!/usr/bin/env python3
"""Repeat selected L sums from independently constructed curves and PARI traces.
The supplied C implementation is compiled and rerun; this is a repeat, not an independent C verifier.
"""
import os,sys,json,csv,math,subprocess,tempfile,time
from pathlib import Path
import cypari2
R=Path(os.environ.get('REPO',Path(__file__).resolve().parents[1]/'repo'))
O=Path(os.environ.get('OUTPUT',Path(__file__).resolve().parent))
P=cypari2.Pari(); P.allocatemem(256000000,1500000000); P.set_real_precision(38)
def rows(p):
 with (R/p).open() as f: return list(csv.DictReader(f))
def key(r): return int(r['m']),int(r['n']),r['curve']
def curve(m,n,c):
 u=m*m-n*n; v=2*m*n; w=m*m+n*n
 a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c]
 return P.ellinit([0,-2*(a*a+b*b),0,(a*a-b*b)**2,0])
a=rows('data/lvalues/lcert_m101_150.csv')
b=rows('data/lvalues/e3_lcert_m2_150.csv')
sample=json.loads((O/'r013-sample.json').read_text())
r16=json.loads((O/'r016-sample.json').read_text())
mode=sys.argv[1] if len(sys.argv)>1 else 'core'
if mode=='core':
 # Smallest term counts in each input file, with both decision outcomes where possible.
 chosen=sorted([r for r in a if r['certified']=='True'],key=lambda r:int(r['terms']))[:10]
 chosen+=sorted([r for r in a if r['certified']=='False'],key=lambda r:int(r['terms']))[:10]
 chosen+=sorted(b,key=lambda r:int(r['terms']))[:20]
 chosen += [r for r in b if any(x['m']==int(r['m']) and x['n']==int(r['n']) and not x['consistent'] for x in sample)]
elif mode=='e3all':
 chosen=b
elif mode=='r016':
 keys={(x['m'],x['n'],c['curve']) for x in r16 for c in x['checks']}
 chosen=sorted([r for r in a if key(r) in keys],key=lambda r:int(r['terms']))
else: raise ValueError(mode)
chosen=list({key(r):r for r in chosen}.values())
with tempfile.TemporaryDirectory() as td:
 exe=str(Path(td)/'lcert')
 subprocess.run(['gcc','-O2','-o',exe,str(R/'src/lcert/lcert.c'),'-lm'],check=True)
 out=O/('lcheck-'+mode+'.jsonl')
 with out.open('w') as f:
  for i,r in enumerate(chosen):
   m,n,c=key(r); E=curve(m,n,c)
   N=int(P.ellglobalred(E)[0]); sign=int(P.ellrootno(E)); B=int(r['terms'])
   if N!=int(r['conductor']) or sign!=1:
    result=dict(m=m,n=n,curve=c,N=N,sign=sign,record_N=r['conductor'],error='conductor or sign mismatch')
   else:
    aps=P('(E,B)->my(v=vectorsmall(primepi(B)),i=0);forprime(p=2,B,v[i++]=ellap(E,p));v')(E,B)
    inp=f'{N} {B} {len(aps)}\n'+' '.join(str(int(x)) for x in aps)+'\n'
    z=subprocess.run([exe],input=inp,text=True,capture_output=True,check=True)
    vals=dict(line.split(' ',1) for line in z.stdout.splitlines() if ' ' in line)
    S=float(vals['S']); tail=float(vals['tail_bound']); rnd=float(vals['round_bound'])
    result=dict(m=m,n=n,curve=c,N=N,sign=sign,B=B,S=S,tail=tail,round=rnd,
      certified='CERTIFIED_NONZERO' in z.stdout and 'NOT_CERTIFIED' not in z.stdout,
      recorded_certified=r['certified']=='True',recorded_S=float(r['S']),
      delta=abs(S-float(r['S'])),recorded_tail=float(r['tail_bound']),
      # Bounds recomputed in binary64 with expm1 for a consistency comparison.
      tail_formula=4*math.exp(-2*math.pi*(B+1)/math.sqrt(N))/(-math.expm1(-2*math.pi/math.sqrt(N))))
   f.write(json.dumps(result)+'\n'); f.flush()
   print(mode,i+1,'/',len(chosen),m,n,c,flush=True)
