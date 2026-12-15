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

/* v0+41: width-aware LINEAR weights (lab "width weights only"): equal-spacing candidates, d solved from the actual widths so the
   5-cell blend is exact for quartics (same construction as the JS wenoTable). On a uniform grid d = (0.1, 0.6, 0.3). */
static double avgM(double lo,double hi,int m){return(pow(hi,m+1)-pow(lo,m+1))/((m+1)*(hi-lo));}
static void solveLin(int n,double A[5][5],double*b,double*x){double M_[5][5],B_[5];for(int r=0;r<n;r++){B_[r]=b[r];for(int c=0;c<n;c++)M_[r][c]=A[r][c];}
 for(int c=0;c<n;c++){int p=c;for(int r=c+1;r<n;r++)if(fabs(M_[r][c])>fabs(M_[p][c]))p=r;for(int k=0;k<n;k++){double t=M_[c][k];M_[c][k]=M_[p][k];M_[p][k]=t;}{double t=B_[c];B_[c]=B_[p];B_[p]=t;}
  for(int r=c+1;r<n;r++){double f=M_[r][c]/M_[c][c];for(int k=c;k<n;k++)M_[r][k]-=f*M_[c][k];B_[r]-=f*B_[c];}}
 for(int r=n-1;r>=0;r--){double t=B_[r];for(int k=r+1;k<n;k++)t-=M_[r][k]*x[k];x[r]=t/M_[r][r];}}
static void faceCoef(int n,double cl[5][2],double*x){double A[5][5],b[5];for(int m=0;m<n;m++){for(int k=0;k<n;k++)A[m][k]=avgM(cl[k][0],cl[k][1],m);b[m]=m==0;}solveLin(n,A,b,x);}
static int wtab(const double*e,int ne,int f,int dir,double*d){int nc=ne-1,idx[5];for(int k=0;k<5;k++)idx[k]=dir>0?f-3+k:f+2-k;for(int k=0;k<5;k++)if(idx[k]<0||idx[k]>=nc)return 0;
 double xf=e[f],h=e[f]-e[f-1];if(h==0)h=1;double cl[5][2],c0[3],c2[3],c5[5],t3[5][2];for(int k=0;k<5;k++){cl[k][0]=(e[idx[k]]-xf)/h;cl[k][1]=(e[idx[k]+1]-xf)/h;}
 for(int k=0;k<3;k++){t3[k][0]=cl[k][0];t3[k][1]=cl[k][1];}faceCoef(3,t3,c0);for(int k=0;k<3;k++){t3[k][0]=cl[k+2][0];t3[k][1]=cl[k+2][1];}faceCoef(3,t3,c2);faceCoef(5,cl,c5);
 d[0]=c5[0]/c0[0];d[2]=c5[4]/c2[2];d[1]=1-d[0]-d[2];return 1;}
static int DLIN=0,AKP=0;static double*TGr[2],*TGz[2],*TEr[2],*TEz[2];static char*VGr[2],*VGz[2],*VEr[2],*VEz[2];
static void mkTab(const double*e,int ne,double**T,char**V){for(int s=0;s<2;s++){T[s]=calloc(3*ne,8);V[s]=calloc(ne,1);for(int f=0;f<ne;f++)V[s][f]=DLIN&&wtab(e,ne,f,s?-1:1,T[s]+3*f);}}
static double weno5w(double v1,double v2,double v3,double v4,double v5,double*T,char*V,int f){if(!V[f])return weno5(v1,v2,v3,v4,v5);const double*d=T+3*f;
 double p0=(2*v1-7*v2+11*v3)/6,p1=(-v2+5*v3+2*v4)/6,p2=(2*v3+5*v4-v5)/6;
 double q0=v1-2*v2+v3,q1=v1-4*v2+3*v3,b0=13./12*q0*q0+.25*q1*q1; double r0=v2-2*v3+v4,r1=v2-v4,b1=13./12*r0*r0+.25*r1*r1; double s0=v3-2*v4+v5,s1=3*v3-4*v4+v5,b2=13./12*s0*s0+.25*s1*s1;
 double eps=1e-12*(1+v3*v3),t5=fabs(b0-b2),x0=t5/(b0+eps),x1=t5/(b1+eps),x2=t5/(b2+eps),a0=d[0]*(1+x0*x0),a1=d[1]*(1+x1*x1),a2=d[2]*(1+x2*x2);return(a0*p0+a1*p1+a2*p2)/(a0+a1+a2);}
