// v0+36 gate 39: width-aware WENO5 on the FOCUSED grid. For a quadratic's exact cell averages (cells and dual cells, r and z,
// both upwind directions): every candidate and the full nonlinear WENO5 must give the face value to < 1e-12 relative, the
// width-aware linear weights must all be > 0 (so Lean WenoZ.Z1 applies), and the linear blend must be exact for a quartic.
// Known-bad: the equal-spacing weights on the same grid must miss the quadratic by > 1e-4.
// Also: uniform N = 48, Γ WENO5 · η MC, multigrid: no energy step-up to t = 0.1; known-bad: the same with fixed-sweep SOR steps up.
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(path.join(__dirname,'..','lab.html'),'utf8');const M=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return{makeSolver,weno5,weno5w}')();
function exact(deg){const S=M.makeSolver(48,'can',8,.45,true,'weno5',{wenoW:'width'}),T=S.wenoTables;
 const f=x=>deg===2?1.3*x*x-.7*x+.4:2*x**4-1.1*x**3+1.3*x*x-.7*x+.4,F=x=>deg===2?1.3*x**3/3-.7*x*x/2+.4*x:2*x**5/5-1.1*x**4/4+1.3*x**3/3-.7*x*x/2+.4*x,avg=(lo,hi)=>(F(hi)-F(lo))/(hi-lo);
 let eW=0,eU=0,eC=0,eL=0,dmin=1e9,n=0;
 for(const[e,tabs]of[[S.rn,T.TGr],[S.zn,T.TGz],[T.eR,T.TEr],[T.eZ,T.TEz]])for(let dir=0;dir<2;dir++)for(let fi=0;fi<e.length;fi++){const t=tabs[dir][fi];if(!t)continue;n++;
  const v=(dir===0?[fi-3,fi-2,fi-1,fi,fi+1]:[fi+2,fi+1,fi,fi-1,fi-2]).map(k=>avg(e[k],e[k+1])),ex=f(e[fi]),sc=Math.max(1,Math.abs(ex));
  eW=Math.max(eW,Math.abs(M.weno5w(...v,t)-ex)/sc);eU=Math.max(eU,Math.abs(M.weno5(...v)-ex)/sc);dmin=Math.min(dmin,...t.d);
  const p=[t.c0[0]*v[0]+t.c0[1]*v[1]+t.c0[2]*v[2],t.c1[0]*v[1]+t.c1[1]*v[2]+t.c1[2]*v[3],t.c2[0]*v[2]+t.c2[1]*v[3]+t.c2[2]*v[4]];
  for(const q of p)eC=Math.max(eC,Math.abs(q-ex)/sc);eL=Math.max(eL,Math.abs(t.d[0]*p[0]+t.d[1]*p[1]+t.d[2]*p[2]-ex)/sc)}
 return{eW,eU,eC,eL,dmin,n}}
const q=exact(2),q4=exact(4);
function ups(solver){const S=M.makeSolver(48,'can',8,.45,false,'mix',{carry:'flux',stepper:'rk3',solver,mgtol:1e-6});const e0=S.energy();let prev=1,u=0;while(S.t<.1){S.step(0);const e=S.energy()/e0;if(e>prev*(1+1e-12))u++;prev=e}return u}
const um=ups('mg'),us=ups('sor');
console.log(`39 width-aware WENO5, focused 48, ${q.n} faces: quadratic — candidates ${q.eC.toExponential(2)}, full WENO5 ${q.eW.toExponential(2)} (must be < 1e-12); min linear weight ${q.dmin.toFixed(4)} (must be > 0); quartic, linear blend ${q4.eL.toExponential(2)} (must be < 1e-12)`);
console.log(`39 known-bad (equal-spacing weights, same quadratic): ${q.eU.toExponential(2)} (must be > 1e-4) ${q.eU>1e-4?'caught':'MISSED'}`);
console.log(`39 uniform 48, Γ WENO5 · η MC to t = 0.1: multigrid step-ups ${um} (must be 0); known-bad fixed-sweep SOR: ${us} (must be > 0) ${us>0?'caught':'MISSED'}`);
const ok=q.eC<1e-12&&q.eW<1e-12&&q.dmin>0&&q4.eL<1e-12&&q.eU>1e-4&&um===0&&us>0;console.log('39 WIDTH-AWARE WENO: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
