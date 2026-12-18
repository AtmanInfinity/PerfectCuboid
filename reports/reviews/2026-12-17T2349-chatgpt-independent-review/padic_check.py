#!/usr/bin/env python3
"""Reproduce the documented PARI model-change example and test three controls."""
import json,os
from pathlib import Path
import cypari2
p=cypari2.Pari()
E=p.ellinit([0,0,1,-1,0]); P=p('[0,0]'); l=5; n=8
change=p('(e)->my(v);ellminimalmodel(e,&v);v')
def h(E,P):
 v=p.ellpadicheight(E,l,n,P)
 return v[0]-p.ellpadics2(E,l,n)*v[1]
out={'version':str(p.version()),'base_height':str(h(E,P)),'changes':[]}
for v in [[1,3,0,0],[1,0,1,0],[1,0,0,2],[1,1,1,1],[2,0,0,0]]:
 F=p.ellchangecurve(E,v); Q=p.ellchangepoint(P,v)
 a=p.ellpadicheight(E,l,n,P); b=p.ellpadicheight(F,l,n,Q)
 s=p.ellpadics2(E,l,n); t=p.ellpadics2(F,l,n)
 out['changes'].append(dict(change=v,difference=str(h(E,P)-h(F,Q)),
   f_difference=str(b[0]-a[0]),g_difference=str(b[1]-a[1]),s2_difference=str(t-s),
   minimal_difference=str(h(p.ellminimalmodel(E),p.ellchangepoint(P,change(E)))-
                          h(p.ellminimalmodel(F),p.ellchangepoint(Q,change(F))))))
path=Path(os.environ['OUTPUT'])/'padic.json'; path.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