static void prim(double*Qa,double*Ma){for(int i=0;i<N;i++){double ir=1/rc[i];for(int j=0;j<N;j++)G[i*N+j]=Qa[i*N+j]*ir;}
 memset(E,0,NC*sizeof(double));for(int i=1;i<N;i++){double ir=1/rn[i];for(int j=1;j<N;j++)E[i*n1+j]=Ma[i*n1+j]*ir;}}
static void poisson(int it){double w=2/(1+3.0/N);for(int s=0;s<it;s++)for(int i=1;i<N;i++){double r=rn[i],ce=cE[i],cw=cW[i];
 for(int j=1;j<N;j++){int k=i*n1+j;double nw=(ce*P[k+n1]+cw*P[k-n1]+cN[j]*P[k+1]+cS[j]*P[k-1]+r*M[k])/(ce+cw+cN[j]+cS[j]);P[k]+=w*(nw-P[k]);}}}

/* ---- v0+34: geometric multigrid for the stream-function solve (same discrete equation as the SOR) ----
   Level l keeps every 2^l-th corner of the (possibly stretched) grid and rebuilds the same 5-point coefficients on it.
   Gauss–Seidel smoothing (2 before, 2 after), full-weighting restriction, bilinear prolongation in index space, V-cycles until
   max|residual| < tol·max|rhs|. */
static double *ta,*tb,*tc,*td,*tx;
typedef struct{int n;double *r,*cE,*cW,*cN,*cS,*u,*f,*res,*w;} Lev;
static Lev lv[16];static int nlev,useMG=0,mgCycles=0,mgSolves=0;
static void mkLev(Lev*l,int n,int step){l->n=n;int m=n+1;double*x=al(m),*y=al(m);for(int i=0;i<=n;i++){x[i]=rn[i*step];y[i]=zn[i*step];}
 l->r=x;l->cE=al(m);l->cW=al(m);l->cN=al(m);l->cS=al(m);
 for(int i=1;i<n;i++){double hp=x[i+1]-x[i],hm=x[i]-x[i-1],hh=(hp+hm)/2,r=x[i];l->cE[i]=r/((r+hp/2)*hp*hh);l->cW[i]=r/((r-hm/2)*hm*hh);}
 for(int j=1;j<n;j++){double kp=y[j+1]-y[j],km=y[j]-y[j-1],kk=(kp+km)/2;l->cN[j]=1/(kp*kk);l->cS[j]=1/(km*kk);}
 l->u=al(m*m);l->f=al(m*m);l->res=al(m*m);l->w=al(m*m);   /* finite-volume weight hh·kk/r: makes w·A symmetric */
 for(int i=1;i<n;i++)for(int j=1;j<n;j++)l->w[i*m+j]=(x[i+1]-x[i-1])/2*(y[j+1]-y[j-1])/2/x[i];free(y);}
static void mgInit(void){ta=al(N);tb=al(N);tc=al(N);td=al(N);tx=al(N);nlev=0;int n=N,step=1;while(1){mkLev(&lv[nlev],n,step);nlev++;if(n%2||n/2<3||nlev==16)break;n/=2;step*=2;}}
static void smooth(Lev*l,int it){int n=l->n,m=n+1;double*u=l->u,*f=l->f;for(int s=0;s<it;s++)for(int i=1;i<n;i++){double ce=l->cE[i],cw=l->cW[i];
 for(int j=1;j<n;j++){int k=i*m+j;u[k]=(ce*u[k+m]+cw*u[k-m]+l->cN[j]*u[k+1]+l->cS[j]*u[k-1]+f[k])/(ce+cw+l->cN[j]+l->cS[j]);}}}

