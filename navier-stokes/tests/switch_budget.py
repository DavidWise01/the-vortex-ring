"""v0+19: what sets the thinning rate, by switching terms off for a short stretch (the direct test, replacing the
curvature budget in budget.py, whose width read was too jittery to differentiate — see graveyard).
From a snapshot, step n small steps three ways: full solver; push off (carrying only); carrying of eta off (push only,
Gamma still carried). Rate = -d ln(half-depth width)/dt over the stretch. Shares: carry = full - push-only-off... both
single-term rates are reported, and whether they add up to the full rate (they need not: the terms interact).
Usage: python3 switch_budget.py DIR T1 T2 ...  (snapshot times)
       python3 switch_budget.py               gate: on a planted trough with no swirl (Gamma = 0) the push is exactly 0,
                                              so 'push only' must leave the width unchanged and 'push off' = 'full'"""
import numpy as np, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
q = {'__file__': os.path.join(HERE, 'squeeze.py'), '__name__': 'lib4'}; _sv = sys.argv; sys.argv = ['x']
_s = open(q['__file__']).read(); exec(_s[:_s.rindex("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], q); sys.argv = _sv
f = q['f']; step = f['g']['step']
def rhs_parts(c, G, E):
    I = c.I; ri = c.R[I]; Wi = c.W[I, I]; p = c.psi(E); dG = np.zeros_like(G); car = np.zeros_like(E); pu = np.zeros_like(E)
    dG[I, I] = -c.divflux(p, G)/(ri*Wi); car[I, I] = -c.J(p, E)*(c.h**2)/(ri*Wi); pu[I, I] = c.K(G)[I, I]/(2*ri*Wi)
    return dG, car, pu
def run(c, G, E, n, dt, mode):
    orig = c.rhs
    def r(G, E):
        dG, car, pu = rhs_parts(c, G, E)
        return dG, (car+pu if mode == 'full' else car if mode == 'push off' else pu)
    c.rhs = r
    try:
        for _ in range(n): G, E = step(c, G, E, dt)
    finally: c.rhs = orig
    return G, E
def rates(c, G, E, n=40):
    hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); dt = 0.1*hmin; w0 = q['w']['fwhm'](c, E)[0]; out = {}
    for mode in ('full', 'push off', 'carry off'):
        G1, E1 = run(c, G.copy(), E.copy(), n, dt, mode); out[mode] = -math.log(q['w']['fwhm'](c, E1)[0]/w0)/(n*dt)
    return out, n*dt
if len(sys.argv) > 1:
    d = sys.argv[1]; c = None
    for t in sys.argv[2:]:
        z = np.load(os.path.join(d, f"t{float(t):.3f}.npz")); c = c or f['focused'](int(z['N']), f['g']['build']())
        r, span = rates(c, z['G'], z['E'])
        print(f"  t={float(t):.3f} thinning rate: full {r['full']:6.2f} | push off (carrying only) {r['push off']:6.2f} | carrying off (push only) {r['carry off']:6.2f} | sum of the two {r['push off']+r['carry off']:6.2f}  [over {span:.5f}]", flush=True)
    sys.exit(0)
ok = True; c = f['focused'](256, f['g']['build']()); R, Z = np.meshgrid(c.r, c.z, indexing='ij')
E = -60/np.cosh((Z-0.6)/0.008)**2*np.exp(-((R-0.6)/0.15)**2)*(R > 0.2); G = np.zeros_like(E); c.bc(G, E)
r, span = rates(c, G, E, n=10)
print(f"1 no swirl (push = 0): full {r['full']:.4f}, push off {r['push off']:.4f}, push only {r['carry off']:.2e}")
ok &= abs(r['full']-r['push off']) < 1e-9 and abs(r['carry off']) < 1e-9
print("SWITCH TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
