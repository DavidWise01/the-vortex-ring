// v0+41 gate 44: the C port's honest scheme — full WENO5, η by Arakawa + limited correction, width weights only, multigrid —
// must match the lab's JS to < 1e-9 relative in E and peak |η| at t = 0.3 (N = 48, uniform AND focused).
// Known-bad: the C run with flux-form carrying (CARRY unset) against the same JS must differ by > 1e-9.
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const dir=path.join(__dirname,'..'),bin=path.join(require('os').tmpdir(),'swirl_gate41');
execFileSync('gcc',['-O2','-o',bin,path.join(dir,'csolver','swirl.c'),'-lm']);
const s=fs.readFileSync(path.join(dir,'lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
function js(focus){const S=mk(48,'can',8,.45,focus,'weno5',{carry:'arakawa+',stepper:'rk3',solver:'mg',mgtol:1e-11,wenoW:'dlin'});const e0=S.energy();while(S.t<.3)S.step(0);let m=0;for(const v of S.E)m=Math.max(m,Math.abs(v));return[S.energy()/e0,m]}
function c(g,carry){const env={...process.env,MGTOL:'1e-11',WENOW:'dlin'};if(carry)env.CARRY=carry;else delete env.CARRY;const o=JSON.parse(execFileSync(bin,['48',g,'weno5','0.3','mg'],{env}).toString())['t0.3'];return[o.E,o.peak]}
const rel=(a,b)=>Math.max(Math.abs(a[0]-b[0])/Math.abs(b[0]),Math.abs(a[1]-b[1])/Math.abs(b[1]));
const ju=js(false),jf=js(true),du=rel(c('0','arakawa+'),ju),df=rel(c('1','arakawa+'),jf),bad=rel(c('1',null),jf);
console.log(`44 C honest scheme vs JS, N = 48, t = 0.3: uniform ${du.toExponential(2)}, focused ${df.toExponential(2)} (must be < 1e-9)`);
console.log(`44 known-bad (C with flux-form carrying vs JS arakawa+): ${bad.toExponential(2)} (must be > 1e-9) ${bad>1e-9?'caught':'MISSED'}`);
const ok=du<1e-9&&df<1e-9&&bad>1e-9;console.log('44 C PORT, HONEST SCHEME: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
