"""Exercise C guard and Python's early rejection without large allocations."""
import pathlib,subprocess,sys,json
repo=pathlib.Path(sys.argv[1]).resolve();h=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(repo/'src'))
import lcert
exe=h/'preflight-bin'
subprocess.run(['gcc','-O2','-o',str(exe),str(repo/'src/lcert/lcert.c'),'-lm'],check=True)
def probe(B):
 if B>10**6:data=f'11 {B} 1 {2**60}\n'
 else:
  s=bytearray(b'\1')*(B+1);s[:2]=b'\0\0'
  for p in range(2,int(B**.5)+1):
   if s[p]:s[p*p:B+1:p]=b'\0'*((B-p*p)//p+1)
  k=sum(s);data=f'11 {B} {k} {2**60}\n'+'0 '*k+'\n'
 z=subprocess.run([str(exe)],input=data,text=True,capture_output=True)
 return dict(B=B,code=z.returncode,stdout=z.stdout,stderr=z.stderr)
guard=[probe(5439),probe(5440),probe(10**9+1)]
assert [x['code'] for x in guard]==[0,2,2]
class Fake:
 def __init__(self,N):self.N=N
 def ellrootno(self,E):return 1
 def ellglobalred(self,E):return [self.N]
 def __call__(self,*a):raise AssertionError('coefficient preparation reached')
def forbidden(*a):raise AssertionError('expensive work reached')
lcert.bounds=forbidden;lcert.build=forbidden
caps=json.loads((h/'counts.json').read_text())['missing']
res=[]
for row in caps:
 N=row['N'];B=lcert.terms_for(N,1.)
 try:lcert.certify(Fake(N),None,tail=1.)
 except ValueError as e:
  assert 'more than' in str(e)
  res.append(dict(key=row['key'],terms=B,error=str(e)))
 else:raise AssertionError('not rejected')
assert all(x['terms']>10**9 for x in res)
exe.unlink()
out=dict(guard=guard,refused=res)
(h/'preflight.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
