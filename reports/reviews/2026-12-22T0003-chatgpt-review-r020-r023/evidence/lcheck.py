"""Independent finite checks of R-021. No full L-series is computed.
Run python3 lcheck.py REPO OUT. Uses exact rationals and elementary point counts.
"""
import csv,json,math,re,sys,subprocess,tempfile
from fractions import Fraction as F
from decimal import Decimal,localcontext
from pathlib import Path
import audit as a
def atan_interval(x,n=50):
    s=sum(((-1)**k*x**(2*k+1)/ (2*k+1) for k in range(n)),F(0))
    t=(-1)**n*x**(2*n+1)/(2*n+1)
    return min(s,s+t),max(s,s+t)
def expneg_interval(x,n=24):
    s=sum(((-x)**k/math.factorial(k) for k in range(n+1)),F(0))
    t=(-x)**(n+1)/math.factorial(n+1)
    return min(s,s+t),max(s,s+t)
def q_interval(N):
    a0,a1=atan_interval(F(1,5));b0,b1=atan_interval(F(1,239))
    pi0,pi1=16*a0-4*b1,16*a1-4*b0
    scale=10**35; sn=math.isqrt(N*scale**2)
    r0=2*pi0*scale/(sn+1);r1=2*pi1*scale/sn
    return expneg_interval(r1)[0],expneg_interval(r0)[1]
def tail_upper(Q,B):
    qh=F(Q+1,2**63); h=1-qh
    # -log(1-h) >= h + h²/2 + h³/3, and exp(z) >= its positive Taylor sum.
    z=(B+1)*(h+h*h/2+h*h*h/3)
    term=F(1); total=term
    for k in range(1,201):
        term*=z/k;total+=term
    return 4/((1-qh)*total)
def ap(co,p):
    a1,a2,a3,a4,a6=co
    if p==2:
        count=1+sum((y*y+a1*x*y+a3*y-x**3-a2*x*x-a4*x-a6)%p==0
                    for x in range(p) for y in range(p))
        return p+1-count
    z=0
    for x in range(p):
        d=((a1*x+a3)**2+4*(x**3+a2*x*x+a4*x+a6))%p
        if d: z+=1 if pow(d,(p-1)//2,p)==1 else -1
    return -z
def main():
    rows=a.rows("data/lvalues/lcert_c15_open_m101_150.csv")
    magma=json.loads(Path(__file__).with_name("magma-rerun.json").read_text())
    out=[]
    with tempfile.TemporaryDirectory() as td:
        binary=str(Path(td)/"lcert")
        subprocess.run(["gcc","-O2","-o",binary,str(a.ROOT/"src/lcert/lcert.c"),"-lm"],check=True)
        for r in rows:
            if (r["m"],r["n"],r["curve"]) not in (("109","84","e_minus"),("144","137","uv")):continue
            rec=next(x for x in magma if x["m"]==int(r["m"]) and x["n"]==int(r["n"]) and x["curve"]==r["curve"])
            co=list(map(int,re.search(r"EllipticCurve\(\[([^]]+)\]",rec["input"]).group(1).split(",")))
            N,B=int(r["conductor"]),int(r["terms"]);lo,hi=q_interval(N)
            q0,q1=int(lo*2**63),int(hi*2**63);assert q0==q1
            t=tail_upper(q0,B)
            M=2000;pr=[]
            for p in range(2,M+1):
                if all(p%q for q in pr if q*q<=p):pr.append(p)
            vals=[0]*(M+1);vals[1]=1
            for p in pr:
                v=ap(co,p); vals[p]=v
                pk=p;prev2,prev=1,v
                while pk<=M//p:
                    pk*=p; cur=prev*v if N%p==0 else prev*v-p*prev2
                    vals[pk]=cur;prev2,prev=prev,cur
            for n in range(2,M+1):
                p=next(p for p in pr if n%p==0);m=n;pk=1
                while m%p==0:m//=p;pk*=p
                if m!=1:vals[n]=vals[pk]*vals[m]
            with localcontext() as ctx:
                ctx.prec=45;q=Decimal(q0)/Decimal(2**63);power=Decimal(1);s=Decimal(0)
                for n in range(1,M+1):
                    power*=q;s+=Decimal(2*vals[n])*power/n
            aps=[ap(co,p) for p in pr]
            data=f"{N} {M} {len(pr)} {q0}\n"+" ".join(map(str,aps))+"\n"
            co_result=subprocess.run([binary],input=data,text=True,capture_output=True,check=True)
            cvals=dict(line.split(" ",1) for line in co_result.stdout.splitlines())
            delta=abs(Decimal(cvals["S"])-s)
            assert delta < Decimal("1e-15")
            out.append(dict(c_partial_sum=cvals["S"],c_decimal_difference=str(delta),m=int(r["m"]),n=int(r["n"]),curve=r["curve"],model=co,conductor_archived=N,
                  Qd=q0,q_floor_proved=True,tail_upper_rational_method=float(t),tail_archived=float(r["tail_bound"]),
                  stored_S=float(r["S"]),stored_R=float(r["round_bound"]),stored_test=abs(float(r["S"]))>float(r["tail_bound"])+float(r["round_bound"]),
                  independently_counted_primes=len(pr),partial_terms=M,partial_sum=str(s),
                  full_series_recomputed=False))
    Path(sys.argv[2],"lvalue-check.json").write_text(json.dumps(out,indent=2)+"\n")
    print("checked",len(out))
if __name__=="__main__":main()
