"""v0+15: the sheet as ONE thin peak of eta (two steep flanks), measured by its full width at half its depth.
The 10-90% 'thickness' since v0+9 measures one FLANK of that peak; the two 'stripes' of |grad eta| are its two flanks.
Usage: python3 sheet_fwhm.py            — gate: a planted sech^2 sheet on the 512 grid to 2%; a step (no peak) is refused
       python3 sheet_fwhm.py read DIR   — FWHM at every saved snapshot"""
import numpy as np, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
g = {'__file__': os.path.join(HERE, 'sheet_wide.py'), '__name__': 'lib2'}; _sv = sys.argv; sys.argv = ['x']
_s = open(g['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1 and sys.argv[1] == 'run':")], g); sys.argv = _sv
f = {'__file__': os.path.join(HERE, 'focused.py'), '__name__': 'lib'}; sys.argv = ['x', '__lib__']
_f = open(f['__file__']).read(); exec(_f[:_f.index("if len(sys.argv) > 1 and sys.argv[1] == 'run':")], f); sys.argv = _sv
B = g['g']['bilinear']
def fwhm(c, E, w=0.03, n=12001):
    I = c.I; er = (E[2:, I]-E[:-2, I])/(c.r[2:]-c.r[:-2])[:, None]; ez = (E[I, 2:]-E[I, :-2])/(c.z[2:]-c.z[:-2])[None, :]
    zi = c.z[1:c.N]; A = np.abs(E[I, I]); k = np.unravel_index(A.argmax(), A.shape); lobe = (zi >= 0.5) if zi[k[1]] >= 0.5 else (zi < 0.5)
    gm = np.sqrt(er**2+ez**2)*lobe[None, :]; q = np.unravel_index(gm.argmax(), gm.shape)
    pr, pz = c.r[q[0]+1], c.z[q[1]+1]; nv = np.array([er[q], ez[q]]); nv /= np.linalg.norm(nv)
    s = np.linspace(-w, w, n); prof = B(c, E, np.clip(pr+s*nv[0], 0, 1), np.clip(pz+s*nv[1], 0, 1))
    sg = np.sign(prof[np.abs(prof).argmax()]); a = sg*prof; j = a.argmax(); top = a[j]
    if j in (0, n-1) or a[0] > 0.5*top and a[-1] > 0.5*top: return float('nan'), 0     # no peak inside the window: refuse
    lo = j
    while lo > 0 and a[lo] >= top/2: lo -= 1
    hi = j
    while hi < n-1 and a[hi] >= top/2: hi += 1
    if lo == 0 or hi == n-1: return float('nan'), 0
    xl = s[lo]+(top/2-a[lo])*(s[lo+1]-s[lo])/(a[lo+1]-a[lo]); xh = s[hi-1]+(top/2-a[hi-1])*(s[hi]-s[hi-1])/(a[hi]-a[hi-1])
    return xh-xl, top
if len(sys.argv) > 1 and sys.argv[1] == 'read':
    d = sys.argv[2]; c = None
    for fn in sorted(os.listdir(d)):
        z = np.load(os.path.join(d, fn)); c = c or f['focused'](int(z['N']), f['g']['build']())
        wd, top = fwhm(c, z['E']); print(f"  t={float(z['t']):.3f} fwhm {wd:.6f} depth {top:8.2f}", flush=True)
    sys.exit(0)
ok = True; c = f['focused'](512, f['g']['build']()); R, Z = np.meshgrid(c.r, c.z, indexing='ij')
for a in (0.0025, 0.005):
    E = -100/np.cosh((Z-0.685)/a)**2*np.exp(-((R-0.72)/0.06)**2); wd, _ = fwhm(c, E); ex = 2*a*math.acosh(math.sqrt(2))
    print(f"1 planted sheet, FWHM {ex:.6f}: read {wd:.6f} ({abs(wd-ex)/ex*100:.1f}% off)"); ok &= abs(wd-ex)/ex < 0.02
E = -100*np.tanh((Z-0.685)/0.004)*np.exp(-((R-0.72)/0.06)**2); wd, _ = fwhm(c, E)
print(f"2 known-bad, a step with no peak: read {wd} (must refuse: nan)"); ok &= math.isnan(wd)
print("FWHM TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
