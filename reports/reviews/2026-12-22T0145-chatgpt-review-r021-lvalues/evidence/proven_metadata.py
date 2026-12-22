"""Check the seven models with PARI's proven-factor mode.
Usage: python proven_metadata.py sample.csv /path/to/gp output.json
"""
import csv,json,subprocess,sys,time
sample,gp,out=sys.argv[1:4];res=[]
for r in csv.DictReader(open(sample)):
    inp=f"""default(factor_proven,1);default(parisizemax,1000000000);
E=ellminimalmodel(ellinit({r['a_invariants']}));
F=factor(abs(E.disc)); ok=1; for(i=1,matsize(F)[1],if(!isprime(F[i,1]),ok=0));
print("META|",ellglobalred(E)[1],"|",ellrootno(E),"|",elltors(E)[1]);
print("DISCF|",F);print("PROVEN|",ok);
"""
    t=time.monotonic()
    p=subprocess.run([gp,'-q','-f'],input=inp,text=True,capture_output=True,timeout=180,check=True)
    f={s.split('|',1)[0]:s.split('|',1)[1] for s in p.stdout.splitlines() if '|' in s}
    assert list(map(int,f['META'].split('|')))==[int(r['conductor']),1,int(r['required_torsion'])]
    assert f['PROVEN']=='1'
    res.append(dict(m=r['m'],n=r['n'],curve=r['curve'],input=inp,stdout=p.stdout,stderr=p.stderr,
                    seconds=round(time.monotonic()-t,3),match=True))
json.dump(res,open(out,'w'),indent=2);print('Proven-factor metadata matched',len(res))
