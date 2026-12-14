// v0+25 gate 29: the lab's live solver keeps Σ rΓ to round-off (ν = 0). Known-bad: a planted hole in the outer wall MUST be seen.
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','lab.html'),'utf8');
const core=s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'));
const makeSolver=new Function(core+';return makeSolver')();
function run(leak,preset,steps){const S=makeSolver(48,preset,8,.45);if(leak)S.leak(leak);const g0=S.gsum();let e0=S.energy(),emax=0;
 for(let k=0;k<steps;k++){S.step(0);emax=Math.max(emax,Math.abs(S.energy()/e0-1))}return[Math.abs(S.gsum()/g0-1),emax,S.t]}
let ok=true;
for(const p of ['can','duel']){const[d,e,t]=run(0,p,300);console.log(`29 ${p}: |ΣrΓ drift| = ${d.toExponential(2)} after t = ${t.toFixed(3)} (must be < 1e-12); energy drift max ${e.toExponential(2)}`);if(!(d<1e-12))ok=false}
const[d]=run(1e-4,'can',300);console.log(`29 known-bad (hole in the outer wall): drift ${d.toExponential(2)} (must be > 1e-6) ${d>1e-6?'caught':'MISSED'}`);if(!(d>1e-6))ok=false;
console.log('29 CONSERVE TEST: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
