"""Check split output and source snapshots in an isolated temporary copy."""
import pathlib,tempfile,shutil,os,subprocess,sys,json
h=pathlib.Path(__file__).resolve().parent;r=pathlib.Path(os.environ['REPO'])
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);shutil.copytree(r/'src/lcert',d/'lcert')
 env=os.environ.copy();env['PYTHONPATH']=str(d);env['TMPDIR']=str(d/'build')
 for k in list(env):
  if k.startswith('LCERT_BINARY_'):del env[k]
 code=r'''
import lcert,subprocess,sys,os,json,pathlib
from cypari2 import Pari
p=Pari();m,n=109,84;u=m*m-n*n;v=2*m*n;w=m*m+n*n;z=u-v;aa,bb,cc=2*w*z,-2*w*z,w*w+z*z
E=p.ellminimalmodel(p.ellinit([0,-aa-bb-cc,0,aa*bb+aa*cc+bb*cc,-aa*bb*cc]));N=int(p.ellglobalred(E)[0]);out=[]
for B in (100,1001,10000,100003,1000000):
 q,_=lcert.bounds(p,N,B)
 one=lcert.run_sum_apgen(p,E,N,B,q,1)
 orig=lcert.balanced_split
 for m in (max(2,B//10),B//2,B-1):
  lcert.balanced_split=lambda b,m=m:m
  two=lcert.run_sum_apgen(p,E,N,B,q,2)
  assert one==two and one[2]==0,(B,m,one,two)
 lcert.balanced_split=orig
 ref=lcert.run_sum_pari(p,E,N,B,q)
 assert one==ref,(B,one,ref)
 out.append(B)
a=lcert.build();b=lcert.build_apgen()
before=[pathlib.Path(x).read_bytes() for x in (a,b)]
for name in ('lcert','apgen'):
 pathlib.Path(lcert.HERE,name+'.c').write_text('this is deliberately invalid C\\n')
assert lcert.build()==a and lcert.build_apgen()==b
child=subprocess.run([sys.executable,'-c','import lcert;print(lcert.build());print(lcert.build_apgen())'],text=True,capture_output=True,check=True)
assert child.stdout.splitlines()==[a,b]
assert before==[pathlib.Path(x).read_bytes() for x in (a,b)]
# Clearing the pins in a fresh process must attempt the edited source and fail.
e=os.environ.copy()
for k in list(e):
 if k.startswith('LCERT_BINARY_'):del e[k]
x=subprocess.run([sys.executable,'-c','import lcert;lcert.build()'],env=e,text=True,capture_output=True)
assert x.returncode!=0
print(json.dumps(dict(bounds=out,splits_per_bound=3,pari_reference=True,source_edit_pinned=True,child_inherits=True,unpinned_edit_rejected=True)))
'''
 x=subprocess.run([sys.executable,'-c',code],env=env,text=True,capture_output=True,timeout=300)
 if x.returncode:raise RuntimeError(x.stderr)
 (h/'driver-results.json').write_text(json.dumps(json.loads(x.stdout),indent=2)+'\n');print(x.stdout)
