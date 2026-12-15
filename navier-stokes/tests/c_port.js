// v0+33 gate 35: the C port of the lab solver must reproduce the JS solver (N = 48, t ≤ 0.3, MC and WENO5) to 1e-9 relative.
// Known-bad: C with WENO5 compared against JS with MC must differ by > 1e-6 (the comparison can see a real difference).
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const dir=path.join(__dirname,'..'),bin=path.join(require('os').tmpdir(),'swirl_gate');
execFileSync('gcc',['-O2','-o',bin,path.join(dir,'csolver','swirl.c'),'-lm']);
const s=fs.readFileSync(path.join(dir,'lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
function js(recon){const S=mk(48,'can',8,.45,false,recon,{carry:'flux',stepper:'rk3'}),n1=49,e0=S.energy();while(S.t<.3)S.step(0);let m=0;for(let i=1;i<48;i++)for(let j=1;j<48;j++)m=Math.max(m,Math.abs(S.E[i*n1+j]));return[S.energy()/e0,m]}
function c(recon){const o=JSON.parse(execFileSync(bin,['48','0',recon,'0.3']).toString());return[o['t0.3'].E,o['t0.3'].peak]}
const rel=(a,b)=>Math.max(Math.abs(a[0]-b[0])/Math.abs(b[0]),Math.abs(a[1]-b[1])/Math.abs(b[1]));
const dm=rel(c('mc'),js('mc')),dw=rel(c('weno5'),js('weno5')),bad=rel(c('weno5'),js('mc'));
console.log(`35 C vs JS, N = 48, t = 0.3: MC ${dm.toExponential(2)}, WENO5 ${dw.toExponential(2)} (must be < 1e-9)`);
console.log(`35 known-bad (C WENO5 vs JS MC): ${bad.toExponential(2)} (must be > 1e-6) ${bad>1e-6?'caught':'MISSED'}`);
const ok=dm<1e-9&&dw<1e-9&&bad>1e-6;console.log('35 C PORT: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
