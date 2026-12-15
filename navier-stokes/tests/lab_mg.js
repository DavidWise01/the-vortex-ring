// v0+35 gate 38: the lab's own multigrid ψ-solve (JS) must reproduce the C multigrid run (N = 48, t = 0.3, tol 1e-11,
// uniform AND focused) to < 1e-9 relative, and at the t = 0.3 state a multigrid solve from zero must match a converged SOR
// solve to < 1e-10. Known-bad: the JS run with SOR, compared against the C multigrid run, must differ by > 1e-9 (the
// comparison can see a solver change).
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const dir=path.join(__dirname,'..'),bin=path.join(require('os').tmpdir(),'swirl_labmg_gate');
execFileSync('gcc',['-O2','-o',bin,path.join(dir,'csolver','swirl.c'),'-lm']);
const s=fs.readFileSync(path.join(dir,'lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
function js(focus,solver){const S=mk(48,'can',8,.45,focus,'mc',{carry:'flux',stepper:'rk3',solver,mgtol:1e-11});while(S.t<.3)S.step(0);
 let m=0;for(const v of S.E)m=Math.max(m,Math.abs(v));return{v:[S.energy(),m],S}}
function c(g){const o=JSON.parse(execFileSync(bin,['48',g,'mc','0.3','mg'],{env:{...process.env,MGTOL:'1e-11'}}).toString());return[o['t0.3'].E,o['t0.3'].peak]}
const rel=(a,b)=>Math.max(Math.abs(a[0]-b[0])/Math.abs(b[0]),Math.abs(a[1]-b[1])/Math.abs(b[1]));
const U=js(false,'mg'),F=js(true,'mg'),cu=c('0'),cf=c('1');
// js energy() is the raw E2; the C prints E/E0 — normalise the JS by its own start
const e0u=mk(48,'can',8,.45,false,'mc',{}).energy(),e0f=mk(48,'can',8,.45,true,'mc',{}).energy();
const du=rel([U.v[0]/e0u,U.v[1]],cu),df=rel([F.v[0]/e0f,F.v[1]],cf);
const S=F.S,P=S.P,ref=Float64Array.from(P);S.solveConv();const conv=Float64Array.from(P);P.fill(0);S.mgSolve(1e-12);
let d=0,pm=0;for(let k=0;k<P.length;k++){d=Math.max(d,Math.abs(P[k]-conv[k]));pm=Math.max(pm,Math.abs(conv[k]))}const dc=d/pm;P.set(ref);
const B=js(false,'sor'),bad=rel([B.v[0]/e0u,B.v[1]],cu);
console.log(`38 lab MG vs C MG, N = 48, t = 0.3: uniform ${du.toExponential(2)}, focused ${df.toExponential(2)} (must be < 1e-9); MG vs converged SOR (focused) ${dc.toExponential(2)} (must be < 1e-10)`);
console.log(`38 known-bad (lab SOR vs C MG): ${bad.toExponential(2)} (must be > 1e-9) ${bad>1e-9?'caught':'MISSED'}`);
const ok=du<1e-9&&df<1e-9&&dc<1e-10&&bad>1e-9;console.log('38 LAB MULTIGRID: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
