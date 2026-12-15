// v0+25 gate 29: the lab's live solver keeps Σ rΓ to round-off (ν = 0). Known-bad: a planted hole in the outer wall MUST be seen.
// v0+26: runs on BOTH grids (uniform, focused). Gate 30: face audit — every reconstructed face value lies between its
// cell and the neighbour across the face. Known-bad: the old (centre-to-centre) cap on the focused grid MUST overshoot.
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','lab.html'),'utf8');
const core=s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'));
const makeSolver=new Function(core+';return makeSolver')();
function run(leak,preset,steps,focus){const S=makeSolver(48,preset,8,.45,focus);if(leak)S.leak(leak);const g0=S.gsum();
 for(let k=0;k<steps;k++)S.step(0);return[Math.abs(S.gsum()/g0-1),S.t]}
let ok=true;
for(const focus of [false,true])for(const p of ['can','duel']){const[d,t]=run(0,p,200,focus);console.log(`29 ${focus?'focused':'uniform'} ${p}: |ΣrΓ drift| = ${d.toExponential(2)} after t = ${t.toFixed(3)} (must be < 1e-12)`);if(!(d<1e-12))ok=false}
const[d]=run(1e-3,'can',200,true);console.log(`29 known-bad (hole in the outer wall, focused): drift ${d.toExponential(2)} (must be > 1e-6) ${d>1e-6?'caught':'MISSED'}`);if(!(d>1e-6))ok=false;
console.log('29 CONSERVE TEST: '+(ok?'PASS':'FAIL'));
function audit(old){const S=makeSolver(64,'can',8,.45,true,'mc');S.setRecon(old?'mc-nocap':'mc');let worst=0;for(let k=1;k<=400;k++){S.step(0);if(k%40==0)worst=Math.max(worst,S.audit())}return[worst,S.t]}
const[nw,tn]=audit(false),[ow]=audit(true);
console.log(`30 face audit, focused N = 64 to t = ${tn.toFixed(3)}: faces outside their neighbours = ${nw} (must be 0)`);
console.log(`30 known-bad (v0+26's centre-distance cap, no face cap): faces outside = ${ow} (must be > 0) ${ow>0?'caught':'MISSED'}`);
const ok30=nw===0&&ow>0;console.log('30 FACE AUDIT: '+(ok30?'PASS':'FAIL'));
// v0+27 gate 31: the push term is the regrouped swirl exchange. Regrouping must hold to 1e-12 for the live state;
// known-bad: one sign flipped on the z-faces must break it. And the push must converge to ∂z(Γ²)/r⁴ (error ÷ ≥ 3 per doubling).
let ok31=true;{const S=makeSolver(64,'can',8,.45,true,'mc');for(let k=0;k<150;k++)S.step(0);const g=S.exchangeCheck(false),b=S.exchangeCheck(true);
 console.log(`31 regrouping Σ F·H = Σ ψ·D: rel. error ${g.toExponential(2)} (must be < 1e-12); known-bad flipped sign: ${b.toExponential(2)} (must be > 1e-3) ${b>1e-3?'caught':'MISSED'}`);if(!(g<1e-12&&b>1e-3))ok31=false}
{let prev=null;for(const N of [48,96]){const S=makeSolver(N,'can',8,.45,false,'mc'),n1=N+1,D=S.pushAt();let me=0,mv=0;
 for(let i=1;i<N;i++)for(let j=1;j<N;j++){const r=S.rn[i],z=S.zn[j];if(r<.1)continue;const g=8*r*r*Math.exp(-((r-.45)**2+(z-.5)**2)/(2*.0144)),ex=2*g*g*(-(z-.5)/.0144)/r**4,nu=-D[i*n1+j]/(2*S.hc[i]*S.kc[j])/r;me=Math.max(me,Math.abs(nu-ex));mv=Math.max(mv,Math.abs(ex))}
 const e=me/mv;console.log(`31 push vs ∂z(Γ²)/r⁴, N = ${N}: max rel. error ${e.toExponential(2)}`+(prev?` (ratio ${(prev/e).toFixed(2)}, must be ≥ 3)`:''));if(prev&&prev/e<3)ok31=false;prev=e}}
console.log('31 EXCHANGE: '+(ok31?'PASS':'FAIL'));
// v0+28 gate 32: Arakawa carrying makes no energy. (a) Σψ·J on random fields < 1e-12 of Σ|ψ·J|, both grids. (b) smoke ring, no swirl,
// Arakawa + RK3 + κ, stream function solved hard: energy never steps up. Known-bad: the same with the 2-stage step MUST rise.
let ok32=true;
for(const f of [false,true]){const S=makeSolver(64,'smoke',8,.45,f,'mc',{carry:'arakawa',stepper:'rk3',kappa:3e-4});const r=S.jacobianCheck(true);
 console.log(`32 ${f?'focused':'uniform'} Σψ·J / Σ|ψ·J| on random fields: ${r.toExponential(2)} (must be < 1e-12)`);if(!(r<1e-12))ok32=false}
