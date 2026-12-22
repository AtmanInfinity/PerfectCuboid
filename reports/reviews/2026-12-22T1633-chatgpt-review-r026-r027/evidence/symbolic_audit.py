"""Symbolic checks of the two polynomial identities in covering-exclusions §§3,4.1."""
import sympy as s,pathlib,json
h=pathlib.Path(__file__).resolve().parent
yu,yv,yw,w,t,u,v=s.symbols('yu yv yw w t u v')
I=s.I
variables=[yu,yv,yw,w,t,u,v]
mods=[yu**2-t**2-u**2,yv**2-t**2-v**2,yw**2-t**2-w**2,w**2-u**2-v**2]
def zero(expr):
 _,r=s.reduced(expr,mods,*variables,domain=s.QQ_I)
 assert r==0
S=(1-I)*(yw+t)*(u+I*v)*(w*yu+u*yw-I*v*t)*(w*yv+v*yw+I*u*t)
rhs=2*(w*yu+u*yw)*(w*yv+v*yw)*w**4*((yw+t)**4-(u+I*v)**4)
zero(S*S-rhs)
R=(yu+yv)*(yu*yv-u*v)+yw*(yu*yv+t*t-u*v)
zero(R**2-2*(yu+yw)*(yv+yw)*(yu*yv-u*v)*(t*t-u*v+yu*yv))
# The real period-independent trace scaling follows from these roots.
z=s.symbols('z')
zero((2*u*v-w**2)+(u-v)**2)
zero((2*u*v+w**2)-(u+v)**2)
(h/'symbolic-audit.json').write_text(json.dumps(dict(infinity_identity=True,identity_cross_cover=True,trace_root_scaling=True,ring='Q(i)[yu,yv,yw,w,t,u,v] modulo four monic quadrics'),indent=2)+'\n')
print('PASS symbolic identities')
