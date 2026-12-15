"""v0+42 sheet profile meter (numpy only). At the corner of largest |eta|: normal = eigenvector of the larger-|eigenvalue| of the
Hessian of |eta|; sample eta along it +-half (bilinear on the non-uniform grid); count peaks (local maxima >= 25% of the profile max,
separated by a dip below 70% of the smaller); FWHM of the main peak; cells across = FWHM / local cell size along the normal."""
import json,sys,numpy as np
def bilinear(rn,zn,E,r,z):
    i=np.clip(np.searchsorted(rn,r)-1,0,len(rn)-2);j=np.clip(np.searchsorted(zn,z)-1,0,len(zn)-2)
    tr=np.clip((r-rn[i])/(rn[i+1]-rn[i]),0,1);tz=np.clip((z-zn[j])/(zn[j+1]-zn[j]),0,1)
    return (1-tr)*(1-tz)*E[i,j]+tr*(1-tz)*E[i+1,j]+(1-tr)*tz*E[i,j+1]+tr*tz*E[i+1,j+1]
def profile(rn,zn,E,half=.06,ns=1201):
    A=np.abs(E);i,j=np.unravel_index(np.argmax(A),A.shape)
    def d2(x,f,k):
        hm=x[k]-x[k-1];hp=x[k+1]-x[k];return 2*((f[k+1]-f[k])/hp-(f[k]-f[k-1])/hm)/(hp+hm)
    Hrr=d2(rn,A[:,j],i);Hzz=d2(zn,A[i,:],j)
    Hrz=((A[i+1,j+1]-A[i+1,j-1])-(A[i-1,j+1]-A[i-1,j-1]))/((zn[j+1]-zn[j-1])*(rn[i+1]-rn[i-1]))
    w,V=np.linalg.eigh(np.array([[Hrr,Hrz],[Hrz,Hzz]]));nr,nz=V[:,int(np.argmax(np.abs(w)))]
    s=np.linspace(-half,half,ns);v=np.abs(bilinear(rn,zn,E,rn[i]+s*nr,zn[j]+s*nz));vm=v.max()
    pk=[q for q in range(1,ns-1) if v[q]>=v[q-1] and v[q]>v[q+1] and v[q]>=.25*vm];sep=[]
    for q in pk:
        if not sep:sep.append(q);continue
        a=sep[-1]
        if v[a:q+1].min()<.7*min(v[a],v[q]):sep.append(q)
        elif v[q]>v[a]:sep[-1]=q
    m=int(np.argmax(v));h=v[m]/2;l=m
    while l>0 and v[l]>h:l-=1
    r=m
    while r<ns-1 and v[r]>h:r+=1
    hloc=abs(nr)*(rn[i+1]-rn[i-1])/2+abs(nz)*(zn[j+1]-zn[j-1])/2
    return dict(npeaks=len(sep),peaks_at=[float(s[q]) for q in sep],fwhm=float(s[r]-s[l]),cells=float((s[r]-s[l])/hloc),normal=[float(nr),float(nz)],
                r=float(rn[i]),z=float(zn[j]),peak=float(A[i,j]),prof=[float(x/vm) for x in v[::10]],s=[float(x) for x in s[::10]])
def load(path):
    d=json.load(open(path));N=d['N'];return np.array(d['rn']),np.array(d['zn']),np.array(d['E']).reshape(N+1,N+1)
if __name__=='__main__':
    for p in sys.argv[1:]:
        r=profile(*load(p));print(p.split('/')[-1],json.dumps({k:(round(v,5) if isinstance(v,float) else v) for k,v in r.items() if k not in('prof','s')}))
