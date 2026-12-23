"""Run isolated mutation tests. 'gens' is a slow integration test."""
import os, pathlib, shutil, subprocess, sys, tempfile
root=pathlib.Path(__file__).resolve().parents[1]/'snapshot'
cases={
 'shift':('bseries.py','g.s * N + g.b + j * n for n in range(N)','g.s * N + g.b + j * n + 1 for n in range(N)','tests/test_bseries.py::test_shift_tail_error_is_attained'),
 'compose':('bseries.py','out = [x + err for x in out]','out = [x for x in out]','tests/test_bseries.py::test_compose_small_carries_the_omitted_error'),
 'precision':('covering_qc_series.py','elif known - vlg < 2:','elif False:','tests/test_covering_qc_series.py::test_k_needs_two_digits_of_the_quotient'),
 'gens':('covering_qc_series.py','gens=qc.G','gens=None','tests/test_covering_qc_series.py::test_proved_candidates_and_sieve_on_101_4'),
}
for name in sys.argv[1:] or ['shift','compose','precision']:
 if name=='env':
  filename='bseries.py';test='tests/test_bseries.py::test_env_min_from_looks_past_any_window'
 else:filename,old,new,test=cases[name]
 with tempfile.TemporaryDirectory() as tmp:
  dest=pathlib.Path(tmp)/'src'
  shutil.copytree(root/'src',dest,ignore=shutil.ignore_patterns('__pycache__'))
  f=dest/filename;s=f.read_text()
  if name=='env':
   start=s.index('    def env_min_from(');end=s.index('    def vlow(',start)
   s=s[:start]+'    def env_min_from(self, K):\n        return min(self.env(k) for k in range(K, K+400))\n\n'+s[end:]
  else:
   assert old in s;s=s.replace(old,new)
  f.write_text(s)
  r=subprocess.run([sys.executable,'-m','pytest','-q',test],cwd=root,
      env={**os.environ,'PYTHONPATH':str(dest)},capture_output=True,text=True)
  print(name,'exit',r.returncode,flush=True)
  print('\n'.join((r.stdout+r.stderr).splitlines()[-5:]),flush=True)