/* v0+34c: alternating line Gauss–Seidel (z-lines then r-lines, each solved exactly by the Thomas algorithm).
   Point smoothing fails on the stretched grids, where cells reach aspect ratios near 10. */
static void tri(int n){for(int k=1;k<n;k++){double m=ta[k]/tb[k-1];tb[k]-=m*tc[k-1];td[k]-=m*td[k-1];}tx[n-1]=td[n-1]/tb[n-1];for(int k=n-2;k>=0;k--)tx[k]=(td[k]-tc[k]*tx[k+1])/tb[k];}
static void smoothLine(Lev*l,int it){int n=l->n,m=n+1;double*u=l->u,*f=l->f;for(int s=0;s<it;s++){
 for(int i=1;i<n;i++){double ce=l->cE[i],cw=l->cW[i];for(int j=1;j<n;j++){int k=i*m+j,q=j-1;ta[q]=-l->cS[j];tb[q]=ce+cw+l->cN[j]+l->cS[j];tc[q]=-l->cN[j];td[q]=f[k]+ce*u[k+m]+cw*u[k-m];}
  ta[0]=0;tc[n-2]=0;tri(n-1);for(int j=1;j<n;j++)u[i*m+j]=tx[j-1];}
 for(int j=1;j<n;j++){double cn=l->cN[j],cs=l->cS[j];for(int i=1;i<n;i++){int k=i*m+j,q=i-1;ta[q]=-l->cW[i];tb[q]=l->cE[i]+l->cW[i]+cn+cs;tc[q]=-l->cE[i];td[q]=f[k]+cn*u[k+1]+cs*u[k-1];}
  ta[0]=0;tc[n-2]=0;tri(n-1);for(int i=1;i<n;i++)u[i*m+j]=tx[i-1];}}}
static double resid(Lev*l){int n=l->n,m=n+1;double*u=l->u,mx=0;for(int i=1;i<n;i++)for(int j=1;j<n;j++){int k=i*m+j;double ce=l->cE[i],cw=l->cW[i];
 double r=l->f[k]-((ce+cw+l->cN[j]+l->cS[j])*u[k]-ce*u[k+m]-cw*u[k-m]-l->cN[j]*u[k+1]-l->cS[j]*u[k-1]);l->res[k]=r;mx=fmax(mx,fabs(r));}return mx;}
static int NU=2,GAM=1,LINE=1;   // v0+34: line smoothing, 2+2 per level, V-cycles
#define SMOOTH(l,k) (LINE?smoothLine(l,k):smooth(l,k))
static void vcycle(int L_){Lev*l=&lv[L_];if(L_==nlev-1){SMOOTH(l,40);return;}
 SMOOTH(l,NU);resid(l);Lev*c=&lv[L_+1];int nc=c->n,mf=l->n+1,mc=nc+1;
 for(int I=1;I<nc;I++)for(int J=1;J<nc;J++){int k=(2*I)*mf+2*J;double*r=l->res;
  double*w=l->w;double R=(4*r[k]*w[k]+2*(r[k+1]*w[k+1]+r[k-1]*w[k-1]+r[k+mf]*w[k+mf]+r[k-mf]*w[k-mf])+r[k+mf+1]*w[k+mf+1]+r[k+mf-1]*w[k+mf-1]+r[k-mf+1]*w[k-mf+1]+r[k-mf-1]*w[k-mf-1])/4;
  c->f[I*mc+J]=R/c->w[I*mc+J];}   /* v0+34b: restrict the WEIGHTED residual (sum over the coarse control volume), then unweight */
 memset(c->u,0,mc*mc*8);for(int g=0;g<GAM;g++)vcycle(L_+1);
 for(int I=0;I<nc;I++)for(int J=0;J<nc;J++){double a=c->u[I*mc+J],b=c->u[(I+1)*mc+J],cc=c->u[I*mc+J+1],d=c->u[(I+1)*mc+J+1];int k=(2*I)*mf+2*J;
  l->u[k]+=a;l->u[k+mf]+=.5*(a+b);l->u[k+1]+=.5*(a+cc);l->u[k+mf+1]+=.25*(a+b+cc+d);}
 for(int i=0;i<=l->n;i++){l->u[i*mf]=0;l->u[i*mf+l->n]=0;l->u[i]=0;l->u[l->n*mf+i]=0;}
 SMOOTH(l,NU);}
