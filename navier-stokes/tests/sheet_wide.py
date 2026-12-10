"""v0+14: a wider, end-aware length meter, and focused runs that keep a snapshot every 0.025.
Usage: python3 sheet_wide.py                      — gate: known sheets to 10% (along-extent up to 0.17, beyond the old
                                                     +-0.12 window), a sheet with no end must be flagged, not measured
       python3 sheet_wide.py run N T DTDIV TAG    — gentle focused run, dt / DTDIV, logs old + new meter, snapshots
       python3 sheet_wide.py read SNAPDIR         — re-read saved snapshots with the new meter"""
import numpy as np, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
g = {'__file__': os.path.join(HERE, 'inside_peak.py'), '__name__': 'lib'}; _sv = sys.argv; sys.argv = ['x']
_s = open(g['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1:\n    go(")], g); sys.argv = _sv
def sheet2(c, E, w=0.25, n=4001):
    """old sheet() for position/normal/thickness; length = the CONTIGUOUS half-max run around the steepest point, along
    the tangent, in a +-w window; 'ends' = how many of its two ends were found inside the can and inside the window"""
    old = g['sheet'](c, E); I = c.I
    er = (E[2:, I]-E[:-2, I])/(c.r[2:]-c.r[:-2])[:, None]; ez = (E[I, 2:]-E[I, :-2])/(c.z[2:]-c.z[:-2])[None, :]
    zi = c.z[1:c.N]; A = np.abs(E[I, I]); k = np.unravel_index(A.argmax(), A.shape); lobe = (zi >= 0.5) if zi[k[1]] >= 0.5 else (zi < 0.5)
    gm = np.sqrt(er**2+ez**2)*lobe[None, :]; q = np.unravel_index(gm.argmax(), gm.shape)
    pr, pz = c.r[q[0]+1], c.z[q[1]+1]; nv = np.array([er[q], ez[q]]); nv /= np.linalg.norm(nv); t = np.array([-nv[1], nv[0]])
    s = np.linspace(-w, w, n); rr, zz = pr+s*t[0], pz+s*t[1]; inside = (rr >= 0) & (rr <= 1) & (zz >= 0) & (zz <= 1)
    GM = np.zeros_like(E); GM[I, I] = np.sqrt(er**2+ez**2); along = g['bilinear'](c, GM, np.clip(rr, 0, 1), np.clip(zz, 0, 1))
    m = n//2; half = along[m]/2; lo = m; hi = m
    while lo > 0 and along[lo-1] >= half and inside[lo-1]: lo -= 1
    while hi < n-1 and along[hi+1] >= half and inside[hi+1]: hi += 1
    ends = int(lo > 0 and inside[lo-1]) + int(hi < n-1 and inside[hi+1])
    return dict(old, length2=s[hi]-s[lo], ends=ends)
def fmt(t, sh, pk, en):
    return (f"  t={t:.3f} thick {sh['thick']:.6f} long {sh['length']:.4f} cells {sh['cells']:5.1f} at r={sh['r']:.3f} z={sh['z']:.3f} "
            f"peak {pk:8.2f} energy {en:.9f} | long2 {sh['length2']:.4f} ends {sh['ends']}")
if len(sys.argv) > 1 and sys.argv[1] == 'run':
    f = {'__file__': os.path.join(HERE, 'focused.py'), '__name__': 'lib'}; sys.argv = ['x', '__lib__']
    fs = open(f['__file__']).read(); exec(fs[:fs.index("if len(sys.argv) > 1 and sys.argv[1] == 'run':")], f); sys.argv = _sv
    N, T, div, tag = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    cg = f['g']; c = f['focused'](N, cg['build']()); G, E = c.blob(); e0 = c.energy(G, E); t = 0.0
    hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); n_sub = div*max(1, int(math.ceil(0.025/(0.1*hmin)))); dt = 0.025/n_sub; w0 = time.time()
    snap = f"/home/claude/states/snap_{tag}"; os.makedirs(snap, exist_ok=True)
    hr, hz = f['spacing_at'](c, 0.70, 0.33); print(f"gentle focused N={N} dt/{div}, cells at the sheet {hr:.5f} x {hz:.5f}, dt={dt:.2e}", flush=True)
    while t < T-1e-9:
        for _ in range(n_sub): G, E = cg['step'](c, G, E, dt)
        t += 0.025
        if t >= 0.299:
            np.savez(f"{snap}/t{t:.3f}.npz", G=G, E=E, t=t, N=N)
            print(fmt(t, sheet2(c, E), np.abs(E).max(), c.energy(G, E)/e0) + f" | {time.time()-w0:.0f}s", flush=True)
    sys.exit(0)
def fine_thick(c, E, sh, w=0.03, n=12001):
    """thickness re-read on a 5e-6 step (the old meter steps 1e-4, ~4% of a 0.0025 sheet): same normal, same 10-90% rule"""
    I = c.I; er = (E[2:, I]-E[:-2, I])/(c.r[2:]-c.r[:-2])[:, None]; ez = (E[I, 2:]-E[I, :-2])/(c.z[2:]-c.z[:-2])[None, :]
    zi = c.z[1:c.N]; A = np.abs(E[I, I]); k = np.unravel_index(A.argmax(), A.shape); lobe = (zi >= 0.5) if zi[k[1]] >= 0.5 else (zi < 0.5)
    gm = np.sqrt(er**2+ez**2)*lobe[None, :]; q = np.unravel_index(gm.argmax(), gm.shape)
    pr, pz = c.r[q[0]+1], c.z[q[1]+1]; nv = np.array([er[q], ez[q]]); nv /= np.linalg.norm(nv)
    s = np.linspace(-w, w, n); prof = g['bilinear'](c, E, np.clip(pr+s*nv[0], 0, 1), np.clip(pz+s*nv[1], 0, 1))
    d = np.gradient(prof, s); j0 = np.abs(d).argmax(); sg = np.sign(d[j0]); jl = jr = j0
    while jl > 0 and np.sign(d[jl-1]) == sg: jl -= 1
    while jr < n-1 and np.sign(d[jr+1]) == sg: jr += 1
    lo, hi = sorted((prof[jl], prof[jr])); jump = hi-lo; seg = np.abs(prof[jl:jr+1]-lo)
    ins = np.where((seg >= 0.1*jump) & (seg <= 0.9*jump))[0]
    return s[jl+ins.max()]-s[jl+ins.min()] if len(ins) > 1 else float('nan')
if len(sys.argv) > 1 and sys.argv[1] == 'read':
    f = {'__file__': os.path.join(HERE, 'focused.py'), '__name__': 'lib'}; sys.argv = ['x', '__lib__']
    fs = open(f['__file__']).read(); exec(fs[:fs.index("if len(sys.argv) > 1 and sys.argv[1] == 'run':")], f); sys.argv = _sv
    d = sys.argv[2]; c = None
    for fn in sorted(os.listdir(d)):
        z = np.load(os.path.join(d, fn)); N = int(z['N'])
        if c is None: c = f['focused'](N, f['g']['build']())
        sh = sheet2(c, z['E']); print(f"  t={float(z['t']):.3f} thick {sh['thick']:.6f} fine {fine_thick(c, z['E'], sh):.6f} long2 {sh['length2']:.4f} ends {sh['ends']} peak {np.abs(z['E']).max():8.2f}", flush=True)
    sys.exit(0)
ok = True; c = g['crowded'](256); RR, ZZ = np.meshgrid(c.r, c.z, indexing='ij')
for sig in (0.025, 0.06, 0.10):
    E = np.tanh((RR-0.6)/0.006)*np.exp(-((ZZ-0.45)/sig)**2)*(RR > 0.3); sh = sheet2(c, E); ex = 2*sig*math.sqrt(math.log(2))
    err = abs(sh['length2']-ex)/ex; print(f"1 known sheet, along-extent {ex:.3f}: new meter {sh['length2']:.4f} ({err*100:.1f}% off, ends found {sh['ends']}) | old meter {sh['length']:.4f}")
    ok &= err < 0.10 and sh['ends'] == 2
f = {'__file__': os.path.join(HERE, 'focused.py'), '__name__': 'lib'}; sys.argv = ['x', '__lib__']
fs = open(f['__file__']).read(); exec(fs[:fs.index("if len(sys.argv) > 1 and sys.argv[1] == 'run':")], f); sys.argv = _sv
cf = f['focused'](512, f['g']['build']()); R5, Z5 = np.meshgrid(cf.r, cf.z, indexing='ij')
for a in (0.0011, 0.0023):            # thin sheets ON the gentle 512 grid, at the sheet's address: both reads within 3%
    E = np.tanh((R5-0.70)/a)*np.exp(-((Z5-0.33)/0.05)**2)*(R5 > 0.4); sh = sheet2(cf, E); ft = fine_thick(cf, E, sh); ex = 2*math.atanh(0.8)*a
    print(f"3 known thin sheet, 10-90% width {ex:.6f}: fine {ft:.6f} ({abs(ft-ex)/ex*100:.1f}% off) | old {sh['thick']:.6f} ({abs(sh['thick']-ex)/ex*100:.1f}% off)"); ok &= abs(ft-ex)/ex < 0.03 and abs(sh["thick"]-ex)/ex < 0.03
E = np.tanh((RR-0.6)/0.006)*(RR > 0.3)*(1+0.01*np.cos(3*ZZ)); sh = sheet2(c, E)
print(f"2 known-bad, a sheet with no end: new meter {sh['length2']:.4f}, ends found {sh['ends']} (must be < 2: flagged, not a length)"); ok &= sh['ends'] < 2
E = np.tanh((RR-0.6)/0.006)*(np.exp(-((ZZ-0.45)/0.02)**2)+0.8*np.exp(-((ZZ-0.53)/0.015)**2))*(RR > 0.3); sh = sheet2(c, E); ex = 2*0.02*math.sqrt(math.log(2))
print(f"4 known-bad for the OLD meter, two strips in a row: new {sh['length2']:.4f} (one strip {ex:.4f}, {abs(sh['length2']-ex)/ex*100:.1f}% off) | old {sh['length']:.4f} (must read the pair, > 1.5x)")
ok &= abs(sh['length2']-ex)/ex < 0.10 and sh['length'] > 1.5*ex
print("WIDE SHEET TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
