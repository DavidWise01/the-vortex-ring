"""v0+19: what sets the thinning rate. At the trough centre, width^2 ~ A/C (A = eta at the peak, C = its second derivative
across the sheet). d/dt ln(width) = 1/2 (A'/A - C'/C). The solver's d(eta)/dt is carry + push; A' and C' are read from
each term separately. Thinning rate = -d ln(width)/dt = carry share + push share.
Control: the shares must add up to the curvature-width rate measured between snapshots.
Usage: python3 budget.py DIR     (snapshot folder)
       python3 budget.py          gate: a planted Gaussian trough with a planted d(eta)/dt that narrows it at a known
                                  rate reads that rate (2%); a planted d(eta)/dt that only scales the depth reads 0"""
import numpy as np, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
q = {'__file__': os.path.join(HERE, 'squeeze.py'), '__name__': 'lib4'}; _sv = sys.argv; sys.argv = ['x']
_s = open(q['__file__']).read(); exec(_s[:_s.rindex("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], q); sys.argv = _sv
f, B = q['f'], q['B']
def across(c, F, cr, cz, nv, half, n=401):
    """value, 1st, 2nd, 3rd derivative across the sheet at its centre (quartic fit)"""
    s = np.linspace(-half, half, n); v = B(c, F, np.clip(cr+s*nv[0], 0, 1), np.clip(cz+s*nv[1], 0, 1))
    co = np.polyfit(s/half, v, 4); return co[4], co[3]/half, 2*co[2]/half**2, 6*co[1]/half**3                       # value at centre, second derivative
def shares(c, E, dE_carry, dE_push, cr, cz, nv, wd):
    half = 0.3*wd; A, A1, C, C3 = across(c, E, cr, cz, nv, half)
    out = {}
    for nm, dE in (('carry', dE_carry), ('push', dE_push)):          # follow the moving centre: s* drifts at -dE'/E''
        a, a1, cc, _ = across(c, dE, cr, cz, nv, half); sdot = -a1/C
        out[nm] = -0.5*(a/A - (cc + C3*sdot)/C); out[nm+'_drift'] = -0.5*(-(C3*sdot)/C)
    return out, A, C
def terms(c, G, E):
    I = c.I; ri = c.R[I]; Wi = c.W[I, I]; p = c.psi(E); car = np.zeros_like(E); pu = np.zeros_like(E)
    car[I, I] = -c.J(p, E)*(c.h**2)/(ri*Wi); pu[I, I] = c.K(G)[I, I]/(2*ri*Wi); return car, pu
if len(sys.argv) > 1:
    d = sys.argv[1]; c = None; prev = None
    print("  t      carry   push   total | measured (curvature width, centred) | closes?")
    rows = []
    for fn in sorted(os.listdir(d)):
        z = np.load(os.path.join(d, fn)); t = float(z['t'])
        if t < 0.474: continue
        c = c or f['focused'](int(z['N']), f['g']['build']()); G, E = z['G'], z['E']
        wd, _ = q['w']['fwhm'](c, E); cr, cz, nv, dep, opp = q['locate'](c, E); car, pu = terms(c, G, E)
        sh, A, C = shares(c, E, car, pu, cr, cz, nv, wd); rows.append((t, sh['carry'], sh['push'], math.sqrt(abs(A/C))))
    for k, (t, a, b, w) in enumerate(rows):
        if 0 < k < len(rows)-1: m = -(math.log(rows[k+1][3])-math.log(rows[k-1][3]))/(rows[k+1][0]-rows[k-1][0])
        else: m = float('nan')
        ok = '' if math.isnan(m) else ('yes' if abs((a+b)-m) <= 0.15*abs(m) else 'NO')
        print(f"  t={t:.3f} {a:7.2f} {b:7.2f} {a+b:7.2f} | {m:7.2f} | {ok}", flush=True)
    sys.exit(0)
ok = True; c = f['focused'](512, f['g']['build']()); R, Z = np.meshgrid(c.r, c.z, indexing='ij'); s0 = 0.004; k = 3.0
E = -100*np.exp(-((Z-0.685)/s0)**2)*np.exp(-((R-0.72)/0.06)**2)
dE_thin = -2*k*E*((Z-0.685)/s0)**2                    # d/dt of exp(-(x/s)^2) when ds/dt = -k s: narrowing at rate k
dE_deep = 2.0*E                                        # only deepens: no change of width
cr, cz, nv = 0.72, 0.685, np.array([0.0, 1.0])
sh, A, C = shares(c, E, dE_thin, dE_deep, cr, cz, nv, 1.665*s0)
print(f"1 planted narrowing at rate {k}: reads {sh['carry']:.3f} ({abs(sh['carry']-k)/k*100:.1f}% off)"); ok &= abs(sh['carry']-k)/k < 0.02
print(f"2 known-bad, a term that only deepens: reads {sh['push']:.2e} (must be ~0)"); ok &= abs(sh['push']) < 1e-6*k
print("BUDGET TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
