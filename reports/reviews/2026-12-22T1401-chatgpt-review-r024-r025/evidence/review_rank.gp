\\ Independent curve construction and census for R-024.
\\ Pair Jacobian: y^2=x(x-(A-B)^2)(x-(A+B)^2).
\\ E2b uses the original X coordinate for the torsion-square test.
has_square_x(E, tg) = {
  my(v=tg[2], g=tg[3], P);
  if(#v==0, return(0));
  if(#v==1, for(i=0,v[1]-1,P=ellmul(E,g[1],i);if(#P==2 && P[1]!=0 && issquare(P[1]),return(1)));return(0));
  for(i=0,v[1]-1,for(j=0,v[2]-1,
    P=elladd(E,ellmul(E,g[1],i),ellmul(E,g[2],j));
    if(#P==2 && P[1]!=0 && issquare(P[1]),return(1))));
  return(0)
};
runrow(m,n,which) = {
  my(u=m^2-n^2,v=2*m*n,w=m^2+n^2,A,B,p,q,r,E,t,cl,ups=List(),z, sq=0, orig);
  if(which=="e2b",
    p=v^2*w^2;q=u^2*w^2;r=u^2*v^2;
    E=ellinit([0,p+q+r,0,p*q+p*r+q*r,p*q*r]);
    t=elltors(E);sq=has_square_x(E,t),
    if(which=="uv",A=u;B=v,if(which=="uw",A=u;B=w,error("bad curve")));
    E=ellminimalmodel(ellinit([0,-2*(A^2+B^2),0,(A^2-B^2)^2,0]));
    t=elltors(E);
    \\ Check explicit Jacobian against independent quartic conversion.
    orig=ellminimalmodel(ellinit(ellfromeqn(y^2-(x^2+A^2)*(x^2+B^2))));
    if(E[1..5]!=orig[1..5],error("quartic model mismatch"))
  );
  cl=ellisomat(E,,1)[1];
  for(i=1,#cl,
    setrand(1);
    z=alarm(60,ellrank(ellinit(cl[i])));
    if(type(z)=="t_ERROR", error(Str("rank failed: ",z)));
    listput(ups,z[2])
  );
  print("ROW|",m,"|",n,"|",which,"|",t[1],"|",sq,"|",#cl,"|",Vec(ups))
};
