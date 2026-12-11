"""v0+21: read the sheet AT ITS PEAK. Find max |eta| in the lobe, take the local Hessian there (quadratic fit), and measure
across the sheet along the Hessian's strongest-curvature principal axis (Jacobi frame): half-depth width + depth.
Usage: python3 peak_meter.py              gate: planted skewed trough with a steep wall away from its peak
       python3 peak_meter.py read DIR      every snapshot
       python3 peak_meter.py run SNAP.npz N T DT TAG   step on, reading at the peak every DT"""
import numpy as np, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
w = {'__file__': os.path.join(HERE, 'sheet_fwhm.py'), '__name__': 'lib3'}; _sv = sys.argv; sys.argv = ['x']
_s = open(w['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], w); sys.argv = _sv
f, B = w['f'], w['B']
def peak_read(c, E, win=0.03, n=12001):
    I = c.I; A = np.abs(E[I, I]); k = np.unravel_index(A.argmax(), A.shape); i, j = k[0]+1, k[1]+1
    sg = np.sign(E[i, j]); r0, z0 = c.r[i], c.z[j]
    ii = slice(max(i-3, 1), i+4); jj = slice(max(j-3, 1), j+4)        # local quadratic fit around the peak
    R, Z = np.meshgrid(c.r[ii]-r0, c.z[jj]-z0, indexing='ij'); V = sg*E[ii, jj]
    M = np.stack([np.ones(R.size), R.ravel(), Z.ravel(), R.ravel()**2, (R*Z).ravel(), Z.ravel()**2], 1)
    co = np.linalg.lstsq(M, V.ravel(), rcond=None)[0]; Hs = np.array([[2*co[3], co[4]], [co[4], 2*co[5]]])
    ev, evec = np.linalg.eigh(Hs); nv = evec[:, np.argmin(ev)]          # most negative curvature = across the sheet
    s = np.linspace(-win, win, n); p = sg*B(c, E, np.clip(r0+s*nv[0], 0, 1), np.clip(z0+s*nv[1], 0, 1)); jm = p.argmax(); top = p[jm]
    lo = jm
    while lo > 0 and p[lo] >= top/2: lo -= 1
    hi = jm
    while hi < n-1 and p[hi] >= top/2: hi += 1
    if lo == 0 or hi == n-1: return float('nan'), top, r0, z0, nv
    xl = s[lo]+(top/2-p[lo])*(s[lo+1]-s[lo])/(p[lo+1]-p[lo]); xh = s[hi-1]+(top/2-p[hi-1])*(s[hi]-s[hi-1])/(p[hi]-p[hi-1])
    return xh-xl, top, r0, z0, nv
if len(sys.argv) > 1 and sys.argv[1] == 'read':
    d = sys.argv[2]; c = None
    for fn in sorted(os.listdir(d)):
        z = np.load(os.path.join(d, fn)); c = c or f['focused'](int(z['N']), f['g']['build']())
        wd, dp, r0, z0, nv = peak_read(c, z['E']); wo = w['fwhm'](c, z['E'])[0]
        print(f"  t={float(z['t']):.4f} peakwidth {wd:.6f} depth {dp:8.2f} at r={r0:.4f} z={z0:.4f} n=({nv[0]:+.2f},{nv[1]:+.2f}) | old {wo:.6f}", flush=True)
    sys.exit(0)
if len(sys.argv) > 1 and sys.argv[1] == 'run':
    snap, N, T, DT, tag = sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
    c = f['focused'](N, f['g']['build']()); z = np.load(snap); G, E, t = z['G'], z['E'], float(z['t'])
    hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); n_sub = max(1, int(math.ceil(DT/(0.1*hmin)))); dt = DT/n_sub; w0 = time.time()
    sd = f"/home/claude/states/snap_{tag}"; os.makedirs(sd, exist_ok=True); print(f"peak run N={N} from t={t:.4f} every {DT} dt={dt:.2e}", flush=True)
    while t < T-1e-9:
        for _ in range(n_sub): G, E = f['g']['step'](c, G, E, dt)
        t += DT; np.savez(f"{sd}/t{t:.4f}.npz", G=G, E=E, t=t, N=N)
        wd, dp, r0, z0, nv = peak_read(c, E); wo = w['fwhm'](c, E)[0]
        print(f"  t={t:.4f} peakwidth {wd:.6f} depth {dp:8.2f} at r={r0:.4f} z={z0:.4f} | old {wo:.6f} | {time.time()-w0:.0f}s", flush=True)
    sys.exit(0)
ok = True; c = f['focused'](512, f['g']['build']()); R, Z = np.meshgrid(c.r, c.z, indexing='ij'); a = 0.004
E = -150/np.cosh((Z-0.40)/a)**2*np.exp(-((R-0.70)/0.03)**2)                    # the sheet, peak at (0.70, 0.40)
E += -90*np.tanh((R-0.745)/0.0015)*np.exp(-((Z-0.42)/0.01)**2)*0.5-45*np.exp(-((Z-0.42)/0.01)**2)   # a steep wall 0.045 away
E[0] = E[-1] = 0; E[:, 0] = E[:, -1] = 0
wd, dp, r0, z0, nv = peak_read(c, E); ex = 2*a*math.acosh(math.sqrt(2))
I = c.I; er = (E[2:, I]-E[:-2, I])/(c.r[2:]-c.r[:-2])[:, None]; ez = (E[I, 2:]-E[I, :-2])/(c.z[2:]-c.z[:-2])[None, :]
q = np.unravel_index(np.sqrt(er**2+ez**2).argmax(), er.shape); sr, sz = c.r[q[0]+1], c.z[q[1]+1]
print(f"1 planted sheet (half-depth width {ex:.6f}) with a steep wall 0.045 away: peak meter reads at r={r0:.4f} z={z0:.4f}, width {wd:.6f} ({abs(wd-ex)/ex*100:.1f}% off)")
print(f"2 known-bad for the OLD meter: its steepest point is at r={sr:.4f} z={sz:.4f}, {math.hypot(sr-0.70, sz-0.40):.3f} from the peak")
ok &= abs(r0-0.70) < 0.002 and abs(z0-0.40) < 0.002 and abs(wd-ex)/ex < 0.03 and math.hypot(sr-0.70, sz-0.40) > 0.02
print("PEAK METER TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
