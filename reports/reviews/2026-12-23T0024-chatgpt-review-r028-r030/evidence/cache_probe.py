import os, tempfile, shutil, json
from unittest.mock import patch
from cypari2 import Pari
import lcert
p=Pari()
E=p.ellinit([1,1,1,-10,-10]); N=int(p.ellglobalred(E)[0]); B=100
q,_=lcert.bounds(p,N,B)
with tempfile.TemporaryDirectory() as d:
    os.environ['TMPDIR']=d
    # Keep finished chunks to simulate a previously completed interrupted run.
    with patch('shutil.rmtree',lambda *a,**k: None):
        baseline=lcert.run_sum_apgen(p,E,N,B,q)
    from pathlib import Path
    files=list(Path(d).glob('lcert_ap_cache/*/*.ap'))
    assert len(files)==1
    tokens=files[0].read_text().split()
    # Alter a_7 to another integer satisfying Hasse's bound.
    original=tokens[3]; tokens[3]='0' if original!='0' else '1'
    files[0].write_text(' '.join(tokens)+'\n')
    poisoned=lcert.run_sum_apgen(p,E,N,B,q)
    print(json.dumps(dict(original_a7=original,altered_a7=tokens[3],
        baseline_stdout=baseline[0],poisoned_stdout=poisoned[0],
        baseline_exit=baseline[2],poisoned_exit=poisoned[2],
        changed=baseline[0]!=poisoned[0]),indent=2))