function smoke(stepper){globalThis.SW0=6000;globalThis.SW3=200;const S=makeSolver(64,'smoke',8,.45,true,'mc',{carry:'arakawa',stepper,kappa:stepper==='rk3'?3e-4:0});
 const e0=S.energy();let up=0,prev=1,rise=0;while(S.t<.2){S.step(0);const e=S.energy()/e0;if(e>prev*(1+1e-12))up++;prev=e;rise=Math.max(rise,e-1)}globalThis.SW0=undefined;globalThis.SW3=undefined;return[up,rise]}
{const[u,r]=smoke('rk3'),[u2,r2]=smoke('rk2');
 console.log(`32 smoke, focused, Arakawa + RK3 + κ: steps where energy went up = ${u}, max rise ${r.toExponential(2)} (must be 0 and ≤ 0)`);
 console.log(`32 known-bad (2-stage step, no smoothing): max rise ${r2.toExponential(2)} (must be > 1e-5) ${r2>1e-5?'caught':'MISSED'}`);
 if(!(u===0&&r<=0&&r2>1e-5))ok32=false}
console.log('32 ARAKAWA: '+(ok32?'PASS':'FAIL'));
// v0+29 gate 33: converged stream function ⇒ the best scheme (flux + RK3) never steps up on the focused grid to t = 0.3, and a finer
// grid keeps more energy (N 48 < N 96 at t = 0.3, uniform). Known-bad: an under-solved ψ (30 sweeps, ω = 1.85) on the
// focused grid MUST show a rise; that is the kind of error that hid inside v0+26-28's focused numbers.
let ok33=true;
function run33(N,f,sw,om){if(sw)globalThis.SW3=sw;if(om)globalThis.OMEGA=om;const S=makeSolver(N,'can',8,.45,f,'mc',{carry:'flux',stepper:'rk3'}),e0=S.energy();let mx=0;
 while(S.t<.3){S.step(0);mx=Math.max(mx,S.energy()/e0-1)}const e=S.energy()/e0;globalThis.SW3=undefined;globalThis.OMEGA=undefined;return[mx,e]}
{const[r]=run33(96,true),[,e48]=run33(48,false),[,e96]=run33(96,false),[rb]=run33(96,true,30,1.85);
 console.log(`33 focused N = 96, flux + RK3, converged ψ: max rise ${r.toExponential(2)} (must be ≤ 1e-9)`);
 console.log(`33 uniform energy at t = 0.3: N = 48 ${e48.toFixed(5)} < N = 96 ${e96.toFixed(5)} (must hold)`);
 console.log(`33 known-bad (ψ under-solved: 30 sweeps, ω = 1.85): max rise ${rb.toExponential(2)} (must be > 1e-5) ${rb>1e-5?'caught':'MISSED'}`);
 if(!(r<=1e-9&&e48<e96&&rb>1e-5))ok33=false}
console.log('33 CONVERGENCE: '+(ok33?'PASS':'FAIL'));
// v0+32 gate 34: the weighted operator A = w·L on the lab's real coefficients (focused N = 64): off-diagonals ≥ 0, row sums ≤ 0,
// symmetric to round-off ⇒ by Lean NSD.nsd it is negative semi-definite. Known-bad: one east coefficient scaled by 1.01 must break symmetry.
function check34(scaleBad){const S=makeSolver(64,'can',8,.45,true,'mc',{carry:'flux',stepper:'rk3'}),C=S.coef(),N=64,cE=Float64Array.from(C.cE);if(scaleBad)cE[20]*=1.01;
 const w=(i,j)=>C.hc[i]*C.kc[j]/C.rn[i];let negOff=0,posRow=0,asym=0;
 for(let i=1;i<N;i++)for(let j=1;j<N;j++){const W=w(i,j),e=W*cE[i],ww=W*C.cW[i],n=W*C.cN[j],sth=W*C.cS[j],diag=-(e+ww+n+sth);
  if(Math.min(e,ww,n,sth)<0)negOff++;const row=diag+(i+1<N?e:0)+(i-1>0?ww:0)+(j+1<N?n:0)+(j-1>0?sth:0);if(row>1e-9*Math.abs(diag))posRow++;
  if(i+1<N){const back=w(i+1,j)*C.cW[i+1];asym=Math.max(asym,Math.abs(e-back)/Math.abs(e))}if(j+1<N){const back=w(i,j+1)*C.cS[j+1];asym=Math.max(asym,Math.abs(n-back)/Math.abs(n))}}
 return[negOff,posRow,asym]}
let ok34=true;{const[a,b,c]=check34(false),[,,cb]=check34(true);
 console.log(`34 weighted L (focused N = 64): negative off-diagonals ${a}, positive row sums ${b}, max asymmetry ${c.toExponential(2)} (must be 0, 0, < 1e-12)`);
 console.log(`34 known-bad (one east coefficient ×1.01): asymmetry ${cb.toExponential(2)} (must be > 1e-6) ${cb>1e-6?'caught':'MISSED'}`);
 if(!(a===0&&b===0&&c<1e-12&&cb>1e-6))ok34=false}
console.log('34 NSD: '+(ok34?'PASS':'FAIL'));
process.exit(ok&&ok30&&ok31&&ok32&&ok33&&ok34?0:1);