static void mgSolve(double tol){Lev*l=&lv[0];int m=N+1;l->u=P;double fm=1e-300;for(int i=1;i<N;i++)for(int j=1;j<N;j++){int k=i*m+j;l->f[k]=rn[i]*M[k];fm=fmax(fm,fabs(l->f[k]));}
 for(int c=0;c<40;c++){vcycle(0);mgCycles++;if(resid(l)<tol*fm)break;}mgSolves++;}
static double MGTOL=1e-11;
static void solvePsi(int sw){if(useMG)mgSolve(MGTOL);else poisson(sw);}
static double fluxes(void){double lim=1;
 for(int i=0;i<=N;i++)for(int j=0;j<N;j++){double F=-(P[i*n1+j+1]-P[i*n1+j]);Fr[i*N+j]=F;if(i>0&&i<N&&F!=0)lim=mn(lim,mn(dr[i-1],dr[i])*dz[j]*rn[i]/fabs(F));}
 for(int i=0;i<N;i++)for(int j=0;j<=N;j++){double F=P[(i+1)*n1+j]-P[i*n1+j];Fz[i*n1+j]=F;if(j>0&&j<N&&F!=0)lim=mn(lim,mn(dz[j-1],dz[j])*dr[i]*rc[i]/fabs(F));}
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)Pc[i*N+j]=.25*(P[i*n1+j]+P[i*n1+j+1]+P[(i+1)*n1+j]+P[(i+1)*n1+j+1]);return lim;}
static void L(double*Qa,double*Ma,double*oQ,double*oM){prim(Qa,Ma);memset(oQ,0,NN*8);memset(oM,0,NC*8);memset(D,0,NC*8);
 for(int i=0;i<=N;i++)for(int j=0;j<N;j++){double F=Fr[i*N+j];int Aa=i>0,B=i<N,a=(i-1)*N+j,b=i*N+j;
  if(Aa&&B){double H=(G[a]+G[b])*(G[b]/(rc[i]*rc[i])-G[a]/(rc[i-1]*rc[i-1]));D[i*n1+j]+=H;D[i*n1+j+1]-=H;}
  if(F==0)continue;double gf;
  if(!(Aa&&B))gf=F>0?(Aa?G[a]:0):(B?G[b]:0);
  else if(W5&&F>0&&i>=3&&i<=N-2)gf=weno5w(G[a-2*N],G[a-N],G[a],G[b],G[b+N],TGr[0],VGr[0],i);
  else if(W5&&F<0&&i>=2&&i<=N-3)gf=weno5w(G[b+2*N],G[b+N],G[b],G[a],G[a-N],TGr[1],VGr[1],i);
  else if(F>0)gf=faceRebuild(G[a],G[b],i>1,i>1?G[a-N]:0,dr[i-1],rc[i]-rc[i-1],i>1?rc[i-1]-rc[i-2]:1);
  else gf=faceRebuild(G[b],G[a],i<N-1,i<N-1?G[b+N]:0,dr[i],rc[i]-rc[i-1],i<N-1?rc[i+1]-rc[i]:1);
  if(Aa)oQ[a]-=F*gf;if(B)oQ[b]+=F*gf;}
 for(int i=0;i<N;i++)for(int j=0;j<=N;j++){double F=Fz[i*n1+j];int Aa=j>0,B=j<N,a=i*N+j-1,b=i*N+j;
  if(Aa&&B){double w=1/(rc[i]*rc[i]),H=(G[a]+G[b])*(G[b]-G[a])*w;D[(i+1)*n1+j]+=H;D[i*n1+j]-=H;}
  if(F==0)continue;double gf;
  if(!(Aa&&B))gf=F>0?(Aa?G[a]:0):(B?G[b]:0);
  else if(W5&&F>0&&j>=3&&j<=N-2)gf=weno5w(G[a-2],G[a-1],G[a],G[b],G[b+1],TGz[0],VGz[0],j);
  else if(W5&&F<0&&j>=2&&j<=N-3)gf=weno5w(G[b+2],G[b+1],G[b],G[a],G[a-1],TGz[1],VGz[1],j);
  else if(F>0)gf=faceRebuild(G[a],G[b],j>1,j>1?G[a-1]:0,dz[j-1],zc[j]-zc[j-1],j>1?zc[j-1]-zc[j-2]:1);
  else gf=faceRebuild(G[b],G[a],j<N-1,j<N-1?G[b+1]:0,dz[j],zc[j]-zc[j-1],j<N-1?zc[j+1]-zc[j]:1);
  if(Aa)oQ[a]-=F*gf;if(B)oQ[b]+=F*gf;}
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)oQ[i*N+j]/=dr[i]*dz[j];
 for(int i=0;i<N;i++)for(int j=1;j<N;j++){double F=-(Pc[i*N+j]-Pc[i*N+j-1]);if(F==0)continue;int a=i*n1+j,b=(i+1)*n1+j;double ef;
  if(W5&&F>0&&i>=2&&i+2<=N)ef=weno5w(E[a-2*n1],E[a-n1],E[a],E[b],E[b+n1],TEr[0],VEr[0],i+1);
  else if(W5&&F<0&&i>=1&&i+3<=N)ef=weno5w(E[b+2*n1],E[b+n1],E[b],E[a],E[a-n1],TEr[1],VEr[1],i+1);
  else if(F>0)ef=faceRebuild(E[a],E[b],i>0,i>0?E[a-n1]:0,i>0?hc[i]:dr[0],rn[i+1]-rn[i],i>0?rn[i]-rn[i-1]:1);
  else ef=faceRebuild(E[b],E[a],i+1<N,i+1<N?E[b+n1]:0,i+1<N?hc[i+1]:dr[N-1],rn[i+1]-rn[i],i+1<N?rn[i+2]-rn[i+1]:1);
  {double ff=AKP?ef-.5*(E[a]+E[b]):ef;if(i>0)oM[a]-=F*ff;if(i+1<N)oM[b]+=F*ff;}}
 for(int i=1;i<N;i++)for(int j=0;j<N;j++){double F=Pc[i*N+j]-Pc[(i-1)*N+j];if(F==0)continue;int a=i*n1+j,b=i*n1+j+1;double ef;
  if(W5&&F>0&&j>=2&&j+2<=N)ef=weno5w(E[a-2],E[a-1],E[a],E[b],E[b+1],TEz[0],VEz[0],j+1);
  else if(W5&&F<0&&j>=1&&j+3<=N)ef=weno5w(E[b+2],E[b+1],E[b],E[a],E[a-1],TEz[1],VEz[1],j+1);
  else if(F>0)ef=faceRebuild(E[a],E[b],j>0,j>0?E[a-1]:0,j>0?kc[j]:dz[0],zn[j+1]-zn[j],j>0?zn[j]-zn[j-1]:1);
  else ef=faceRebuild(E[b],E[a],j+1<N,j+1<N?E[b+1]:0,j+1<N?kc[j+1]:dz[N-1],zn[j+1]-zn[j],j+1<N?zn[j+2]-zn[j+1]:1);
  {double ff=AKP?ef-.5*(E[a]+E[b]):ef;if(j>0)oM[a]-=F*ff;if(j+1<N)oM[b]+=F*ff;}}
 for(int i=1;i<N;i++)for(int j=1;j<N;j++){int k=i*n1+j;double ar=hc[i]*kc[j];oM[k]=oM[k]/ar-D[k]/(2*ar);}
 if(AKP)for(int i=1;i<N;i++)for(int j=1;j<N;j++){int k=i*n1+j,E_=k+n1,W_=k-n1,N_=k+1,S_=k-1;const double*p=P,*e=E;   /* v0+41: Arakawa, as in the JS */
  double jpp=(p[E_]-p[W_])*(e[N_]-e[S_])-(p[N_]-p[S_])*(e[E_]-e[W_]);
  double jpx=p[E_]*(e[E_+1]-e[E_-1])-p[W_]*(e[W_+1]-e[W_-1])-p[N_]*(e[N_+n1]-e[N_-n1])+p[S_]*(e[S_+n1]-e[S_-n1]);
  double jxp=e[N_]*(p[N_+n1]-p[N_-n1])-e[S_]*(p[S_+n1]-p[S_-n1])-e[E_]*(p[E_+1]-p[E_-1])+e[W_]*(p[W_+1]-p[W_-1]);
  oM[k]-=(jpp+jpx+jxp)/12/(hc[i]*kc[j]);}}
