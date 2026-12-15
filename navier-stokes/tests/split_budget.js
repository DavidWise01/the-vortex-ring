// v0+40 gate 43: the energy books, kept per side. E_s = Σ Γ²/r·area (swirl), E_r = Σ ψ·M·area (rolling); the push moves X = −Σψ·D
// between them. Rates (loss map ∓ X) are integrated with the trapezoid rule over the steps. Focused grid, N = 48, t ≤ 0.3, full WENO5,
// η by Arakawa + limited correction: (a) each side's leftover |·| < 1e-5 with the step capped at 1e-3 (at the default step it is
// ~1.2e-5 at N = 48 — time error, see (b)); (b) each side's leftover shrinks ≥ 3× when the step is
// capped 2× smaller (so what is left is time-integration error, not a hidden source). Known-bad: flux-form carrying puts > 1e-4 on
// the ROLLING side.
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(path.join(__dirname,'..','lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
function books(carry,dtc){const N=48,n1=49,S=mk(N,'can',8,.45,true,'weno5',{carry,stepper:'rk3',solver:'mg',mgtol:1e-9,wenoW:'dlin',dtStart:dtc?[dtc,9]:undefined});
 const parts=()=>{let es=0,er=0;for(let i=0;i<N;i++)for(let j=0;j<N;j++)es+=S.G[i*N+j]**2/S.rc[i]*S.dr[i]*S.dz[j];for(let i=1;i<N;i++)for(let j=1;j<N;j++)er+=S.P[i*n1+j]*S.M[i*n1+j]*S.hc[i]*S.kc[j];return[es,er]};
 const rates=()=>{const lm=S.lossMap(),D=S.pushAt();let X=0;for(let k=0;k<D.length;k++)X-=S.P[k]*D[k];return[lm.swirl-X,lm.rolling+X]};
 const[a0,b0]=parts();let r0=rates(),mS=0,mR=0;while(S.t<.3){const ta=S.t;S.step(0);const dt=S.t-ta,r1=rates();mS+=.5*(r0[0]+r1[0])*dt;mR+=.5*(r0[1]+r1[1])*dt;r0=r1}
 const[a1,b1]=parts();return[(a1-a0)-mS,(b1-b0)-mR]}
const H=books('arakawa+',.001),Q=books('arakawa+',.0005),F=books('flux');
const ratio=[Math.abs(H[0]/Q[0]),Math.abs(H[1]/Q[1])];
console.log(`43 split books, focused 48, t ≤ 0.3: dt cap 1e-3: swirl ${H[0].toExponential(2)}, rolling ${H[1].toExponential(2)} (|·| must be < 1e-5)`);
console.log(`43 time-step check: dt cap 1e-3 → 5e-4 shrinks swirl ×${ratio[0].toFixed(1)}, rolling ×${ratio[1].toFixed(1)} (must be ≥ 3)`);
console.log(`43 known-bad (flux-form carrying): rolling ${F[1].toExponential(2)} (must be > 1e-4) ${F[1]>1e-4?'caught':'MISSED'}; swirl ${F[0].toExponential(2)}`);
const ok=Math.abs(H[0])<1e-5&&Math.abs(H[1])<1e-5&&ratio[0]>=3&&ratio[1]>=3&&F[1]>1e-4;console.log('43 SPLIT BUDGET: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
