"""Instrument the supplied C sieve and compare each a_n to PARI ellan on controls."""
import csv, pathlib, subprocess, sys, json, ast, math
repo,prefix=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:3]);here=pathlib.Path(__file__).resolve().parent
src=(repo/'src/lcert/lcert.c').read_text()
mark='    if (got != k) return fail("wrong number of a_p");'
assert src.count(mark)==1
src=src.replace(mark,mark+'\n    for (long n=1;n<=B;n++) printf("A %ld %d\\n",n,a[n]);')
probe=here/'probe_lcert.c';probe.write_text(src)
exe=here/'probe-bin'
subprocess.run(['gcc','-O2','-fsanitize=undefined','-fno-sanitize-recover=all','-o',str(exe),str(probe),'-lm'],check=True)
gp=str(prefix/'bin/gp')
models=[[0,-1,1,-10,-20],[1,0,1,4,-6],[0,0,1,-1,0],[0,1,1,-2,0],
 [0,0,0,0,1],[0,-1,0,0,0]] # exclude singular below
models=models[:5]
m,n=109,30;U=m*m-n*n;V=2*m*n;W=m*m+n*n;R=U+V
a,b,c=2*W*R,-2*W*R,W*W+R*R
models.append([0,-a-b-c,0,a*b+a*c+b*c,-a*b*c])
B=10000;res=[]
for co in models:
 cmd=f'E=ellminimalmodel(ellinit({co}));N=ellglobalred(E)[1];print(N);print(ellan(E,{B}));forprime(p=2,{B},print1(ellap(E,p)," "));print();\n'
 p=subprocess.run([gp,'-fq'],input=cmd,text=True,capture_output=True,check=True)
 lines=p.stdout.splitlines();N=int(lines[0]);exact=ast.literal_eval(lines[1]);aps=list(map(int,lines[2].split()))
 data=f'{N} {B} {len(aps)} {2**62}\n'+' '.join(map(str,aps))+'\n'
 q=subprocess.run([str(exe)],input=data,text=True,capture_output=True,check=True)
 got=[int(l.split()[2]) for l in q.stdout.splitlines() if l.startswith('A ')]
 assert got==exact,(co,next(((i+1,x,y) for i,(x,y) in enumerate(zip(got,exact)) if x!=y),None))
 res.append(dict(model=co,N=N,B=B,matched=len(got),stderr=q.stderr))
exe.unlink()
(here/'coefficients-result.json').write_text(json.dumps(res,indent=2)+'\n')
print('Matched',sum(r['matched'] for r in res),'coefficients, UBSan enabled')
