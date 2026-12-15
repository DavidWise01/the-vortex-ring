// v0+34 gate 37: the energy-loss map (limited minus centred transport, per cell and per corner) must add up to the
// measured energy rate of one step to within 10 % (N = 48, uniform, MC, t = 0.5).
// Known-bad: the swirl part alone (rolling loss left out) must fall outside 0.9–1.1, so the gate can see a missing term.
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(path.join(__dirname,'..','lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
const S=mk(48,'can',8,.45,false,'mc',{carry:'flux',stepper:'rk3'});while(S.t<.5)S.step(0);
const lm=S.lossMap(),tot=lm.swirl+lm.rolling,e1=S.energy(),t1=S.t;S.step(0);const rate=(S.energy()-e1)/(S.t-t1),cov=tot/rate;
const badCov=lm.swirl/rate;
console.log(`37 loss map, N = 48, t = 0.5: swirl ${lm.swirl.toExponential(3)}, rolling ${lm.rolling.toExponential(3)}, measured ${rate.toExponential(3)}, covered ${cov.toFixed(3)} (must be 0.9–1.1)`);
console.log(`37 known-bad (swirl part only): covered ${badCov.toFixed(3)} (must fall outside 0.9–1.1) ${badCov<.9||badCov>1.1?'caught':'MISSED'}`);
const ok=cov>.9&&cov<1.1&&(badCov<.9||badCov>1.1);console.log('37 LOSS MAP: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
