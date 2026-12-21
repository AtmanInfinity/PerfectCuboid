"""Rebuild a rank-zero proof for each excluded R-017 fiber; verify recorded torsion."""
import csv,sys,collections
sys.path.insert(0,'review20/src')
import descent_cert as dc,covering_census as cc
from fiber_curves import new_pari
P=new_pari()
with open('review20/data/census/covering_m101_150.csv') as f:rows=list(csv.DictReader(f))
counts=collections.Counter();sets={c:set() for c in ['e_plus','e_minus','e_tr']}
for r in rows:
 m,n=int(r['m']),int(r['n'])
 for c in sets:
  if r[c+'_rank0']=='True' and int(r[c+'_torsion'])==({'e_plus':8,'e_minus':8,'e_tr':4}[c]):sets[c].add((m,n))
 if r['excluded']!='True':continue
 names=r['excluded_by'].split()
 pf=[c for c in names if r[c+'_pf_rank0']=='True']
 c=(pf or names)[0]
 E=cc.covering_ell_curve(P,m,n,c)
 tors=int(P.elltors(E)[0]);assert tors==({'e_plus':8,'e_minus':8,'e_tr':4}[c])
 if pf:
  cert=dc.certify_isogeny_graph_2selmer(*cc.covering_curve_roots(m,n,c))
  assert dc.verify_isogeny_graph_certificate(cert) and cert['proved_rank0'],(m,n,c)
  method='verified_PARI_free'
 else:
  curves=list(P('(E)->apply(c->ellinit(c), ellisomat(E,,1)[1])')(E))
  bounds=[]
  for ec in curves:
   up=int(P.ellrank(ec)[1]);bounds.append(up)
   if up==0:break
  assert 0 in bounds,(m,n,c,bounds)
  method='PARI_ellrank'
 counts[method]+=1
 print('PASS',m,n,c,method,flush=True)
print('SUMMARY',dict(counts),'union',len(set.union(*sets.values())),'plus_or_minus',len(sets['e_plus']|sets['e_minus']),'tr_only',len(sets['e_tr']-(sets['e_plus']|sets['e_minus'])),flush=True)
