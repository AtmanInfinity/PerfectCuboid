"""Validate shifted segment coefficients against PARI ellan."""
import ast,json,os,pathlib,subprocess,sys
P=pathlib.Path(sys.argv[1]).resolve();h=pathlib.Path(__file__).resolve().parent
exe=h/'tail-control-bin'
subprocess.run(['gcc','-O3','-std=c11','-D_DEFAULT_SOURCE','-fno-fast-math',
 '-fsanitize=undefined','-fno-sanitize-recover=all','-I'+str(P/'include'),
 str(h/'independent_segment_tail.c'),'-L'+str(P/'lib'),'-Wl,-rpath,'+str(P/'lib'),
 '-lpari','-lgmp','-lm','-o',str(exe)],check=True)
out=[]
try:
 for co in ([0,-1,1,-10,-20],[1,0,1,4,-6],[0,0,1,-1,0]):
  z=subprocess.run([str(P/'bin/gp'),'-fq'],input=f'E=ellminimalmodel(ellinit({co}));print(ellglobalred(E)[1]);print(ellan(E,10000));\n',text=True,capture_output=True,check=True)
  N,ls=z.stdout.splitlines();coeff=ast.literal_eval(ls)
  r=subprocess.run([str(exe),N,'10000',str(2**62),str(co).replace(' ','')],
      env={**os.environ,'START_N':'5001','DUMP_COEFF':'1'},text=True,capture_output=True,check=True)
  got=[tuple(map(int,l.split()[1:])) for l in r.stdout.splitlines() if l.startswith('A ')]
  assert got==list(enumerate(coeff[5000:],5001))
  out.append(dict(model=co,N=int(N),start=5001,end=10000,matched=len(got)))
finally:exe.unlink(missing_ok=True)
(h/'tail-controls.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
