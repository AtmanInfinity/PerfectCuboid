import csv, math, random, json
from cypari2 import Pari
from sympy import factorint
from lcert_census import curve_for
p=Pari(); p.allocatemem(400000000,1500000000)
def roots_model(roots):
    a,b,c=roots
    return p.ellinit([0,-a-b-c,0,a*b+a*c+b*c,-a*b*c])
def model(m,n,c):
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    if c=='e2b': return roots_model([-V*V*W*W,-U*U*W*W,-U*U*V*V])
    if c in ('uv','uw','vw'):
        A,B={'uv':(U,V),'uw':(U,W),'vw':(V,W)}[c]
        return roots_model([0,(A-B)**2,(A+B)**2])
    if c in ('e_plus','e_minus'):
        R=U+V if c=='e_plus' else U-V
        return roots_model([2*W*R,-2*W*R,W*W+R*R])
    d=math.prod(int(q) for q,e in factorint(2*U*V).items() if e%2)
    return roots_model([0,-d*(U-V)**2,d*(U+V)**2] if c=='e_tr' else [0,d*(U-V)**2,-d*(U+V)**2])
