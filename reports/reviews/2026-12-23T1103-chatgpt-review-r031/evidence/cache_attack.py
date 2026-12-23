"""Repeat corruption, missing digest, forged digest, and foreign owner checks."""
import os,hashlib,tempfile,shutil,stat
from unittest.mock import patch
from pathlib import Path
from fiber_curves import new_pari
from lcert_census import curve_for
import lcert
p=new_pari(10**8,38);E=p.ellminimalmodel(curve_for(p,109,84,'e_minus')); N=int(p.ellglobalred(E)[0]); B=50000;Q,_=lcert.bounds(p,N,B)
with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{'TMPDIR':d}),patch.object(lcert,'CHUNK_PRIMES_SPAN',10000):
 with patch('shutil.rmtree'):
  original=lcert.run_sum_apgen(p,E,N,B,Q)
  caches=list((Path(d)/'lcert_ap_cache').iterdir());assert len(caches)==1
  cache=caches[0]; print('created mode',oct(stat.S_IMODE(cache.stat().st_mode)),'owner',cache.stat().st_uid==os.getuid())
  chunks=sorted(cache.glob('*.ap'),key=lambda x:int(x.name.split('_')[0]))
  f=chunks[0]; data=f.read_bytes().split(); old=data[3]; data[3]=b'1' if old!=b'1' else b'0'
  f.write_bytes(b' '.join(data)+b'\n')  # corruption, old hash
  chunks[1].with_name(chunks[1].name+'.sha256').unlink()
  with patch.object(lcert.subprocess,'call',wraps=lcert.subprocess.call) as calls:
   fixed=lcert.run_sum_apgen(p,E,N,B,Q,workers=2)
   print('corrupt + missing: recomputed chunks',calls.call_count,'same sum',fixed==original)
  assert fixed==original and calls.call_count==2
  data=f.read_bytes().split(); data[3]=b'1' if data[3]!=b'1' else b'0'
  b=b' '.join(data)+b'\n';f.write_bytes(b);Path(str(f)+'.sha256').write_text(hashlib.sha256(b).hexdigest()+'\n')
  with patch.object(lcert.subprocess,'call',wraps=lcert.subprocess.call) as calls:
   forged=lcert.run_sum_apgen(p,E,N,B,Q)
   print('forged bytes + hash: recomputed',calls.call_count,'sum changed',forged!=original)
  assert calls.call_count==0 and forged!=original
  real_stat=os.stat
  def foreign(path,*a,**kw):
   s=real_stat(path,*a,**kw)
   if os.fspath(path)==str(cache):
    v=list(s);v[4]=os.getuid()+1;return os.stat_result(v)
   return s
  with patch.object(os,'stat',side_effect=foreign),patch.object(lcert.subprocess,'call',wraps=lcert.subprocess.call) as calls:
   separate=lcert.run_sum_apgen(p,E,N,B,Q)
  print('simulated foreign owner: recomputed',calls.call_count,'same sum',separate==original)
  assert calls.call_count==len(chunks) and separate==original
