"""v0+10: the matched crowded-grid stepper with its stencils and tridiagonal solves in C (csrc/kernels.c).
Usage: python3 compiled.py                 — gate checks (builds the C, compares with the Python stepper)
       python3 compiled.py sheet N T       — static crowded grid N, the sheet every 0.05 to T, C kernels"""
import numpy as np, sys, os, ctypes, subprocess, time, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
__file__inside = os.path.join(HERE, 'inside_peak.py')
_g = {'__file__': __file__inside, '__name__': 'lib'}; _sv = sys.argv; sys.argv = ['x']
_s = open(__file__inside).read(); exec(_s[:_s.index("if len(sys.argv) > 1:\n    go(")], _g); sys.argv = _sv
MCan, crowded, sheet, measure, step = _g['MCan'], _g['crowded'], _g['sheet'], _g['measure'], _g['step']

def build(bad=False):
    out = f"/tmp/libns{'_bad' if bad else ''}_{os.getpid()}.so"
    subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC'] + (['-DBADSIGN'] if bad else []) +
                   ['-o', out, os.path.join(ROOT, 'csrc', 'kernels.c')], check=True)
    lib = ctypes.CDLL(out); P = ctypes.POINTER(ctypes.c_double)
    for f in ('arakawa', 'divflux'): getattr(lib, f).argtypes = [P, P, P, ctypes.c_int]
    lib.mirror.argtypes = [P, P, P, ctypes.c_int]; lib.thomas.argtypes = [P, P, P, ctypes.c_int]
    return lib
ptr = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double))

class CCan(MCan):
    lib = None
    def J(s, p, f):
        out = np.empty((s.n, s.n)); s.lib.arakawa(ptr(np.ascontiguousarray(p)), ptr(np.ascontiguousarray(f)), ptr(out), s.N)
        return out/(12*s.h*s.h)
    def divflux(s, p, G):
        out = np.empty((s.n, s.n)); s.lib.divflux(ptr(np.ascontiguousarray(p)), ptr(np.ascontiguousarray(G)), ptr(out), s.N); return out
    def K(s, G):
        out = np.empty_like(G); s.lib.mirror(ptr(np.ascontiguousarray(G)), ptr(np.ascontiguousarray(s.r)), ptr(out), s.N); return out
    def solve(s, f):
        n = s.n; b = np.ascontiguousarray(f @ s.V); d = np.ascontiguousarray(s.Tr_d[:, None] + s.mu[None, :]*s.a[:, None])
        o = np.ascontiguousarray(np.append(s.Tr_o, 0.0)); s.lib.thomas(ptr(d), ptr(o), ptr(b), n); return b @ s.V.T

def ccrowded(N, lib, **kw):
    c = crowded(N, **kw); c.__class__ = CCan; c.lib = lib; return c

if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
    N, T = int(sys.argv[2]), float(sys.argv[3]); c = ccrowded(N, build()); G, E = c.blob(); e0, t0 = c.energy(G, E), c.total(G)
    hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); n_sub = max(1, int(math.ceil(0.05/(0.1*hmin)))); dt = 0.05/n_sub
    print(f"static crowded N={N} (C kernels) smallest cell {hmin:.5f} dt {dt:.2e}", flush=True); t0w = time.time()
    for k in range(int(round(T/0.05))):
        for _ in range(n_sub): G, E = step(c, G, E, dt)
        pk, rr, zz, w, sl = measure(c, E); sh = sheet(c, E)
        print(f"  t={(k+1)*0.05:.2f} peak {pk:8.2f} at r={rr:.3f} z={zz:.3f} width {w:.4f} | sheet thick {sh['thick']:.5f} long {sh['length']:.4f} "
              f"cells {sh['cells']:5.1f} at r={sh['r']:.3f} | energy {c.energy(G,E)/e0:.9f} total {c.total(G)/t0:.12f} | {time.time()-t0w:.0f}s", flush=True)
    sys.exit(0)

# ---------------- gate checks ----------------
ok = True; lib = build(); bad = build(bad=True)
for N in (32, 48):
    py = crowded(N); cc = ccrowded(N, lib); G1, E1 = py.blob(); G2, E2 = cc.blob()
    for _ in range(20): G1, E1 = step(py, G1, E1, 2e-4); G2, E2 = step(cc, G2, E2, 2e-4)
    d = max(np.abs(G1-G2).max()/np.abs(G1).max(), np.abs(E1-E2).max()/np.abs(E1).max())
    print(f"1 C kernels vs Python stepper, N={N}, 20 RK4 steps: largest relative difference {d:.1e} (must be < 1e-12)"); ok &= d < 1e-12
cb = ccrowded(32, bad); G3, E3 = cb.blob(); py = crowded(32); G1, E1 = py.blob()
for _ in range(20): G1, E1 = step(py, G1, E1, 2e-4); G3, E3 = step(cb, G3, E3, 2e-4)
db = np.abs(E1-E3).max()/np.abs(E1).max(); print(f"2 KNOWN-BAD C build (one sign flipped): difference {db:.1e} (must be > 1e-6)"); ok &= db > 1e-6
# 3. timing at N = 192 (reported, not gated)
py = crowded(192); cc = ccrowded(192, lib); G, E = py.blob()
def tm(c, n=8):
    t = time.time()
    for _ in range(n): c.rhs(G, E)
    return (time.time()-t)/n*1000
print(f"3 one right-hand side at N = 192: Python {tm(py):.1f} ms, C kernels {tm(cc):.1f} ms")
print("COMPILED TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
