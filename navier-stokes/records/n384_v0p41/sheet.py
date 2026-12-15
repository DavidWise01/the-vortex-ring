import json,sys,numpy as np
def fwhm(x,v,k):
    h=v[k]/2;  # walk out both sides, linear interp
    i=k
    while i>0 and v[i]>h:i-=1
    xl=x[i]+(h-v[i])/(v[i+1]-v[i])*(x[i+1]-x[i]) if v[i]<=h else x[i]
    j=k
    while j<len(v)-1 and v[j]>h:j+=1
    xr=x[j-1]+(h-v[j-1])/(v[j]-v[j-1])*(x[j]-x[j-1]) if v[j]<=h else x[j]
    return xr-xl,xl,xr
def analyse(path):
    d=json.load(open(path));N=d['N'];n1=N+1;rn=np.array(d['rn']);zn=np.array(d['zn']);E=np.abs(np.array(d['E']).reshape(n1,n1))
    i,j=np.unravel_index(np.argmax(E),E.shape)
    wr,_,_=fwhm(rn,E[:,j],i);wz,_,_=fwhm(zn,E[i,:],j)
    hr=(rn[min(i+1,N)]-rn[max(i-1,0)])/2;hz=(zn[min(j+1,N)]-zn[max(j-1,0)])/2
    if wr<wz:dlt,h,ax=wr,hr,'r'
    else:dlt,h,ax=wz,hz,'z'
    return dict(N=N,peak=float(E[i,j]),r=float(rn[i]),z=float(zn[j]),wr=float(wr),wz=float(wz),delta=float(dlt),axis=ax,h=float(h),cells=float(dlt/h),h_uniform=1/N)
for p in sys.argv[1:]:print(p.split('/')[-1],json.dumps({k:(round(v,5) if isinstance(v,float) else v) for k,v in analyse(p).items()}))
