"""v0+22: count and track the strips. Strip = local max of |eta| in the lower ring, >= 50% of the sample's peak, >= SEP from
any stronger strip. Width = half-depth width through it along its own Hessian principal axis (as peak_meter).
Usage: python3 strips.py DIR [DIR ...]   (snapshot folders, merged in time order)
       python3 strips.py                  gate: 3 planted strips -> 3; one strip + grid-scale noise -> 1;
                                          two strips closer than SEP -> 1 (the meter's stated limit)"""
import numpy as np, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
pm = {'__file__': os.path.join(HERE, 'peak_meter.py'), '__name__': 'l6'}; _sv = sys.argv; sys.argv = ['x']
_s = open(pm['__file__']).read(); exec(_s[:_s.rindex("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], pm); sys.argv = _sv
f, B = pm['f'], pm['B']; SEP = 0.004

def _maxfilt(A, size):                       # numpy-only (the CI runner has no scipy)
    k = size//2; P = np.pad(A, k, constant_values=-np.inf); out = np.full_like(A, -np.inf)
    for di in range(size):
        for dj in range(size): out = np.maximum(out, P[di:di+A.shape[0], dj:dj+A.shape[1]])
    return out
def _label(M):                               # 4-connected components, numpy + a stack
    lab = np.zeros(M.shape, int); n = 0
    for i0, j0 in np.argwhere(M):
        if lab[i0, j0]: continue
        n += 1; st = [(i0, j0)]; lab[i0, j0] = n
        while st:
            i, j = st.pop()
            for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                if 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and M[a, b] and not lab[a, b]: lab[a, b] = n; st.append((a, b))
    return lab, n
def width_at(c, E, i, j, win=0.03, n=6001):
    sg = np.sign(E[i, j]); r0, z0 = c.r[i], c.z[j]; ii = slice(max(i-3, 1), i+4); jj = slice(max(j-3, 1), j+4)
    R, Z = np.meshgrid(c.r[ii]-r0, c.z[jj]-z0, indexing='ij'); V = sg*E[ii, jj]
    M = np.stack([np.ones(R.size), R.ravel(), Z.ravel(), R.ravel()**2, (R*Z).ravel(), Z.ravel()**2], 1)
    co = np.linalg.lstsq(M, V.ravel(), rcond=None)[0]; ev, evec = np.linalg.eigh(np.array([[2*co[3], co[4]], [co[4], 2*co[5]]])); nv = evec[:, np.argmin(ev)]
    s = np.linspace(-win, win, n); p = sg*B(c, E, np.clip(r0+s*nv[0], 0, 1), np.clip(z0+s*nv[1], 0, 1)); m = n//2; top = p[m]
    lo = m
    while lo > 0 and p[lo] >= top/2: lo -= 1
    hi = m
    while hi < n-1 and p[hi] >= top/2: hi += 1
    return (s[hi]-s[lo]) if 0 < lo and hi < n-1 else float('nan')
def find_maxima(c, E, frac=0.5):   # v0+22 FIRST DRAFT — counts beads along ONE ridge crest; kept for the known-bad, not used
    nz = len(c.z); A = np.abs(E).copy(); A[:, nz//2:] = 0; A[0] = A[-1] = 0; A[:, 0] = 0; top = A.max()
    cand = np.argwhere((A == _maxfilt(A, 5)) & (A >= frac*top)); cand = sorted(cand, key=lambda q: -A[q[0], q[1]]); keep = []
    for i, j in cand:
        if all(math.hypot(c.r[i]-c.r[a], c.z[j]-c.z[b]) >= SEP for a, b in keep): keep.append((i, j))
    return [(c.r[i], c.z[j], A[i, j], width_at(c, E, i, j)) for i, j in keep], top
def find(c, E, frac=0.5):
    """strips = separate connected pieces of {|eta| >= frac * peak} in the lower ring; each reported at its own maximum"""
    nz = len(c.z); A = np.abs(E).copy(); A[:, nz//2:] = 0; A[0] = A[-1] = 0; A[:, 0] = 0; top = A.max()
    lab, n = _label(A >= frac*top); out = []
    for k in range(1, n+1):
        m = np.where(lab == k, A, 0); i, j = np.unravel_index(m.argmax(), m.shape)
        if (lab == k).sum() < 4: continue                                # specks of 1-3 cells are not strips
        out.append((c.r[i], c.z[j], A[i, j], width_at(c, E, i, j)))
    return sorted(out, key=lambda q: -q[2]), top
if len(sys.argv) > 1:
    files = sorted([os.path.join(d, fn) for d in sys.argv[1:] for fn in os.listdir(d)], key=lambda p: float(np.load(p)['t'])); c = None; tracks = []
    for p in files:
        z = np.load(p); t = float(z['t'])
        if t < 0.7249: continue
        c = c or f['focused'](int(z['N']), f['g']['build']()); S, top = find(c, z['E'])
        lab = []
        for (r, zz, a, wd) in S:
            best = None
            for k, tr in enumerate(tracks):
                if tr[-1][0] < t and math.hypot(tr[-1][1]-r, tr[-1][2]-zz) <= 0.006 and (best is None or math.hypot(tr[-1][1]-r, tr[-1][2]-zz) < best[1]): best = (k, math.hypot(tr[-1][1]-r, tr[-1][2]-zz))
            if best is None or any(l == best[0] for l in lab): tracks.append([(t, r, zz, a, wd)]); lab.append(len(tracks)-1)
            else: tracks[best[0]].append((t, r, zz, a, wd)); lab.append(best[0])
        print(f"  t={t:.4f} strips {len(S)} | " + "  ".join(f"#{l}@({r:.4f},{zz:.4f}) {a/top*100:3.0f}% w{wd:.5f}" for l, (r, zz, a, wd) in zip(lab, S)), flush=True)
    print("TRACKS:")
    for k, tr in enumerate(tracks):
        print(f"  #{k}: {tr[0][0]:.4f}-{tr[-1][0]:.4f}, {len(tr)} samples, width {tr[0][4]:.5f} -> {tr[-1][4]:.5f}, depth {tr[0][3]:.0f} -> {tr[-1][3]:.0f}")
    sys.exit(0)
np.seterr(over="ignore"); ok = True; c = f["focused"](512, f['g']['build']()); R, Z = np.meshgrid(c.r, c.z, indexing='ij')
def strip(r0, z0, a, d): return -d/np.cosh((Z-z0)/a)**2*np.exp(-((R-r0)/0.01)**2)
E = strip(0.70, 0.33, 0.002, 100)+strip(0.73, 0.31, 0.002, 80)+strip(0.67, 0.36, 0.002, 60); S, _ = find(c, E)
print(f"1 three planted strips: counted {len(S)}"); ok &= len(S) == 3
rng = np.random.default_rng(1); E2 = strip(0.70, 0.33, 0.003, 100)*(1+0.03*rng.standard_normal(R.shape)); S2, _ = find(c, E2)
print(f"2 known-bad: one strip with grid-scale noise (3%): counted {len(S2)} (must be 1)"); ok &= len(S2) == 1
E3 = strip(0.70, 0.33, 0.0015, 100)+strip(0.70, 0.3325, 0.0015, 95); S3, _ = find(c, E3)
print(f"3 stated limit: two strips 0.0025 apart whose gap stays above half depth count as {len(S3)} — merged by design"); ok &= len(S3) == 1
E4 = -100/np.cosh((Z-0.33+0.5*(R-0.70))/0.002)**2*np.exp(-((R-0.70)/0.04)**8)*(1+0.02*np.cos((R-0.70)/0.002))   # one long ridge, rippled crest
S4, _ = find(c, E4); S4b, _ = find_maxima(c, E4)
print(f"4 known-bad (caught my first draft): one long ridge with a rippled crest: counted {len(S4)} (must be 1); the maxima counter says {len(S4b)}"); ok &= len(S4) == 1 and len(S4b) > 1
print("STRIP TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
