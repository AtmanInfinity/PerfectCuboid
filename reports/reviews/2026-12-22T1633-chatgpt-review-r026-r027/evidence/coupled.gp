\\ Independent F2 elimination and good-prime sieve. Local data are supplied by
\\ coupled_export.py, whose local witness and Hensel searches are independent.
sfcheck(n)={my(f=factor(abs(n)),v=if(n<0,-1,1));for(i=1,matsize(f)[1],if(f[i,2]%2,v*=f[i,1]));v};
checkrow(z)={
 my(m=z[1],n=z[2],u=z[3],v=z[4],ng=z[5],gens=z[6],eq=z[7],imgs=z[8],nc=10*ng);
 my(piv=vector(nc),free=List(),x,r,k,part,ns=0,ni=0,nf=0,no=0,good=1,s,slot,mask,p,bits,dim);
 for(i=1,#eq,
  x=eq[i][1];r=eq[i][2];
  while(x,k=logint(x,2)+1;if(piv[k]==0,piv[k]=[x,r];x=0;r=0,
   x=bitxor(x,piv[k][1]);r=bitxor(r,piv[k][2])));
  if(r,error("inconsistent"))
 );
 for(k=1,nc,if(piv[k]==0,listput(free,k)));
 dim=#free;
 for(i=0,2^dim-1,
  part=0;for(j=1,dim,if(bittest(i,j-1),part+=2^(free[j]-1)));
  for(j=1,nc,if(piv[j]!=0,
   x=bitand(piv[j][1],part);
   my(par=0);while(x,par=bitxor(par,1);x=bitand(x,x-1));
   if(bitxor(par,piv[j][2]),part+=2^(j-1))
  ));
  s=vector(10);
  for(j=0,9,s[j+1]=1;for(k=0,ng-1,if(bittest(part,j*ng+k),s[j+1]*=gens[k+1])));
  good=1;
  for(j=1,#imgs,
   p=imgs[j][1];bits=0;
   for(k=1,10,if(kronecker(s[k],p)==-1,bits+=2^(k-1)));
   if(!setsearch(imgs[j][2],bits),good=0;break())
  );
  if(good,ns++;
   if(sfcheck(2*sfcheck(s[7]*s[8]))==1 && s[9]==1,ni++,
    if(sfcheck(2*u*v*s[9])==1,nf++,no++)))
 );
 print("C|",m,"|",n,"|",dim,"|",ns,"|",ni,"|",nf,"|",no)
};
