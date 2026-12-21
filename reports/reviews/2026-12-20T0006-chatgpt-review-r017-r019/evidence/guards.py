"""Check CSV joins and enumerate the primitive fibers independently."""
import csv,math,collections
def rows(p):
 with open('review20/data/'+p) as f:return list(csv.DictReader(f))
def key(r):return int(r['m']),int(r['n'])
expected={(m,n) for m in range(101,151) for n in range(1,m) if math.gcd(m,n)==1 and (m-n)%2}
cover=rows('census/covering_m101_150.csv')
assert len(expected)==2542 and len(cover)==423 and len({key(r) for r in cover})==423 and {key(r) for r in cover} <= expected
c={key(r):r for r in cover}
for name in ['covering_lcert_m101_150.csv','covering_lcert_r019_m101_150.csv']:
 r=rows('lvalues/'+name)
 assert all(c[key(x)]['other_classes']=='0' for x in r)
 print(name,'rows',len(r),'all other_classes=0',True,'certified',sum(x['certified']=='True' for x in r),'max N',max(int(x['conductor']) for x in r))
print('primitive fibers',len(expected),'covering guard zero',sum(x['other_classes']=='0' for x in cover))
