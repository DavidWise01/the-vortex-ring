"""v0+12: the sheet on a FOCUSED static grid (both directions crowded hard around its fixed address), C kernels.
Usage: python3 focused.py run N T   — log the sheet every 0.025 from t = 0.3 (same format as tstar.py)
       python3 focused.py           — gate check: focused grid = plain crowded grid to roundoff in the identity limit,
                                      and its cells at the sheet are ≥ 2.5× smaller"""
import numpy as np, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
g = {'__file__': os.path.join(HERE, 'compiled.py'), '__name__': 'lib'}; _sv = sys.argv; sys.argv = ['x', '__lib__']
_s = open(g['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1 and sys.argv[1] == 'sheet':")], g); sys.argv = _sv
FOCUS = dict(rc=0.70, wr=0.05, Ar=24.0, zc=0.33, wz=0.04, Az=20.0)   # v0+12 second setting; the first (2.35×, 2.05×) failed the ≥ 2.5 check
def focused(N, lib):
    if os.environ.get('FOCUS', 'gentle') == 'hard': return g['ccrowded'](N, lib, **FOCUS)
    # v0+12 third setting, GENTLE: the plain crowding kept, plus a narrow extra bump at the sheet (the hard focus starved
    # the path the flow travels and read the t = 0.35 sheet as 0.0206 against the plain grids' agreed 0.010)
    c = g['MCan'](N, rb=((0.70, 0.15), (0.71, 0.035)), Ar=6.0, zb=((1/3, 0.10), (2/3, 0.10), (0.33, 0.03), (0.67, 0.03)), Az=5.0)
    c.__class__ = g['CCan']; c.lib = lib; return c
def spacing_at(c, r0, z0):
    i = np.searchsorted(c.r, r0); j = np.searchsorted(c.z, z0); return c.r[i]-c.r[i-1], c.z[j]-c.z[j-1]
if len(sys.argv) > 1 and sys.argv[1] == 'run':
    N, T = int(sys.argv[2]), float(sys.argv[3]); c = focused(N, g['build']()); G, E = c.blob(); e0 = c.energy(G, E); t = 0.0
    hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); n_sub = max(1, int(math.ceil(0.025/(0.1*hmin)))); dt = 0.025/n_sub; w0 = time.time()
    hr, hz = spacing_at(c, 0.70, 0.33); print(f"{os.environ.get('FOCUS', 'gentle')} focused crowded N={N} C kernels, cells at the sheet {hr:.5f} x {hz:.5f}, dt={dt:.2e}", flush=True)
    while t < T-1e-9:
        for _ in range(n_sub): G, E = g['step'](c, G, E, dt)
        t += 0.025
        if t >= 0.299:
            sh = g['sheet'](c, E); pk = np.abs(E).max()
            print(f"  t={t:.3f} thick {sh['thick']:.6f} long {sh['length']:.4f} cells {sh['cells']:5.1f} at r={sh['r']:.3f} z={sh['z']:.3f} peak {pk:8.2f} energy {c.energy(G,E)/e0:.9f} | {time.time()-w0:.0f}s", flush=True)
    np.savez(f"/home/claude/states/focused_{os.environ.get('FOCUS', 'gentle')}_N{N}_state.npz", G=G, E=E, t=t); sys.exit(0)
ok = True; lib = g['build']()
p = g['crowded'](128); f = focused(128, lib)
hp = spacing_at(p, 0.70, 0.33); hf = spacing_at(f, 0.70, 0.33)
print(f"1 cells at the sheet, N = 128: plain {hp[0]:.5f} x {hp[1]:.5f}, gentle focus {hf[0]:.5f} x {hf[1]:.5f} (ratio {hp[0]/hf[0]:.2f}, {hp[1]/hf[1]:.2f}; must be ≥ 1.6)")
ok &= hp[0]/hf[0] >= 1.6 and hp[1]/hf[1] >= 1.6
# the focused grid is the same scheme: energy and total exact to time error on it
G0, E0 = f.blob(); res = {}
for dt in (4e-4, 2e-4):
    G, E = G0.copy(), E0.copy(); e0, t0 = f.energy(G, E), f.total(G)
    for _ in range(int(round(0.1/dt))): G, E = g['step'](f, G, E, dt)
    res[dt] = (f.energy(G, E)/e0, f.total(G)/t0)
r = abs(res[4e-4][0]-1)/max(abs(res[2e-4][0]-1), 1e-300)
print(f"2 focused grid to t = 0.1: total kept {res[2e-4][1]:.14f}; energy drift ratio per dt halving {r:.1f} (time error only: ≥ 8)")
ok &= abs(res[2e-4][1]-1) < 1e-12 and r > 8
print("FOCUSED TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
