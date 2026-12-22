"""Check each segmented-kernel coefficient against GP ellan on small controls."""
import pathlib,subprocess,sys,os,ast,json
P=pathlib.Path(sys.argv[1]).resolve();h=pathlib.Path(__file__).resolve().parent
exe=h/'segment-test'
subprocess.run(['gcc','-O3','-std=c11','-D_DEFAULT_SOURCE','-fno-fast-math','-fsanitize=undefined','-fno-sanitize-recover=all',
 '-I'+str(P/'include'),str(h/'independent_segment.c'),'-L'+str(P/'lib'),'-Wl,-rpath,'+str(P/'lib'),
 '-lpari','-lgmp','-lm','-o',str(exe)],check=True)
results=[]
for co in ([0,-1,1,-10,-20],[1,0,1,4,-6],[0,0,1,-1,0],[0,1,1,-2,0],[0,0,0,0,1]):
 B=10000
 p=subprocess.run([str(P/'bin/gp'),'-fq'],input=f'E=ellminimalmodel(ellinit({co}));print(ellglobalred(E)[1]);print(ellan(E,{B}));\n',text=True,capture_output=True,check=True)
 n,s=p.stdout.splitlines();a=ast.literal_eval(s)
 z=subprocess.run([str(exe),n,str(B),str(2**62),str(co).replace(' ','')],env={**os.environ,'DUMP_COEFF':'1'},text=True,capture_output=True,check=True)
 b=[int(l.split()[2]) for l in z.stdout.splitlines() if l.startswith('A ')]
 assert a==b
 results.append(dict(model=co,conductor=int(n),matched=len(b),stderr=z.stderr))
exe.unlink()
(h/'segment-controls.json').write_text(json.dumps(results,indent=2)+'\n')
print('Matched',sum(x['matched'] for x in results),'coefficients')
