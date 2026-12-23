"""Recompute the 22 R-031 sums using independent_sum.c and the repository apgen.
The coefficient generator is shared. Sample comparisons to PARI are separate."""
import json,subprocess,os,time,concurrent.futures,sys,math
from pathlib import Path
from fractions import Fraction
root=Path(__file__).resolve().parent
jobs=json.loads((root/'jobs.json').read_text())
def run(j):
 t=time.monotonic()
 with open(root/'sum-errors.log','ab') as err:
  ap=subprocess.Popen(j['args']+['2',str(j['B'])]+j['special'],stdout=subprocess.PIPE,stderr=err)
  try:
   s=subprocess.run([str(root/'independent_sum'),str(j['B']),str(j['N']),str(j['Q'])],stdin=ap.stdout,stdout=subprocess.PIPE,stderr=err,text=True,timeout=7200)
   ap.stdout.close()
   code=ap.wait(timeout=30)
  except BaseException:
   ap.kill();ap.wait();raise
 if s.returncode or code: raise RuntimeError((s.returncode,code,s.stdout))
 vals=dict(l.split() for l in s.stdout.splitlines())
 v=float(vals['S']); a=float(vals['ABSUM'])
 # Compare with stored S. The new summation uses a different ordering and grouping.
 return dict(m=j['m'],n=j['n'],curve=j['curve'],S_ind=vals['S'],absum=vals['ABSUM'],S_stored=j['S'],difference=v-float(j['S']),seconds=round(time.monotonic()-t,1),tail=float(Fraction(j['tail_exact'])),certified=abs(v)>float(Fraction(j['tail_exact']))+64*(j['B']+1)*2**-64*a)
if __name__=='__main__':
 sel=[j for j in jobs if j['certified']]
 with open(root/'independent-sums.jsonl','a',buffering=1) as f,concurrent.futures.ThreadPoolExecutor(max_workers=int(sys.argv[1]) if len(sys.argv)>1 else 8) as pool:
  for future in concurrent.futures.as_completed([pool.submit(run,j) for j in sel]):
   try: result=future.result()
   except Exception as e: result={'error':repr(e)}
   print(json.dumps(result),file=f,flush=True)
   print(json.dumps(result),flush=True)
