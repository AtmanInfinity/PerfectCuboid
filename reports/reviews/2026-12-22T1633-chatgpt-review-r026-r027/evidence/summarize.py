import csv,json,pathlib,collections
h=pathlib.Path(__file__).resolve().parent;r=h.parent/'repo'
read=lambda p:list(csv.DictReader((r/p).open()))
key=lambda x:(int(x['m']),int(x['n']))
main={key(x):x for x in read('data/census/covering_m151_250.csv')}
trace={key(x):x for x in read('data/census/covering_etr_m151_250.csv')}
pf={key(x):x for x in map(json.loads,(h/'pf-results.jsonl').open())}
coupled={key(x):x for x in map(json.loads,(h/'coupled-results.jsonl').open())}
gp={}
for l in (h/'coupled-gp.out').open():
 if l.startswith('C|'):
  _,m,n,d,s,i,f,o=l.strip().split('|');gp[int(m),int(n)]=tuple(map(int,(d,s,i,f,o)))
names=['e_plus','e_minus','e_tr','e_tr_m1'];torsions=[8,8,4,4]
rank={};errors=[]
for f in sorted((h/'rank-run').glob('*.out')):
 for l in f.open():
  if not l.startswith('ROW|'):errors.append(l);continue
  _,m,n,c,t,s,up=l.strip().split('|');m,n,c,t,s=map(int,(m,n,c,t,s))
  rank[m,n,c-1]=(t,s,list(map(int,up.strip('[]').split(','))))
if len(rank)!=4*len(main):errors.append(['missing_rank',4*len(main)-len(rank)])
count=collections.Counter();excluded=set();onlytr=0;pf_fib=set();mismatch=[];gpmis=[]
for k,r0 in main.items():
 if coupled[k].get('error') or coupled[k].get('differences'):mismatch.append([k,'coupled'])
 if gp.get(k)!=tuple(int(r0[x]) for x in ('selmer_dim','survivors','id_classes','inf_classes','other_classes')):gpmis.append(k)
 for field in ('e_tr_torsion','e_tr_pf_rank0','e_tr_iso_size','e_tr_iso_upper','e_tr_rank0','e_tr_m1_torsion','e_tr_m1_pf_rank0','e_tr_m1_iso_size','e_tr_m1_iso_upper','e_tr_m1_rank0'):
  if r0[field]!=trace[k][field]:mismatch.append([k,field])
 settles=[]
 for c,(name,expected) in enumerate(zip(names,torsions)):
  if (*k,c) not in rank:continue
  t,s,upper=rank[*k,c]
  if (t,s,upper)!=(int(r0[name+'_torsion']),int(r0[name+'_iso_size']),list(map(int,r0[name+'_iso_upper'].split()))):mismatch.append([k,name,'rank'])
  pfok=pf[k].get('verified',{}).get(name,False)
  if r0[name+'_pf_rank0']=='True' and not pfok:mismatch.append([k,name,'pf'])
  if pfok:pf_fib.add(k)
  rank0=pfok or 0 in upper
  if rank0!=(r0[name+'_rank0']=='True'):mismatch.append([k,name,'rank0'])
  if rank0 and t==expected and int(r0['other_classes'])==0:
   settles.append(name);count[name]+=1
 if settles:
  excluded.add(k)
  if settles==['e_tr']:onlytr+=1
 if ' '.join(settles)!=r0['excluded_by'] or bool(settles)!=(r0['excluded']=='True'):mismatch.append([k,'excluded'])
batch=read('data/lvalues/lcert_c18_batch1_m151_250.csv');cert=[x for x in batch if x['certified']=='True'];by=collections.Counter(x['curve'] for x in cert)
new={key(x) for x in cert if x['curve'] in ('uv','uw') or int(main[key(x)]['other_classes'])==0}
r024={key(x) for x in read('data/census/jobs/undecided_after_r024_m151_250.csv')}
r026={key(x) for x in read('data/census/jobs/undecided_after_r026_m151_250.csv')}
open_final={key(x) for x in read('data/census/open_fibers_m151_250.csv')}
d=dict(coupled_rows=len(coupled),gp_rows=len(gp),gp_mismatches=gpmis,rank_records=len(rank),rank_errors=errors,
 mismatches=mismatch,rank0_counts=dict(count),newly_excluded=len(excluded),only_trace=onlytr,pari_free_fibers=len(pf_fib),
 after_r026_matches=r024-excluded==r026,batch_rows=len(batch),certificates=len(cert),certificates_by_curve=dict(by),
 noncertified=len(batch)-len(cert),noncert_small=sum(abs(float(x['S']))<1e-4 for x in batch if x['certified']=='False'),
 newly_excluded_lvalues=len(new),after_r027_matches=r026-new==open_final,open_final=len(open_final),
 excluded_r026=8125-len(r026),excluded_r027=8125-len(open_final))
(h/'census-summary.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
