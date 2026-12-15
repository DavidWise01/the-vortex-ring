# v0+42 gate 45: the sheet profile meter on synthetic sheets with known answers (stretched grids). (a) one tilted sheet
# η = A·exp(−(n/w)²), w = 0.012, along a known normal: 1 peak; FWHM within 6% of 2√(ln2)·w and normal within 6° at N = 96
# (w ≈ 1.2 cells: the meter's own error there), within 1.5% and 1° at N = 384 (sampling step 1e-4 is 0.5% of the FWHM). (b) two parallel
# sheets 4w apart: 2 peaks. Known-bad: the same two sheets only 1.2w apart (no 30% dip between them) must read as 1 peak — and the
# meter must SAY 1, so a split it cannot resolve is reported as one sheet, which is the limit stated in the records.
import sys,math,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','tools'));from sheet_profile import profile
def grid(N):
    u=np.linspace(0,1,N+1);rn=u+.06*np.sin(2*np.pi*u)/(2*np.pi)*3;rn=(rn-rn[0])/(rn[-1]-rn[0]);return rn,u**1.15
rn,zn=grid(96);R,Z=np.meshgrid(rn,zn,indexing='ij');th=math.radians(25);nr,nz=math.cos(th),math.sin(th);w=.012
def sheet(off):return np.exp(-(((R-.6)*nr+(Z-.55)*nz-off)/w)**2)
a=profile(rn,zn,300*sheet(0));b=profile(rn,zn,300*(sheet(0)+.8*sheet(4*w)));c=profile(rn,zn,300*(sheet(0)+.8*sheet(1.2*w)))
ang=math.degrees(math.acos(min(1,abs(a['normal'][0]*nr+a['normal'][1]*nz))));fw=2*math.sqrt(math.log(2))*w
rn,zn=grid(384);R,Z=np.meshgrid(rn,zn,indexing='ij');a4=profile(rn,zn,300*sheet(0));ang4=math.degrees(math.acos(min(1,abs(a4['normal'][0]*nr+a4['normal'][1]*nz))))
print(f"45 one sheet, N = 96: {a['npeaks']} peak, FWHM off {abs(a['fwhm']/fw-1)*100:.1f}%, normal off {ang:.2f}° (≤ 6%, 6°); N = 384: {a4['npeaks']} peak, FWHM off {abs(a4['fwhm']/fw-1)*100:.2f}%, normal off {ang4:.2f}° (≤ 1.5%, 1°)")
print(f"45 two sheets 4w apart: {b['npeaks']} peaks (must be 2)")
print(f"45 known-bad (two sheets 1.2w apart, no dip): {c['npeaks']} peak (must read 1) {'caught' if c['npeaks']==1 else 'MISSED'}")
ok=a['npeaks']==1 and abs(a['fwhm']/fw-1)<.06 and ang<6 and a4['npeaks']==1 and abs(a4['fwhm']/fw-1)<.015 and ang4<1 and b['npeaks']==2 and c['npeaks']==1
print('45 SHEET PROFILE METER: '+('PASS' if ok else 'FAIL'));sys.exit(0 if ok else 1)
