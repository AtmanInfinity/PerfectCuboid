\\ Independent construction of the four covering curves for R-026.
sqfree(n) = {my(f=factor(n),s=1);for(i=1,matsize(f)[1],if(f[i,2]%2,s*=f[i,1]));s};
row(m,n) = {
  my(u=m^2-n^2,v=2*m*n,w=m^2+n^2,d=sqfree(2*u*v),roots,co,E,cl,t,ups,z);
  for(c=1,4,
    if(c<=2, my(r=if(c==1,u+v,u-v));roots=[2*w*r,-2*w*r,w^2+r^2],
      if(c==3,roots=[0,-d*(u-v)^2,d*(u+v)^2],roots=[0,d*(u-v)^2,-d*(u+v)^2]));
    co=[0,-sum(i=1,3,roots[i]),0,roots[1]*roots[2]+roots[1]*roots[3]+roots[2]*roots[3],-prod(i=1,3,roots[i])];
    E=ellminimalmodel(ellinit(co));t=elltors(E)[1];cl=ellisomat(E,,1)[1];ups=List();
    for(i=1,#cl,setrand(1);z=alarm(30,ellrank(ellinit(cl[i])));listput(ups,z[2]));
    print("ROW|",m,"|",n,"|",c,"|",t,"|",#cl,"|",Vec(ups))
  )
};
