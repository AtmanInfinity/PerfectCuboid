"""Record the points returned by GP ellrank for the positive-rank controls.
Usage: python3 pari_control_points.py GP EVIDENCE
"""
import json,subprocess,sys
from pathlib import Path
gp,d=sys.argv[1],Path(sys.argv[2])
rows=[json.loads(x) for x in (d/'pari-sample.jsonl').read_text().splitlines()]
out=[]
for r in sorted((r for r in rows if r['role']=='control_positive_rank'),key=lambda r:r['index']):
    code='setrand(1); E=ellinit('+str(r['listed_model'])+'); R=ellrank(E,0); print("RANK|",R[1],"|",R[2]); print("POINTS|",R[4]); for(i=1,#R[4],print("ORDER|",ellorder(E,R[4][i])));\n'
    try:
        p=subprocess.run([gp,'-q','-f'],input=code,text=True,capture_output=True,timeout=60)
        out.append(dict(index=r['index'],input=code,stdout=p.stdout,stderr=p.stderr,returncode=p.returncode))
    except subprocess.TimeoutExpired:
        out.append(dict(index=r['index'],input=code,status='timeout'))
(d/'pari-control-points.json').write_text(json.dumps(out,indent=2)+'\n')
