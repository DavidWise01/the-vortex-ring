"""v0+20: the sheet's width sampled finely in time. Usage: python3 pulse.py SNAP.npz N T DT TAG  (also saves every 0.025)"""
import numpy as np, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
w = {'__file__': os.path.join(HERE, 'sheet_fwhm.py'), '__name__': 'lib3'}; _sv = sys.argv; sys.argv = ['x']
_s = open(w['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], w); sys.argv = _sv
f = w['f']; snap, N, T, DT, tag = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
c = f['focused'](N, f['g']['build']()); z = np.load(snap); G, E, t = z['G'], z['E'], float(z['t'])
hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); n_sub = max(1, int(math.ceil(DT/(0.1*hmin)))); dt = DT/n_sub; w0 = time.time()
print(f"pulse N={N} from t={t:.3f}, every {DT}, dt={dt:.2e}", flush=True)
while t < T-1e-9:
    for _ in range(n_sub): G, E = f['g']['step'](c, G, E, dt)
    t += DT; wd, dp = w['fwhm'](c, E)
    print(f"  t={t:.4f} fwhm {wd:.7f} depth {dp:8.2f} | {time.time()-w0:.0f}s", flush=True)
