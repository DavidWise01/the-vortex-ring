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
function audit(old){const S=makeSolver(64,'can',8,.45,true);S.setOldCap(old);let worst=0;for(let k=1;k<=400;k++){S.step(0);if(k%40==0)worst=Math.max(worst,S.audit())}return[worst,S.t]}
const[nw,tn]=audit(false),[ow]=audit(true);
console.log(`30 face audit, focused N = 64 to t = ${tn.toFixed(3)}: faces outside their neighbours = ${nw} (must be 0)`);
console.log(`30 known-bad (old centre-to-centre cap): faces outside = ${ow} (must be > 0) ${ow>0?'caught':'MISSED'}`);
const ok30=nw===0&&ow>0;console.log('30 FACE AUDIT: '+(ok30?'PASS':'FAIL'));
process.exit(ok&&ok30?0:1);