static double energy(void){double s=0;for(int i=0;i<N;i++)for(int j=0;j<N;j++){double g=G[i*N+j];s+=g*g/rc[i]*dr[i]*dz[j];}
 for(int i=1;i<N;i++)for(int j=1;j<N;j++)s+=P[i*n1+j]*M[i*n1+j]*hc[i]*kc[j];return s;}
static double gsum(void){double s=0;for(int i=0;i<N;i++)for(int j=0;j<N;j++)s+=Q[i*N+j]*dr[i]*dz[j];return s;}
int main(int argc,char**argv){
 if(getenv("MGTOL"))MGTOL=atof(getenv("MGTOL"));N=atoi(argv[1]);char grid=argv[2][0];W5=argc>3&&!strcmp(argv[3],"weno5");double T=argc>4?atof(argv[4]):.82;const char*mode=argc>5?argv[5]:"sor";useMG=!strcmp(mode,"mg");if(getenv("NU"))NU=atoi(getenv("NU"));if(getenv("GAM"))GAM=atoi(getenv("GAM"));if(getenv("LINE"))LINE=atoi(getenv("LINE"));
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
 mgInit();
 if(getenv("CARRY")&&!strcmp(getenv("CARRY"),"arakawa+"))AKP=1;if(getenv("WENOW")&&!strcmp(getenv("WENOW"),"dlin"))DLIN=1;
 {double*eR=al(n1+1),*eZ=al(n1+1);for(int k=0;k<=n1;k++){eR[k]=k==0?2*rn[0]-rc[0]:k==n1?2*rn[N]-rc[N-1]:rc[k-1];eZ[k]=k==0?2*zn[0]-zc[0]:k==n1?2*zn[N]-zc[N-1]:zc[k-1];}
  mkTab(rn,n1,TGr,VGr);mkTab(zn,n1,TGz,VGz);mkTab(eR,n1+1,TEr,VEr);mkTab(eZ,n1+1,TEz,VEz);}
 prim(Q,M);   /* can preset: M = 0, so the converged start is ψ = 0 (the JS start returns after one sweep) */
 double hmin=1e9;for(int i=0;i<N;i++){hmin=mn(hmin,dr[i]);hmin=mn(hmin,dz[i]);}
 int sw=(int)floor(60.0*N/96+0.5),fresh=0;double t=0,e0=energy(),g0=gsum();clock_t c0=clock();const double marks[3]={.3,.5,.82};int mi=0;long ups=0;double prev=1;
 printf("{\"N\":%d,\"grid\":\"%c\",\"recon\":\"%s\",\"carry\":\"%s\",\"wenoW\":\"%s\"",N,grid,W5?"weno5":"mc",AKP?"arakawa+":"flux",DLIN?"dlin":"uniform");
 while(mi<3&&marks[mi]<=T+1e-9){
  if(!fresh)solvePsi(sw);double lim=fluxes();double dt=mn(.35*lim,.004);   /* ν = 0, κ = 0 */
  memcpy(Q0,Q,NN*8);memcpy(M0,M,NC*8);
  L(Q,M,dQ,dM);for(int k=0;k<NN;k++)Q[k]=Q0[k]+dt*dQ[k];for(int k=0;k<NC;k++)M[k]=M0[k]+dt*dM[k];prim(Q,M);solvePsi(sw);fluxes();
  L(Q,M,dQ,dM);for(int k=0;k<NN;k++)Q[k]=.75*Q0[k]+.25*(Q[k]+dt*dQ[k]);for(int k=0;k<NC;k++)M[k]=.75*M0[k]+.25*(M[k]+dt*dM[k]);prim(Q,M);solvePsi(sw);fluxes();
  L(Q,M,dQ,dM);for(int k=0;k<NN;k++)Q[k]=Q0[k]/3+2./3*(Q[k]+dt*dQ[k]);for(int k=0;k<NC;k++)M[k]=M0[k]/3+2./3*(M[k]+dt*dM[k]);
  prim(Q,M);solvePsi(sw);fresh=1;t+=dt;double e=energy()/e0;if(e>prev*(1+1e-12))ups++;prev=e;
  if(t>=marks[mi]){double pk=0;for(int i=1;i<N;i++)for(int j=1;j<N;j++)pk=fmax(pk,fabs(E[i*n1+j]));printf(",\"t%g\":{\"E\":%.17g,\"peak\":%.17g,\"t\":%.17g}",marks[mi],e,pk,t);mi++;}}
 if(!strcmp(mode,"rate")){int m=N+1;memset(P,0,m*m*8);Lev*l=&lv[0];l->u=P;double fm=1e-300;for(int i=1;i<N;i++)for(int j=1;j<N;j++){int k=i*m+j;l->f[k]=rn[i]*M[k];fm=fmax(fm,fabs(l->f[k]));}
  printf(",\"rate\":[");for(int c=0;c<25;c++){vcycle(0);printf("%s%.2e",c?",":"",resid(l)/fm);}printf("]");}
 if(!strcmp(mode,"cmp")){int m=N+1;double*ref=al(m*m);memset(P,0,m*m*8);double*prv=al(m*m);for(int it=0;it<20000;it++){memcpy(prv,P,m*m*8);poisson(50);double ch=0,mp=1e-300;for(int k=0;k<m*m;k++){ch=fmax(ch,fabs(P[k]-prv[k]));mp=fmax(mp,fabs(P[k]));}if(ch<1e-15*mp)break;}
  memcpy(ref,P,m*m*8);double pm=0;for(int k=0;k<m*m;k++)pm=fmax(pm,fabs(ref[k]));memset(P,0,m*m*8);clock_t a=clock();mgSolve(1e-12);double mgs=(double)(clock()-a)/CLOCKS_PER_SEC;double d=0;for(int k=0;k<m*m;k++)d=fmax(d,fabs(P[k]-ref[k]));
  printf(",\"cmp\":{\"rel\":%.3e,\"cycles\":%d,\"mgsec\":%.3f,\"levels\":%d}",d/pm,mgCycles,mgs,nlev);}
 if(getenv("DUMP")){FILE*fp=fopen(getenv("DUMP"),"w");fprintf(fp,"{\"N\":%d,\"t\":%.10g,\"rn\":[",N,t);for(int i=0;i<=N;i++)fprintf(fp,"%s%.10g",i?",":"",rn[i]);fprintf(fp,"],\"zn\":[");for(int i=0;i<=N;i++)fprintf(fp,"%s%.10g",i?",":"",zn[i]);
  fprintf(fp,"],\"E\":[");for(int k=0;k<NC;k++)fprintf(fp,"%s%.8g",k?",":"",E[k]);fprintf(fp,"]}");fclose(fp);}
 printf(",\"ups\":%ld,\"drift\":%.3e,\"sec\":%.1f,\"mgCyclesPerSolve\":%.2f}\n",ups,gsum()/g0-1,(double)(clock()-c0)/CLOCKS_PER_SEC,mgSolves?(double)mgCycles/mgSolves:0);return 0;}
