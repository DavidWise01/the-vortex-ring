"""v0+11: the sheet's thickness as a sequence in time, on static crowded grids (C kernels), saving state to resume.
Usage: python3 tstar.py run N T [resume.npz]   — log every 0.025; saves records-ready log lines and N_state.npz at the end
       python3 tstar.py fit log1 log2 ...      — the rule-bound T* analysis (see records/calls-v0p11.md)
       python3 tstar.py                        — gate check: the fit on a known power law and a known exponential"""
import numpy as np, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
def lib():
    g = {'__file__': os.path.join(HERE, 'compiled.py'), '__name__': 'lib'}; sv = sys.argv; sys.argv = ['x', '__lib__']
    s = open(g['__file__']).read(); exec(s[:s.index("if len(sys.argv) > 1 and sys.argv[1] == 'sheet':")], g); sys.argv = sv; return g

def fit_power(t, d):
    """δ = A (T − t)^β: scan T, least squares in log δ; returns (sse, T, β)"""
    best = (1e99, None, None)
    for T in np.linspace(t.max()+1e-3, t.max()+2.0, 4000):
        X = np.vstack([np.ones_like(t), np.log(T-t)]).T; c, *_ = np.linalg.lstsq(X, np.log(d), rcond=None)
        sse = ((X @ c - np.log(d))**2).sum()
        if sse < best[0]: best = (sse, T, c[1])
    return best
def fit_exp(t, d):
    X = np.vstack([np.ones_like(t), t]).T; c, *_ = np.linalg.lstsq(X, np.log(d), rcond=None); return ((X @ c - np.log(d))**2).sum(), -c[1]
def verdict(t, d, label):
    sp, T, b = fit_power(t, d); se, lam = fit_exp(t, d)
    drops = [fit_power(np.delete(t, k), np.delete(d, k))[1] for k in range(len(t))]; spread = max(drops)-min(drops)
    at_edge = T > t.max()+1.9
    print(f"  {label}: {len(t)} points t {t.min():.3f}-{t.max():.3f} | power law sse {sp:.2e} T*={T:.3f} β={b:.2f}{' (T* at the scan edge: no finite T* preferred)' if at_edge else ''}"
          f" | exponential sse {se:.2e} λ={lam:.2f} | T* spread dropping one point {spread:.3f}")
    return sp, se, T, spread, at_edge

if len(sys.argv) > 1 and sys.argv[1] == 'run':
    g = lib(); N, T = int(sys.argv[2]), float(sys.argv[3]); c = g['ccrowded'](N, g['build']())
    if len(sys.argv) > 4: z = np.load(sys.argv[4]); G, E, t = z['G'], z['E'], float(z['t'])
    else: (G, E), t = c.blob(), 0.0
    e0, t0 = c.energy(G, E), c.total(G); hmin = min(np.diff(c.r).min(), np.diff(c.z).min())
    n_sub = max(1, int(math.ceil(0.025/(0.1*hmin)))); dt = 0.025/n_sub; w0 = time.time()
    print(f"static crowded N={N} C kernels, from t={t:.3f}, dt={dt:.2e}", flush=True)
    while t < T-1e-9:
        for _ in range(n_sub): G, E = g['step'](c, G, E, dt)
        t += 0.025
        if t >= 0.299:
            sh = g['sheet'](c, E); pk = np.abs(E).max()
            print(f"  t={t:.3f} thick {sh['thick']:.6f} long {sh['length']:.4f} cells {sh['cells']:5.1f} at r={sh['r']:.3f} z={sh['z']:.3f} peak {pk:8.2f} energy {c.energy(G,E)/e0:.9f} | {time.time()-w0:.0f}s", flush=True)
        np.savez(f"/tmp/tstar_N{N}_state.npz", G=G, E=E, t=t)
    sys.exit(0)

if len(sys.argv) > 1 and sys.argv[1] == 'fit':
    import re
    for f in sys.argv[2:]:
        rows = [(float(a), float(b), float(c_)) for a, b, c_ in re.findall(r't=([\d.]+) thick ([\d.]+) .*?cells\s+([\d.]+)', open(f).read())]
        t = np.array([r[0] for r in rows if r[0] >= 0.35-1e-9]); d = np.array([r[1] for r in rows if r[0] >= 0.35-1e-9])
        verdict(t, d, os.path.basename(f))
    sys.exit(0)

# gate: the fit must find a planted T* in a true power law and must NOT find one in a true exponential
ok = True; t = np.arange(0.35, 0.551, 0.025)
sp, se, T, spread, edge = verdict(t, 0.01*(0.70-t)**1.5/(0.35**1.5), 'known power law, T* = 0.70, β = 1.5')
ok &= abs(T-0.70) < 0.01 and sp < se/2 and spread < 0.02
sp, se, T, spread, edge = verdict(t, 0.01*np.exp(-6*(t-0.35)), 'KNOWN-BAD exponential (no T*)')
ok &= edge or spread > 0.05 or not (sp < se/2)
print("TSTAR TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
