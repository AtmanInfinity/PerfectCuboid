"""Selected rank certificates, QC replays, and guard counts."""
import sys,csv,collections
sys.path.insert(0,'review20/src')
import descent_cert as dc,covering_census as cc
from fiber_curves import new_pari
from covering_qc import prove_fiber
from t2_qc import prove_fiber_t2
P=new_pari()
for m,n,name in [(101,32,'e_plus'),(101,10,'e_minus'),(101,4,'e_tr')]:
 roots=cc.covering_curve_roots(m,n,name)
 cert=dc.certify_isogeny_graph_2selmer(*roots)
 ok=dc.verify_isogeny_graph_certificate(cert)
 E=cc.covering_ell_curve(P,m,n,name)
 print('certificate',m,n,name,'verified',ok,'rank_upper',cert['rank_upper'],'PARI',list(P.ellrank(E))[:2],flush=True)
for m,n,fam in [(101,36,'X_puv'),(101,84,'X_pm')]:
 r=prove_fiber(P,m,n,families=(fam,),max_effort=0,sat_B=500,ell_max=4000)
 print('covering',m,n,fam,r,flush=True)
for m,n,pair in [(104,3,('uv','vw')),(101,84,('uw','vw'))]:
 r=prove_fiber_t2(P,m,n,pairs=(pair,),max_effort=0,sat_B=500,ell_max=4000)
 print('t2',m,n,pair,r,flush=True)
def rows(name):
 with open('review20/data/census/'+name) as f:return list(csv.DictReader(f))
r=rows('covering_m101_150.csv')
print('covering',len(r),'other_classes',collections.Counter(x['other_classes'] for x in r))
for c in ['e_plus','e_minus','e_tr']:
 print(c,'rank0',sum(x[c+'_rank0']=='True' for x in r),'pf',sum(x[c+'_pf_rank0']=='True' for x in r))
print('any pf among excluded',sum(x['excluded']=='True' and any(x[c+'_pf_rank0']=='True' for c in ['e_plus','e_minus','e_tr']) for x in r))
for f in ['covering_qc_m101_150.csv','t2_qc_m101_150.csv']:
 r=[x for x in rows(f) if x['excluded']=='True']
 print(f,len(r),collections.Counter(x.get('family',x.get('pair')) for x in r))
