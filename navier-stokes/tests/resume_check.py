"""v0+16 gate: moving a state onto a finer gentle grid (as resume_fine.py does). A synthetic thin sheet (no snapshot
needed) on gentle 384 moved to 512: the sloped remap keeps the total to roundoff and the width to 1%; the known-bad
point copy must break the total."""
import numpy as np, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
w = {'__file__': os.path.join(HERE, 'sheet_fwhm.py'), '__name__': 'lib3'}; _sv = sys.argv; sys.argv = ['x']
_s = open(w['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], w); sys.argv = _sv
f, ip = w['f'], w['g']['g']; lib = f['g']['build'](); co = f['focused'](384, lib); cn = f['focused'](512, lib)
R, Z = np.meshgrid(co.r, co.z, indexing='ij'); a = 0.0045
E = -150/np.cosh((Z-0.685)/a)**2*np.exp(-((R-0.72)/0.06)**2); G = 0.3*np.exp(-((R-0.6)/0.15)**2-((Z-0.5)/0.2)**2)*R**2; co.bc(G, E)
w0 = w['fwhm'](co, E)[0]; ok = True
for mode in ('plm', 'copy'):
    Gn, En = ip['regrid'](co, cn, G, E, mode=mode); dT = abs(cn.total(Gn)-co.total(G))/abs(co.total(G)); wd = w['fwhm'](cn, En)[0]
    print(f"{'1' if mode == 'plm' else '2 known-bad,'} {mode} 384 -> 512: total off by {dT:.1e}, width {w0:.6f} -> {wd:.6f} ({abs(wd-w0)/w0*100:.2f}%)")
    ok &= (dT < 1e-12 and abs(wd-w0)/w0 < 0.01) if mode == 'plm' else dT > 1e-8
print("RESUME TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
