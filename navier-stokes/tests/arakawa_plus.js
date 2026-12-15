// v0+39 gate 42: η carried as Arakawa + limited correction ("arakawa+"), full WENO5, width weights only, multigrid, FOCUSED grid
// N = 48. (a) the energy budget closes: |ΔE − ∫ loss map dt| over t 0.1–0.2 < 1e-5 (flux form: ~2e-4); (b) no energy step-up to
// t = 0.4; (c) the rolling loss-map total is ≤ 0 at every step (the measured "only damps"). Known-bad: the same run with flux-form
// carrying must fail (a).
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(path.join(__dirname,'..','lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
function run(carry){const S=mk(48,'can',8,.45,true,'weno5',{carry,stepper:'rk3',solver:'mg',mgtol:1e-9,wenoW:'dlin'});const e0=S.energy();let E=e0,prev=1,ups=0,act=0,map=0,rollPos=0;
 while(S.t<.4){const lm=S.lossMap(),ta=S.t;S.step(0);const Ea=S.energy();if(ta>=.1&&ta<.2){act+=Ea-E;map+=(lm.swirl+lm.rolling)*(S.t-ta)}if(lm.rolling>0)rollPos++;
  if(Ea/e0>prev*(1+1e-12))ups++;prev=Ea/e0;E=Ea}return{left:act-map,ups,rollPos}}
const A=run('arakawa+'),F=run('flux');
console.log(`42 arakawa+, focused 48: budget leftover t 0.1–0.2 = ${A.left.toExponential(2)} (|·| must be < 1e-5); step-ups to 0.4 = ${A.ups} (must be 0); steps with rolling map > 0 = ${A.rollPos} (must be 0)`);
console.log(`42 known-bad (flux-form carrying, same run): leftover ${F.left.toExponential(2)} (must be > 1e-5) ${F.left>1e-5?'caught':'MISSED'}`);
const ok=Math.abs(A.left)<1e-5&&A.ups===0&&A.rollPos===0&&F.left>1e-5;console.log('42 ARAKAWA + CORRECTION: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
