"""Recompute requested sums using independent_sum.c, shared apgen.c for prime traces.
Run from repository root. Ordered bounded parallel chunks, no reused caches.
"""
import csv, os, subprocess, tempfile, shutil, json, time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D, localcontext, ROUND_FLOOR
from pathlib import Path
from cypari2 import Pari
import lcert
from fiber_curves import e2_curve
p=Pari();p.allocatemem(200000000,1000000000)
root=Path(os.environ['ROOT'])
exe=root/'out/evidence/independent_sum'
with open('data/lvalues/lcert_c18_e2b_m101_150.csv') as f: rows=list(csv.DictReader(f))
completed={(int(x['m']),int(x['n'])) for x in map(json.loads, open(root/'out/evidence/full-sums.jsonl'))}
rows=[r for r in rows if (int(r['m']),int(r['n'])) not in completed]
with open(root/'out/evidence/full-sums.jsonl','a') as log, ThreadPoolExecutor(max_workers=4) as pool:
    for row in rows:
        m,n=int(row['m']),int(row['n']); B=int(row['terms']); N=int(row['conductor'])
        E=p.ellminimalmodel(e2_curve(p,m,n,'e2b'))
        with localcontext() as c:
            c.prec=75
            pi=D('3.141592653589793238462643383279502884197169399375105820974944592307816406')
            q=(-2*pi/D(N).sqrt()).exp()
            Q=int((q*D(2)**63).to_integral_value(rounding=ROUND_FLOOR))
        head=[lcert.build_apgen(),*lcert.short_model_roots(p,E),str(E[9]),str(E[10]),str(int(p.elltors(E)[0]))]
        sp=sorted({2,3}|{int(z) for z in p.factor(abs(int(E[11])))[0]})
        tail=[v for z in sp if z<=B for v in (str(z),str(int(p.ellap(E,z))))]
        start=time.monotonic()
        print('start',m,n,B,flush=True)
        with tempfile.TemporaryDirectory(dir=root/'tmp') as td:
            def generate(i):
                lo=2+i*10_000_000; hi=min(B,lo+9_999_999)
                path=Path(td)/str(i)
                with open(path,'wb') as f:
                    subprocess.run(head+[str(lo),str(hi)]+tail,stdout=f,check=True)
                return path
            proc=subprocess.Popen([str(exe),str(B),str(N),str(Q)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=False)
            count=(B-2)//10_000_000+1
            pending={i:pool.submit(generate,i) for i in range(min(4,count))}
            for i in range(count):
                path=pending.pop(i).result()
                with open(path,'rb') as f: shutil.copyfileobj(f,proc.stdin,1<<20)
                path.unlink()
                if i+4<count: pending[i+4]=pool.submit(generate,i+4)
                if i%25==0: print('chunk',m,n,i+1,count,'seconds',round(time.monotonic()-start),flush=True)
            proc.stdin.close()
            output=proc.stdout.read().decode(); code=proc.wait()
            if code: raise RuntimeError(f'independent_sum exit {code}')
        S=float(next(s.split()[1] for s in output.splitlines() if s.startswith('S ')))
        result=dict(m=m,n=n,B=B,N=N,Qd=Q,stdout=output,stored_S=row['S'],difference=S-float(row['S']),
                    seconds=round(time.monotonic()-start,1))
        log.write(json.dumps(result)+'\n');log.flush()
        print('result',json.dumps(result),flush=True)
