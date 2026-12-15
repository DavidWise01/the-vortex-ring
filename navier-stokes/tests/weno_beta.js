// v0+37 gate 40: (a) the width-aware smoothness indicators — β_k = ∫ over the central cell of Δx(p_k')² + Δx³(p_k'')², from each
// candidate's actual quadratic — must equal the equal-spacing 13/12, 1/4 formulas on equal cells (< 1e-12 relative, random data);
// (b) the lab default on the focused grid (N = 48, Γ WENO5 · η MC, equal-spacing candidates + width-aware linear weights,
// multigrid) must not step energy up to t = 0.4. Known-bad: the same with width-aware candidates steps up.
const fs=require('fs'),path=require('path');
const s=fs.readFileSync(path.join(__dirname,'..','lab.html'),'utf8');const M=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return{makeSolver,wenoTable}')();
const e=[...Array(14)].map((_,k)=>.8+k*.29);let be=0;const q=(B,x,y,z)=>B[0][0]*x*x+B[1][1]*y*y+B[2][2]*z*z+2*(B[0][1]*x*y+B[0][2]*x*z+B[1][2]*y*z);
for(const dir of[1,-1])for(let f=4;f<10;f++){const t=M.wenoTable(e,f,dir);for(let r=0;r<40;r++){const[v1,v2,v3,v4,v5]=[...Array(5)].map(()=>Math.random()*4-2);
 const ref=[13/12*(v1-2*v2+v3)**2+.25*(v1-4*v2+3*v3)**2,13/12*(v2-2*v3+v4)**2+.25*(v2-v4)**2,13/12*(v3-2*v4+v5)**2+.25*(3*v3-4*v4+v5)**2];
 const got=[q(t.B[0],v1,v2,v3),q(t.B[1],v2,v3,v4),q(t.B[2],v3,v4,v5)];for(let k=0;k<3;k++)be=Math.max(be,Math.abs(got[k]-ref[k])/Math.max(1,ref[k]))}}
function ups(w){const S=M.makeSolver(48,'can',8,.45,true,'mix',{carry:'flux',stepper:'rk3',solver:'mg',mgtol:1e-6,wenoW:w});const e0=S.energy();let p=1,u=0;while(S.t<.4){S.step(0);const x=S.energy()/e0;if(x>p*(1+1e-12))u++;p=x}return u}
const ud=ups('dlin'),uw=ups('width');
console.log(`40 width-aware β on equal cells vs 13/12, 1/4 formulas: ${be.toExponential(2)} (must be < 1e-12)`);
console.log(`40 focused 48, lab default (Γ WENO5 · η MC, width linear weights only): step-ups to t = 0.4 = ${ud} (must be 0)`);
console.log(`40 known-bad (width-aware candidates, same run): ${uw} step-ups (must be > 0) ${uw>0?'caught':'MISSED'}`);
const ok=be<1e-12&&ud===0&&uw>0;console.log('40 WENO INDICATORS + DEFAULT: '+(ok?'PASS':'FAIL'));process.exit(ok?0:1);
