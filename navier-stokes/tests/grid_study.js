const fs=require('fs');const s=fs.readFileSync(require('path').join(__dirname,'..','lab.html'),'utf8');const mk=new Function(s.slice(s.indexOf('/*SOLVER*/'),s.indexOf('/*END SOLVER*/'))+';return makeSolver')();
const N=+process.argv[2],focus=process.argv[3]==='1';const S=mk(N,'can',8,.45,focus,'mc',{carry:'flux',stepper:'rk3'}),n1=N+1,e0=S.energy(),w0=Date.now();const out={N,focus};
function pk(){let m=0,bi=0,bj=0;for(let i=1;i<N;i++)for(let j=1;j<N;j++){const v=Math.abs(S.E[i*n1+j]);if(v>m){m=v;bi=i;bj=j}}return{peak:+m.toFixed(2),r:+S.rn[bi].toFixed(4),z:+S.zn[bj].toFixed(4),sign:Math.sign(S.E[bi*n1+bj])}}
for(const T of [.3,.5,.7,.82]){while(S.t<T)S.step(0);out['t'+T]={E:+(S.energy()/e0).toFixed(5),...pk(),t:+S.t.toFixed(4)}}
out.sec=((Date.now()-w0)/1000).toFixed(0);console.log(JSON.stringify(out))
