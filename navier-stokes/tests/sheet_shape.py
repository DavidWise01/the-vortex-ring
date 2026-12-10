"""v0+13: the sheet's shape — length along it as well as thickness across it.
Usage: python3 sheet_shape.py                 — gate: the length meter on known sheets of finite length
       python3 sheet_shape.py fit log1 log2 … — length and thickness as time series: shrink rates, aspect"""
import numpy as np, sys, os, math, re
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) > 1 and sys.argv[1] == 'fit':
    for f in sys.argv[2:]:
        rows = [(float(a), float(b), float(c), float(d)) for a, b, c, d in re.findall(r't=([\d.]+) thick ([\d.]+) long ([\d.]+) cells\s+([\d.]+)', open(f).read())]
        T = np.array([r[0] for r in rows]); th = np.array([r[1] for r in rows]); ln = np.array([r[2] for r in rows]); ce = np.array([r[3] for r in rows])
        m = (T >= 0.35-1e-9) & (T <= 0.50+1e-9)
        st = -np.polyfit(T[m], np.log(th[m]), 1)[0]; sl = -np.polyfit(T[m], np.log(ln[m]), 1)[0]
        print(f"  {os.path.basename(f)}: t 0.35-0.50 | thickness shrinks at rate {st:.2f}, length at rate {sl:.2f} (ratio {sl/st:.2f}) | "
              f"aspect length/thickness " + ' '.join(f"{t:.3f}:{l/h:5.1f}" for t, l, h in zip(T[m], ln[m], th[m])))
    sys.exit(0)
g = {'__file__': os.path.join(HERE, 'inside_peak.py'), '__name__': 'lib'}; sv = sys.argv; sys.argv = ['x']
s = open(g['__file__']).read(); exec(s[:s.index("if len(sys.argv) > 1:\n    go(")], g); sys.argv = sv
ok = True; c = g['crowded'](256); RR, ZZ = np.meshgrid(c.r, c.z, indexing='ij')
for sig in (0.025, 0.04, 0.06):
    E = np.tanh((RR-0.6)/0.006)*np.exp(-((ZZ-0.33)/sig)**2)*(RR > 0.3); sh = g['sheet'](c, E); ex = 2*sig*math.sqrt(math.log(2))
    err = abs(sh['length']-ex)/ex; print(f"1 known sheet, along-extent σ = {sig}: length {sh['length']:.4f} (exact {ex:.4f}, error {err*100:.1f}%)"); ok &= err < 0.10
E = np.tanh((RR-0.6)/0.006)*(RR > 0.3); sh = g['sheet'](c, E)          # known-bad: a sheet with NO end must not report a finite length
print(f"2 known-bad, a sheet with no end: length {sh['length']:.4f} (must reach the window or a wall, >= 0.115, and be read as 'no end found')"); ok &= sh['length'] >= 0.115
print("SHEET SHAPE TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
