// v0+38 gate 41: (a) the stretch-confined η damping operator L_s (the solve's 5-point L with each face multiplied by its stretch
// factor, the SAME factor on both rows that share the face) is symmetric in the weight w = hh·kk/r and non-positive, on the
// focused grid (N = 48, random vectors), so its energy change −2κ_s⟨ρ, −L_s ρ⟩ ≤ 0. Known-bad: weight each east face 1.3×
// on its own row only (the two rows no longer share the factor) — symmetry must break.
// (b) where the focused grid's unexplained energy gain lives: over t 0.1–0.2 (N = 48, MC), actual ΔE minus the loss map's
// ∫ rate dt is > 0 with flux carrying of η and < 10% of that with Arakawa carrying.
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(path.join(__dirname,'..','lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
const S=mk(48,'can',8,.45,true,'mc',{etaDamp:1e-4}),N=48,n1=49,rn=S.rn,zn=S.zn,{sR,sZ}=S.stretch;
const cE=[],cW=[],cN=[],cS=[];for(let i=1;i<N;i++){const hp=rn[i+1]-rn[i],hm=rn[i]-rn[i-1],hh=(hp+hm)/2,r=rn[i];cE[i]=r/((r+hp/2)*hp*hh);cW[i]=r/((r-hm/2)*hm*hh)}
for(let j=1;j<N;j++){const kp=zn[j+1]-zn[j],km=zn[j]-zn[j-1],kk=(kp+km)/2;cN[j]=1/(kp*kk);cS[j]=1/(km*kk)}
const wt=(i,j)=>(rn[i+1]-rn[i-1])/2*(zn[j+1]-zn[j-1])/2/rn[i];
function Ls(x,own){const y=new Float64Array(n1*n1);for(let i=1;i<N;i++)for(let j=1;j<N;j++){const k=i*n1+j;
 const a=cE[i]*(own?sR[i]*1.3:sR[i]),b=cW[i]*sR[i-1],c=cN[j]*sZ[j],d=cS[j]*sZ[j-1];
 y[k]=a*(i+1<N?x[k+n1]:0)+b*(i-1>0?x[k-n1]:0)+c*(j+1<N?x[k+1]:0)+d*(j-1>0?x[k-1]:0)-(a+b+c+d)*x[k]}return y}
const ip=(x,y)=>{let t=0;for(let i=1;i<N;i++)for(let j=1;j<N;j++)t+=wt(i,j)*x[i*n1+j]*y[i*n1+j];return t};
const rnd=()=>Float64Array.from({length:n1*n1},()=>Math.random()*2-1);let asym=0,asymBad=0,maxq=-1e9;
for(let t=0;t<20;t++){const x=rnd(),y=rnd(),a=ip(x,Ls(y)),b=ip(Ls(x),y);asym=Math.max(asym,Math.abs(a-b)/Math.max(1,Math.abs(a)));
 asymBad=Math.max(asymBad,Math.abs(ip(x,Ls(y,1))-ip(Ls(x,1),y))/Math.max(1,Math.abs(a)));maxq=Math.max(maxq,ip(x,Ls(x))/ip(x,x))}
function resid(carry){const T=mk(48,'can',8,.45,true,'mc',{carry,stepper:'rk3',solver:'mg',mgtol:1e-9});while(T.t<.1)T.step(0);let E=T.energy(),m=0;const E0=E;
 while(T.t<.2){const lm=T.lossMap(),t0=T.t;T.step(0);m+=(lm.swirl+lm.rolling)*(T.t-t0)}return(T.energy()-E0)-m}
const rf=resid('flux'),ra=resid('arakawa');
console.log(`41 L_s symmetric (weighted): ${asym.toExponential(2)} (must be < 1e-12); max ⟨x,L_s x⟩/⟨x,x⟩ = ${maxq.toExponential(2)} (must be ≤ 0)`);
console.log(`41 known-bad (east faces weighted 1.3× on one row only): asymmetry ${asymBad.toExponential(2)} (must be > 1e-6) ${asymBad>1e-6?'caught':'MISSED'}`);
console.log(`41 unexplained energy gain, focused 48, t 0.1–0.2: flux carrying ${rf.toExponential(2)} (must be > 0), Arakawa ${ra.toExponential(2)} (|·| must be < 10% of flux's)`);
const ok=asym<1e-12&&maxq<=0&&asymBad>1e-6&&rf>0&&Math.abs(ra)<.1*rf;console.log('41 ETA DAMPING + RESIDUAL: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
