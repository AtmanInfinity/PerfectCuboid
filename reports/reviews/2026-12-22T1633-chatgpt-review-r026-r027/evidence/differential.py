"""Compare archived 1e66470 and current C implementations, including coefficients."""
import math,random,pathlib,subprocess,zipfile,json,os
h=pathlib.Path(__file__).resolve().parent;root=h.parent.parent
z=h.parent/'inputs/repository-1e66470.zip'
if not z.exists():z=root/'review1437/inputs/repository-1e66470.zip'
if z.exists():
 with zipfile.ZipFile(z) as f:
  p=next(p for p in f.namelist() if p.endswith('/src/lcert/lcert.c') or p=='src/lcert/lcert.c')
  old=f.read(p).decode()
else:old=(h/'old.c').read_text()
new=(h.parent/'repo/src/lcert/lcert.c').read_text()
for label,src in [('old',old),('new',new)]:
 (h/(label+'.c')).write_text(src)
 for flags,suffix in [(['-O2'],'opt'),(['-O1','-fsanitize=undefined','-fno-sanitize-recover=all'],'ubsan')]:
  subprocess.run(['gcc',*flags,'-o',str(h/(label+'-'+suffix)),str(h/(label+'.c')),'-lm'],check=True)
for label,src,needle,repl in [
 ('old',old,'power *= qd;\n        if (!a[n])','fprintf(stderr, "%ld %d\\n", n, a[n]);\n        power *= qd;\n        if (!a[n])'),
 ('new',new,'power *= qd;\n            if (!val[i])','fprintf(stderr, "%ld %ld\\n", n, (long)val[i]);\n            power *= qd;\n            if (!val[i])')]:
 assert needle in src
 (h/(label+'-instrument.c')).write_text(src.replace(needle,repl))
 subprocess.run(['gcc','-O2','-o',str(h/(label+'-instrument')),str(h/(label+'-instrument.c')),'-lm'],check=True)
def primes(B):
 s=bytearray(b'\1')*(B+1)
 if B>=1:s[:2]=b'\0\0'
 for p in range(2,math.isqrt(B)+1):
  if s[p]:s[p*p:B+1:p]=b'\0'*((B-p*p)//p+1)
 return [p for p in range(2,B+1) if s[p]]
rng=random.Random(9274);results=[]
for B in [2,3,4,5,6,7,8,9,10,11,25,29,30,31,32,49,121,127,256,997,1024,262143,262144,262145,524287,524288,524289,1000000]:
 ps=primes(B)
 for case in range(3):
  N=[30,121,999983][case];aps=[(rng.randint(-math.isqrt(4*p),math.isqrt(4*p)) if N%p else rng.choice([-1,0,1])) for p in ps]
  qd=[2**60,2**63-2**42,2**62][case]
  inp=f'{N} {B} {len(ps)} {qd}\n'+' '.join(map(str,aps))+'\n'
  # Avoid the intentional underflow guard in long powers for the small q choices.
  # Use q near one for the long cases.
  if B>1000:
   qd=2**63-2**35-case*2**30
   inp=f'{N} {B} {len(ps)} {qd}\n'+' '.join(map(str,aps))+'\n'
  outputs={}
  for label in ('old-opt','new-opt','old-ubsan','new-ubsan'):
   p=subprocess.run([str(h/label)],input=inp,text=True,capture_output=True)
   outputs[label]=(p.returncode,p.stdout,p.stderr)
  assert len(set(outputs.values()))==1,(B,case,outputs)
  assert outputs['old-opt'][0]==0,(B,case,outputs['old-opt'])
  results.append([B,case,'identical'])
 # Check every coefficient for selected boundary cases with a separate SPF recurrence.
 if B in [2,3,5,30,31,49,997,262145,524289]:
  N=30;ap=dict(zip(ps,aps));q=2**63-2**35-2*2**30
  inp=f'{N} {B} {len(ps)} {q}\n'+' '.join(map(str,aps))+'\n'
  outs=[]
  for label in ('old-instrument','new-instrument'):
   p=subprocess.run([str(h/label)],input=inp,text=True,capture_output=True,check=True)
   outs.append((p.stdout,p.stderr))
  assert outs[0]==outs[1]
  coeff={int(a):int(b) for a,b in (l.split() for l in outs[0][1].splitlines())}
  assert len(coeff)==B and coeff[1]==1
  spf=list(range(B+1))
  for p in ps:
   for j in range(p*p,B+1,p):
    if spf[j]==j:spf[j]=p
  for n in range(2,B+1):
   p=spf[n];m=n//p;e=1
   while m%p==0:m//=p;e+=1
   prev,cur=1,ap[p]
   for _ in range(1,e):prev,cur=cur,ap[p]*cur-(0 if N%p==0 else p)*prev
   assert coeff[n]==cur*coeff[m],(B,n)
  results.append([B,'coefficient_check',B])
(h/'differential-results.json').write_text(json.dumps(results,indent=2)+'\n')
print('PASS',len(results))
