// v0+34 gate 36: the multigrid ψ-solve (alternating line Gauss–Seidel smoother) must match a converged SOR solve
// to < 1e-10 relative, on the uniform AND the focused grid (N = 48, the state at t = 0.3).
// Known-bad: the same multigrid with a POINT smoother on the focused grid must fail to reach 1e-10 in 40 cycles.
const path=require('path'),{execFileSync}=require('child_process');
const dir=path.join(__dirname,'..'),bin=path.join(require('os').tmpdir(),'swirl_mg_gate');
execFileSync('gcc',['-O2','-o',bin,path.join(dir,'csolver','swirl.c'),'-lm']);
const run=(g,line)=>JSON.parse(execFileSync(bin,['48',g,'mc','0.3','cmp'],{env:{...process.env,LINE:String(line)}}).toString()).cmp;
const u=run('0',1),f=run('1',1),bad=run('1',0);
console.log(`36 MG vs converged SOR, N = 48: uniform ${u.rel.toExponential(2)} (${u.cycles} cycles), focused ${f.rel.toExponential(2)} (${f.cycles} cycles) (must be < 1e-10)`);
console.log(`36 known-bad (point smoother, focused): ${bad.rel.toExponential(2)} after ${bad.cycles} cycles (must be > 1e-10) ${bad.rel>1e-10?'caught':'MISSED'}`);
const ok=u.rel<1e-10&&f.rel<1e-10&&bad.rel>1e-10;console.log('36 MULTIGRID: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
