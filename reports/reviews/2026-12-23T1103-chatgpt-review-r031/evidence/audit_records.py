import json,csv,hashlib,collections,math,sys
from pathlib import Path
from decimal import Decimal,localcontext,ROUND_FLOOR
from fractions import Fraction
root=Path(__file__).parent; snap=root/'snapshot'; inp=(root/'input' if (root/'input/review-request.json').exists() else next((root/'input').iterdir()))
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def key(r):return int(r['m']),int(r['n']),r['curve']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
req=json.loads((inp/'review-request.json').read_text())
for r in req['files']:
 p=snap/r['path']; assert sha(p)==r['sha256']; _=p.read_bytes()
for line in (inp/'SHA256SUMS.txt').read_text().splitlines():
 h,p=line.split('  ',1); assert sha(inp/p)==h,p
batches=[rows(snap/f'data/lvalues/lcert_c18_batch{i}_m151_250.csv') for i in (1,2,3)]
allrows={key(r):r for b in batches for r in b}
assert len(allrows)==sum(map(len,batches))
logs={}
for typ in ('open','large'):
 p=inp/f'logs/lcert_c18_{typ}_m151_250.csv.log.jsonl'
 events=[json.loads(s) for s in p.open()]
 ok={tuple(e['job']):e['t'] for e in events if e['event']=='job' and e.get('outcome')=='ok'}
 logs[typ]=(events,ok)
openjobs={key(r) for r in rows(snap/'data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv')}
largejobs={key(r) for r in rows(snap/'data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv')}
missing=openjobs-set(allrows)
certs=collections.defaultdict(list)
for k,r in allrows.items():
 if r['certified']=='True':certs[k[:2]].append(k)
ok={**logs['open'][1],**logs['large'][1]}
print('batches',[(len(b),sum(r['certified']=='True' for r in b)) for b in batches])
print('open jobs',len(openjobs),'large jobs',len(largejobs),'batch3 open',len({key(r) for r in batches[2]} & openjobs),'large',len({key(r) for r in batches[2]} & largejobs))
print('missing open',len(missing),'all with cert',sum(bool(certs[k[:2]]) for k in missing),'missing successful logs',len(set(allrows)-set(ok)), 'success logs not in batches',len(set(ok)-set(allrows)))
print('large rows',len(set(allrows)&largejobs),'large missing',len(largejobs-set(allrows)))
print('batch3 cert curves',collections.Counter(r['curve'] for r in batches[2] if r['certified']=='True'))
for k in sorted(missing):
 c=certs[k[:2]]
 assert c,('no cert',k)
 print('skip',k,'cert',c,'time',[(x,ok.get(x)) for x in c])
print('explicit skips',[(e['job'],e['reason']) for e in logs['open'][0] if e['event']=='skip'])
# Independently compute dyadic q floor and analytic tail with Decimal 90 digits.
with localcontext() as ctx:
 ctx.prec=90
 def atan(k,n):
  x=Decimal(1)/k; t=x; s=Decimal(0)
  for i in range(n):
   s+=t/(2*i+1);t*= -x*x
  return s
 pi=16*atan(5,80)-4*atan(239,30)
 count=below=cert_count=0; details=[]
 for f in sorted((snap/'data/lvalues').glob('*.csv')):
  n=b=c=0
  for r in rows(f):
   if 'terms' not in r or 'tail_bound' not in r:continue
   N=int(r['conductor']); B=int(r['terms']); q=(-2*pi/Decimal(N).sqrt()).exp()
   Q=int((q*2**63).to_integral_value(rounding=ROUND_FLOOR)); qh=Decimal(Q+1)/2**63
   T=4*qh**(B+1)/(1-qh); stored=Decimal.from_float(float(r['tail_bound']))
   if stored<T:b+=1
   if r.get('certified')=='True':
    c+=1
    rb=Decimal.from_float(float(r['round_bound'])); ulp=Decimal.from_float(math.ulp(float(r['round_bound'])))
    s=abs(Decimal.from_float(float(r['S']))) - Decimal.from_float(math.ulp(float(r['S'])))
    assert s>T+rb+ulp,(f.name,r['m'],r['n'])
   n+=1
  if n: print('bounds',f.name,n,'tail rounded low',b,'cert',c);count+=n;below+=b;cert_count+=c
 print('bounds total',count,below,cert_count)
