"""v0+25: build one lab frame from a saved state (the recipe the v0+24 frames used, written down this time).
eta binned to 96x96 in PHYSICAL (r,z) on the focused grid by keeping the strongest |value| per bin; stored as sign*sqrt(|eta|/max)*127."""
import numpy as np,base64,sys,json,os
HERE=os.path.dirname(os.path.abspath(__file__)); _w={'__file__':os.path.join(HERE,'peak_meter.py'),'__name__':'lib4'}; _sv=sys.argv; sys.argv=['x']
_s=open(_w['__file__']).read(); exec(_s[:_s.rindex("if len(sys.argv) > 1 and sys.argv[1] == 'read':")],_w); sys.argv=_sv
_C={}
def grid(n):
    if n not in _C: _C[n]=_w['f']['focused'](n,_w['f']['g']['build']())
    return _C[n]
def frame(path,w=None,d=None,M=96):
    z=np.load(path);E=z['E'];G=z['G'];n=E.shape[0];c=grid(int(z['N']));rr=np.clip((np.asarray(c.r)*M).astype(int),0,M-1);zz=np.clip((np.asarray(c.z)*M).astype(int),0,M-1)
    a=np.abs(E);mx=float(a.max());gx=float(np.abs(G).max())
    best=np.zeros((M,M));val=np.zeros((M,M));gs=np.zeros((M,M));gc=np.zeros((M,M))
    I=np.repeat(rr,n);J=np.tile(zz,n);av=a.ravel();ev=E.ravel()
    order=np.argsort(av)          # later (stronger) writes win
    best[I[order],J[order]]=av[order];val[I[order],J[order]]=ev[order]
    np.add.at(gs,(I,J),G.ravel());np.add.at(gc,(I,J),1)
    q=np.clip(np.rint(np.sign(val)*np.sqrt(np.abs(val)/mx)*127),-127,127).astype(np.int8)
    qg=np.clip(np.rint(gs/gc/gx*127),-127,127).astype(np.int8)
    return {'t':round(float(z['t']),4),'N':int(z['N']),'mx':mx,'gx':gx,'e':base64.b64encode(q.tobytes()).decode(),'g':base64.b64encode(qg.tobytes()).decode(),'w':w,'d':d}
if __name__=='__main__':
    f=frame(sys.argv[1]);R=json.load(open('/tmp/recorded.json'))
    o=[r for r in R if abs(r['t']-f['t'])<1e-6][0]
    a=np.frombuffer(base64.b64decode(o['e']),np.int8).astype(int);b=np.frombuffer(base64.b64decode(f['e']),np.int8).astype(int)
    print('t',f['t'],'mx',f['mx'],o['mx'],'cells differing',int((a!=b).sum()),'max diff',int(abs(a-b).max()))
