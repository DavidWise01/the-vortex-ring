/* v0+33: C port of the lab's live solver (flux carrying, SSP-RK3, MC or WENO5-Z face rebuild, uniform/focused/gentle grid,
   "can" preset, ν = 0). A line-for-line port of lab.html's makeSolver so results can be compared to round-off.
   usage: swirl N grid(0 uniform | 1 focused | g gentle) recon(mc|weno5) [T] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
static int N,n1,NN,NC,W5;
static double *rn,*zn,*rc,*zc,*dr,*dz,*hc,*kc,*Q,*G,*P,*Pc,*M,*E,*Fr,*Fz,*D,*dQ,*dM,*Q0,*M0,*cE,*cW,*cN,*cS;
static double *al(int n){double*p=calloc(n,sizeof(double));return p;}
static void stretch(double*x,double A,const double (*b)[2],int nb){int K=20000;double*cum=al(K+1);
 for(int k=1;k<=K;k++){double a=(double)(k-1)/K,bb=(double)k/K,ra=0,rb=0;for(int q=0;q<nb;q++){double t=(a-b[q][0])/b[q][1];ra+=exp(-(t*t));}for(int q=0;q<nb;q++){double t=(bb-b[q][0])/b[q][1];rb+=exp(-(t*t));}
  cum[k]=cum[k-1]+.5*((1+A*ra)+(1+A*rb))/K;}
 int k=0;for(int i=0;i<=N;i++){double tgt=cum[K]*i/N;while(k<K&&cum[k+1]<tgt)k++;double den=cum[k+1]-cum[k];double fr=k<K?(tgt-cum[k])/(den!=0?den:1):0;double v=(k+fr)/K;x[i]=v<1?v:1;}x[0]=0;x[N]=1;free(cum);}
static double mn(double a,double b){return a<b?a:b;}
static double faceRebuild(double c,double n,int hasb,double b,double w,double dp,double dm){if(!hasb)return c;double a=n-c,bb=c-b;if(a*bb<=0)return c;
 double ap=fabs(a)*w/(2*dp),bp=fabs(bb)*w/(2*dm),s=a>0?1:-1;double off=mn(mn(fabs(a),2*ap),mn(2*bp,.5*(ap+bp)));return c+s*off;}
static double weno5(double v1,double v2,double v3,double v4,double v5){double p0=(2*v1-7*v2+11*v3)/6,p1=(-v2+5*v3+2*v4)/6,p2=(2*v3+5*v4-v5)/6;
 double q0=v1-2*v2+v3,q1=v1-4*v2+3*v3,b0=13./12*q0*q0+.25*q1*q1; double r0=v2-2*v3+v4,r1=v2-v4,b1=13./12*r0*r0+.25*r1*r1; double s0=v3-2*v4+v5,s1=3*v3-4*v4+v5,b2=13./12*s0*s0+.25*s1*s1;
 double eps=1e-12*(1+v3*v3),t5=fabs(b0-b2),x0=t5/(b0+eps),x1=t5/(b1+eps),x2=t5/(b2+eps),a0=.1*(1+x0*x0),a1=.6*(1+x1*x1),a2=.3*(1+x2*x2);return(a0*p0+a1*p1+a2*p2)/(a0+a1+a2);}
static void prim(double*Qa,double*Ma){for(int i=0;i<N;i++){double ir=1/rc[i];for(int j=0;j<N;j++)G[i*N+j]=Qa[i*N+j]*ir;}
 memset(E,0,NC*sizeof(double));for(int i=1;i<N;i++){double ir=1/rn[i];for(int j=1;j<N;j++)E[i*n1+j]=Ma[i*n1+j]*ir;}}
static void poisson(int it){double w=2/(1+3.0/N);for(int s=0;s<it;s++)for(int i=1;i<N;i++){double r=rn[i],ce=cE[i],cw=cW[i];
 for(int j=1;j<N;j++){int k=i*n1+j;double nw=(ce*P[k+n1]+cw*P[k-n1]+cN[j]*P[k+1]+cS[j]*P[k-1]+r*M[k])/(ce+cw+cN[j]+cS[j]);P[k]+=w*(nw-P[k]);}}}
static double fluxes(void){double lim=1;
 for(int i=0;i<=N;i++)for(int j=0;j<N;j++){double F=-(P[i*n1+j+1]-P[i*n1+j]);Fr[i*N+j]=F;if(i>0&&i<N&&F!=0)lim=mn(lim,mn(dr[i-1],dr[i])*dz[j]*rn[i]/fabs(F));}
 for(int i=0;i<N;i++)for(int j=0;j<=N;j++){double F=P[(i+1)*n1+j]-P[i*n1+j];Fz[i*n1+j]=F;if(j>0&&j<N&&F!=0)lim=mn(lim,mn(dz[j-1],dz[j])*dr[i]*rc[i]/fabs(F));}
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)Pc[i*N+j]=.25*(P[i*n1+j]+P[i*n1+j+1]+P[(i+1)*n1+j]+P[(i+1)*n1+j+1]);return lim;}
static void L(double*Qa,double*Ma,double*oQ,double*oM){prim(Qa,Ma);memset(oQ,0,NN*8);memset(oM,0,NC*8);memset(D,0,NC*8);
 for(int i=0;i<=N;i++)for(int j=0;j<N;j++){double F=Fr[i*N+j];int Aa=i>0,B=i<N,a=(i-1)*N+j,b=i*N+j;
  if(Aa&&B){double H=(G[a]+G[b])*(G[b]/(rc[i]*rc[i])-G[a]/(rc[i-1]*rc[i-1]));D[i*n1+j]+=H;D[i*n1+j+1]-=H;}
  if(F==0)continue;double gf;
  if(!(Aa&&B))gf=F>0?(Aa?G[a]:0):(B?G[b]:0);
  else if(W5&&F>0&&i>=3&&i<=N-2)gf=weno5(G[a-2*N],G[a-N],G[a],G[b],G[b+N]);
  else if(W5&&F<0&&i>=2&&i<=N-3)gf=weno5(G[b+2*N],G[b+N],G[b],G[a],G[a-N]);
  else if(F>0)gf=faceRebuild(G[a],G[b],i>1,i>1?G[a-N]:0,dr[i-1],rc[i]-rc[i-1],i>1?rc[i-1]-rc[i-2]:1);
  else gf=faceRebuild(G[b],G[a],i<N-1,i<N-1?G[b+N]:0,dr[i],rc[i]-rc[i-1],i<N-1?rc[i+1]-rc[i]:1);
  if(Aa)oQ[a]-=F*gf;if(B)oQ[b]+=F*gf;}
 for(int i=0;i<N;i++)for(int j=0;j<=N;j++){double F=Fz[i*n1+j];int Aa=j>0,B=j<N,a=i*N+j-1,b=i*N+j;
  if(Aa&&B){double w=1/(rc[i]*rc[i]),H=(G[a]+G[b])*(G[b]-G[a])*w;D[(i+1)*n1+j]+=H;D[i*n1+j]-=H;}
  if(F==0)continue;double gf;
  if(!(Aa&&B))gf=F>0?(Aa?G[a]:0):(B?G[b]:0);
  else if(W5&&F>0&&j>=3&&j<=N-2)gf=weno5(G[a-2],G[a-1],G[a],G[b],G[b+1]);
  else if(W5&&F<0&&j>=2&&j<=N-3)gf=weno5(G[b+2],G[b+1],G[b],G[a],G[a-1]);
  else if(F>0)gf=faceRebuild(G[a],G[b],j>1,j>1?G[a-1]:0,dz[j-1],zc[j]-zc[j-1],j>1?zc[j-1]-zc[j-2]:1);
  else gf=faceRebuild(G[b],G[a],j<N-1,j<N-1?G[b+1]:0,dz[j],zc[j]-zc[j-1],j<N-1?zc[j+1]-zc[j]:1);
  if(Aa)oQ[a]-=F*gf;if(B)oQ[b]+=F*gf;}
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)oQ[i*N+j]/=dr[i]*dz[j];
 for(int i=0;i<N;i++)for(int j=1;j<N;j++){double F=-(Pc[i*N+j]-Pc[i*N+j-1]);if(F==0)continue;int a=i*n1+j,b=(i+1)*n1+j;double ef;
  if(W5&&F>0&&i>=2&&i+2<=N)ef=weno5(E[a-2*n1],E[a-n1],E[a],E[b],E[b+n1]);
  else if(W5&&F<0&&i>=1&&i+3<=N)ef=weno5(E[b+2*n1],E[b+n1],E[b],E[a],E[a-n1]);
  else if(F>0)ef=faceRebuild(E[a],E[b],i>0,i>0?E[a-n1]:0,i>0?hc[i]:dr[0],rn[i+1]-rn[i],i>0?rn[i]-rn[i-1]:1);
  else ef=faceRebuild(E[b],E[a],i+1<N,i+1<N?E[b+n1]:0,i+1<N?hc[i+1]:dr[N-1],rn[i+1]-rn[i],i+1<N?rn[i+2]-rn[i+1]:1);
  if(i>0)oM[a]-=F*ef;if(i+1<N)oM[b]+=F*ef;}
 for(int i=1;i<N;i++)for(int j=0;j<N;j++){double F=Pc[i*N+j]-Pc[(i-1)*N+j];if(F==0)continue;int a=i*n1+j,b=i*n1+j+1;double ef;
  if(W5&&F>0&&j>=2&&j+2<=N)ef=weno5(E[a-2],E[a-1],E[a],E[b],E[b+1]);
  else if(W5&&F<0&&j>=1&&j+3<=N)ef=weno5(E[b+2],E[b+1],E[b],E[a],E[a-1]);
  else if(F>0)ef=faceRebuild(E[a],E[b],j>0,j>0?E[a-1]:0,j>0?kc[j]:dz[0],zn[j+1]-zn[j],j>0?zn[j]-zn[j-1]:1);
  else ef=faceRebuild(E[b],E[a],j+1<N,j+1<N?E[b+1]:0,j+1<N?kc[j+1]:dz[N-1],zn[j+1]-zn[j],j+1<N?zn[j+2]-zn[j+1]:1);
  if(j>0)oM[a]-=F*ef;if(j+1<N)oM[b]+=F*ef;}
 for(int i=1;i<N;i++)for(int j=1;j<N;j++){int k=i*n1+j;double ar=hc[i]*kc[j];oM[k]=oM[k]/ar-D[k]/(2*ar);}}
static double energy(void){double s=0;for(int i=0;i<N;i++)for(int j=0;j<N;j++){double g=G[i*N+j];s+=g*g/rc[i]*dr[i]*dz[j];}
 for(int i=1;i<N;i++)for(int j=1;j<N;j++)s+=P[i*n1+j]*M[i*n1+j]*hc[i]*kc[j];return s;}
static double gsum(void){double s=0;for(int i=0;i<N;i++)for(int j=0;j<N;j++)s+=Q[i*N+j]*dr[i]*dz[j];return s;}
int main(int argc,char**argv){N=atoi(argv[1]);char grid=argv[2][0];W5=argc>3&&!strcmp(argv[3],"weno5");double T=argc>4?atof(argv[4]):.82;
 n1=N+1;NN=N*N;NC=n1*n1;rn=al(n1);zn=al(n1);rc=al(N);zc=al(N);dr=al(N);dz=al(N);hc=al(n1);kc=al(n1);
 Q=al(NN);G=al(NN);P=al(NC);Pc=al(NN);M=al(NC);E=al(NC);Fr=al(n1*N);Fz=al(N*n1);D=al(NC);dQ=al(NN);dM=al(NC);Q0=al(NN);M0=al(NC);cE=al(n1);cW=al(n1);cN=al(n1);cS=al(n1);
 const double BR[2][2]={{0.70,0.15},{0.71,0.035}},BZ[4][2]={{1./3,0.10},{2./3,0.10},{0.33,0.03},{0.67,0.03}};
 if(grid=='0'){for(int i=0;i<=N;i++){rn[i]=(double)i/N;zn[i]=(double)i/N;}}
 else{double Ar=grid=='g'?3:6,Az=grid=='g'?2.2:5;stretch(rn,Ar,BR,2);stretch(zn,Az,BZ,4);}
 for(int i=0;i<N;i++){rc[i]=(rn[i]+rn[i+1])/2;dr[i]=rn[i+1]-rn[i];zc[i]=(zn[i]+zn[i+1])/2;dz[i]=zn[i+1]-zn[i];}
 for(int i=1;i<N;i++){hc[i]=rc[i]-rc[i-1];kc[i]=zc[i]-zc[i-1];}
 double s2=2*.12*.12;for(int i=0;i<N;i++)for(int j=0;j<N;j++){double r=rc[i],z=zc[j],g=8*r*r*exp(-((r-.45)*(r-.45)+(z-.5)*(z-.5))/s2);Q[i*N+j]=r*g;}
 for(int i=1;i<N;i++){double hp=rn[i+1]-rn[i],hm=rn[i]-rn[i-1],hh=(hp+hm)/2,r=rn[i];cE[i]=r/((r+hp/2)*hp*hh);cW[i]=r/((r-hm/2)*hm*hh);}
 for(int j=1;j<N;j++){double kp=zn[j+1]-zn[j],km=zn[j]-zn[j-1],kk=(kp+km)/2;cN[j]=1/(kp*kk);cS[j]=1/(km*kk);}
 prim(Q,M);   /* can preset: M = 0, so the converged start is ψ = 0 (the JS start returns after one sweep) */
 double hmin=1e9;for(int i=0;i<N;i++){hmin=mn(hmin,dr[i]);hmin=mn(hmin,dz[i]);}
 int sw=(int)floor(60.0*N/96+0.5),fresh=0;double t=0,e0=energy(),g0=gsum();clock_t c0=clock();const double marks[3]={.3,.5,.82};int mi=0;long ups=0;double prev=1;
 printf("{\"N\":%d,\"grid\":\"%c\",\"recon\":\"%s\"",N,grid,W5?"weno5":"mc");
 while(mi<3&&marks[mi]<=T+1e-9){
  if(!fresh)poisson(sw);double lim=fluxes();double dt=mn(.35*lim,.004);   /* ν = 0, κ = 0 */
  memcpy(Q0,Q,NN*8);memcpy(M0,M,NC*8);
  L(Q,M,dQ,dM);for(int k=0;k<NN;k++)Q[k]=Q0[k]+dt*dQ[k];for(int k=0;k<NC;k++)M[k]=M0[k]+dt*dM[k];prim(Q,M);poisson(sw);fluxes();
  L(Q,M,dQ,dM);for(int k=0;k<NN;k++)Q[k]=.75*Q0[k]+.25*(Q[k]+dt*dQ[k]);for(int k=0;k<NC;k++)M[k]=.75*M0[k]+.25*(M[k]+dt*dM[k]);prim(Q,M);poisson(sw);fluxes();
  L(Q,M,dQ,dM);for(int k=0;k<NN;k++)Q[k]=Q0[k]/3+2./3*(Q[k]+dt*dQ[k]);for(int k=0;k<NC;k++)M[k]=M0[k]/3+2./3*(M[k]+dt*dM[k]);
  prim(Q,M);poisson(sw);fresh=1;t+=dt;double e=energy()/e0;if(e>prev*(1+1e-12))ups++;prev=e;
  if(t>=marks[mi]){double pk=0;for(int i=1;i<N;i++)for(int j=1;j<N;j++)pk=fmax(pk,fabs(E[i*n1+j]));printf(",\"t%g\":{\"E\":%.17g,\"peak\":%.17g,\"t\":%.17g}",marks[mi],e,pk,t);mi++;}}
 printf(",\"ups\":%ld,\"drift\":%.3e,\"sec\":%.1f}\n",ups,gsum()/g0-1,(double)(clock()-c0)/CLOCKS_PER_SEC);return 0;}
