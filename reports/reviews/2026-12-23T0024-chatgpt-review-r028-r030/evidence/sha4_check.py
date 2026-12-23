from cypari2 import Pari
from lcert import certify
p=Pari();p.allocatemem(200000000,1000000000);p('default(realprecision,60)')
for name,v in [('571a1',[0,-1,1,-929,-10595]),('960d1',[0,-1,0,-900,-10098])]:
 E=p.ellinit(v); r=certify(p,E,tail=1e-15)
 print(name,'rank bounds',p.ellrank(E),'L1',p.ellL1(E),'BSD denominator',p.ellbsd(E),'ratio',p.ellL1(E)/p.ellbsd(E),'S',r['S'],'certified',r['certified'])
