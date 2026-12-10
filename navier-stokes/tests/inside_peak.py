"""v0+9: look inside the peak (the sheet), and a grid that moves with it (regrid with exact total).
Usage: python3 inside_peak.py sheet  N T        — crowded grid N, measure the sheet every 0.05 to T
       python3 inside_peak.py moving N T        — grid that re-centres its crowding on the peak every 0.05
       python3 inside_peak.py                   — gate checks"""
import numpy as np, sys, math, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sharpening.py')).read()
_sv = sys.argv; sys.argv = ['x', '__lib__']
exec(_s[:_s.index("if len(sys.argv) > 1:")])                               # Can, MCan, stretch, measure (v0+8, unchanged)
sys.argv = _sv

def crowded(N, rc=0.70, wr=0.15, Ar=4.0, zc=1/3, wz=0.10, Az=3.0):
    return MCan(N, rb=((rc, wr),), Ar=Ar, zb=((zc, wz), (1-zc, wz)), Az=Az)

def bilinear(c, F, r, z):
    fi = np.interp(r, c.r, np.arange(c.N+1)); fj = np.interp(z, c.z, np.arange(c.N+1))
    i0 = np.clip(np.floor(fi).astype(int), 0, c.N-1); j0 = np.clip(np.floor(fj).astype(int), 0, c.N-1); a = fi-i0; b = fj-j0
    return (1-a)*(1-b)*F[i0, j0] + a*(1-b)*F[i0+1, j0] + (1-a)*b*F[i0, j0+1] + a*b*F[i0+1, j0+1]

def sheet(c, E):
    """the steepest spot in the peak's lobe: its thickness across, its length along, cells across it"""
    I = c.I; A = np.abs(E[I, I]); k = np.unravel_index(A.argmax(), A.shape); zi = c.z[1:c.N]
    lobe = (zi >= 0.5) if zi[k[1]] >= 0.5 else (zi < 0.5)
    er = (E[2:, I]-E[:-2, I])/(c.r[2:]-c.r[:-2])[:, None]; ez = (E[I, 2:]-E[I, :-2])/(c.z[2:]-c.z[:-2])[None, :]
    gm = np.sqrt(er**2+ez**2)*lobe[None, :]; q = np.unravel_index(gm.argmax(), gm.shape)
    pr, pz = c.r[q[0]+1], c.z[q[1]+1]; n = np.array([er[q], ez[q]]); n /= np.linalg.norm(n); t = np.array([-n[1], n[0]])
    s = np.linspace(-0.12, 0.12, 2401)
    rr = np.clip(pr+s*n[0], 0, 1); zz = np.clip(pz+s*n[1], 0, 1); prof = bilinear(c, E, rr, zz)
    d = np.gradient(prof, s); j0 = np.abs(d).argmax(); sg = np.sign(d[j0])
    jl = j0; jr = j0                                                       # walk out while the slope keeps its sign
    while jl > 0 and np.sign(d[jl-1]) == sg: jl -= 1
    while jr < len(s)-1 and np.sign(d[jr+1]) == sg: jr += 1
    lo, hi = sorted((prof[jl], prof[jr])); jump = hi-lo
    inside = np.where((np.abs(prof[jl:jr+1]-lo) >= 0.1*jump) & (np.abs(prof[jl:jr+1]-lo) <= 0.9*jump))[0]
    thick = s[jl+inside.max()]-s[jl+inside.min()] if len(inside) > 1 else float('nan')
    # length along: how far the slope stays above half its peak, along the sheet
    GM = np.zeros_like(E); GM[I, I] = np.sqrt(er**2+ez**2)
    along = bilinear(c, GM, np.clip(pr+s*t[0], 0, 1), np.clip(pz+s*t[1], 0, 1)); keep = np.where(along >= along[1200]/2)[0]
    length = s[keep.max()]-s[keep.min()] if len(keep) > 1 else float('nan')
    hloc = min(np.diff(c.r)[min(q[0], c.N-1)], np.diff(c.z)[min(q[1], c.N-1)])
    return dict(r=pr, z=pz, thick=thick, length=length, cells=thick/hloc, jump=jump)

def edges(x):                                     # each interior node's cell; the end cells reach the walls (span is [0, 1])
    N = len(x)-1; h = (x[:-1]+x[1:])/2; e = h[0:N].copy(); e[0] = 0.0; return np.append(e[:N-1], 1.0)
def overlap(eo, en):                              # M[j, i] = part of old cell i that falls in new cell j (columns add to 1)
    M = np.zeros((len(en)-1, len(eo)-1))
    for i in range(len(eo)-1):
        for j in range(len(en)-1):
            ov = min(eo[i+1], en[j+1]) - max(eo[i], en[j])
            if ov > 0: M[j, i] = ov/(eo[i+1]-eo[i])
    return M
def remap1d_plm(eo, en, m):
    """second-order overlap remap along axis 0: each old cell holds a sloped line (minmod-limited, flat at the ends);
    the slope integrates to 0 over its own cell, so every old cell still sends out exactly what it held"""
    L = np.diff(eo)[:, None]; xc = ((eo[:-1]+eo[1:])/2)[:, None]; rho = m/L
    sl = np.zeros_like(rho); dl = (rho[1:-1]-rho[:-2])/(xc[1:-1]-xc[:-2]); dr = (rho[2:]-rho[1:-1])/(xc[2:]-xc[1:-1])
    sl[1:-1] = np.where(dl*dr > 0, np.sign(dl)*np.minimum(np.abs(dl), np.abs(dr)), 0.0)
    out = np.zeros((len(en)-1, m.shape[1]))
    for i in range(len(eo)-1):
        js = np.where((en[1:] > eo[i]) & (en[:-1] < eo[i+1]))[0]
        for j in js:
            a_, b_ = max(eo[i], en[j]), min(eo[i+1], en[j+1])
            out[j] += rho[i]*(b_-a_) + sl[i]*((b_**2-a_**2)/2 - xc[i, 0]*(b_-a_))
    return out
def regrid(co, cn, G, E, mode='overlap'):
    I = co.I; Gn = np.zeros((cn.N+1, cn.N+1)); En = np.zeros_like(Gn)
    if mode == 'plm':                             # v0+9 second attempt: sloped, limited
        er, ez, nr, nz = edges(co.r), edges(co.z), edges(cn.r), edges(cn.z)
        mG = G[I, I]*co.R[I]*co.W[I, I]; mE = E[I, I]*co.W[I, I]
        tG = remap1d_plm(er, nr, mG); tG = remap1d_plm(ez, nz, tG.T).T; tE = remap1d_plm(er, nr, mE); tE = remap1d_plm(ez, nz, tE.T).T
        Gn[cn.I, cn.I] = tG/(cn.R[cn.I]*cn.W[cn.I, cn.I]); En[cn.I, cn.I] = tE/cn.W[cn.I, cn.I]
    elif mode == 'overlap':
        Mr = overlap(edges(co.r), edges(cn.r)); Mz = overlap(edges(co.z), edges(cn.z))
        mG = G[I, I]*co.R[I]*co.W[I, I]; mE = E[I, I]*co.W[I, I]
        Gn[cn.I, cn.I] = (Mr @ mG @ Mz.T)/(cn.R[cn.I]*cn.W[cn.I, cn.I]); En[cn.I, cn.I] = (Mr @ mE @ Mz.T)/cn.W[cn.I, cn.I]
    else:                                         # KNOWN-BAD: copy values point by point
        RR, ZZ = np.meshgrid(cn.r[1:cn.N], cn.z[1:cn.N], indexing='ij')
        Gn[cn.I, cn.I] = bilinear(co, G, RR, ZZ); En[cn.I, cn.I] = bilinear(co, E, RR, ZZ)
    cn.bc(Gn, En); return Gn, En

def step(c, G, E, dt):
    k1 = c.rhs(G, E); a = (G+dt/2*k1[0], E+dt/2*k1[1]); c.bc(*a); k2 = c.rhs(*a); b = (G+dt/2*k2[0], E+dt/2*k2[1]); c.bc(*b)
    k3 = c.rhs(*b); cc = (G+dt*k3[0], E+dt*k3[1]); c.bc(*cc); k4 = c.rhs(*cc)
    G = G+dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); E = E+dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); c.bc(G, E); return G, E

REMAP = os.environ.get('REMAP', 'overlap')
def go(kind, N, T):
    c = crowded(N); G, E = c.blob(); e0, t0 = c.energy(G, E), c.total(G); t = 0.0; tag = 'moving' if kind == 'moving' else 'static'
    print(f"{tag} crowded N={N} regrid={REMAP if kind == 'moving' else '-'}", flush=True)
    for k in range(int(round(T/0.05))):
        hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); n_sub = max(1, int(math.ceil(0.05/(0.1*hmin)))); dt = 0.05/n_sub
        for _ in range(n_sub): G, E = step(c, G, E, dt)
        t = (k+1)*0.05; pk, rr, zz, w, sl = measure(c, E); sh = sheet(c, E)
        line = (f"  t={t:.2f} peak {pk:8.2f} at r={rr:.3f} z={zz:.3f} width {w:.4f} | sheet thick {sh['thick']:.5f} long {sh['length']:.4f} "
                f"cells {sh['cells']:5.1f} | meter {sl*hmin/pk:.2f} energy {c.energy(G,E)/e0:.9f} total {c.total(G)/t0:.12f}")
        if kind == 'moving' and t >= 0.2 - 1e-9 and t < T - 1e-9:
            zc = zz if zz < 0.5 else 1-zz
            cn = crowded(N, rc=rr, wr=0.08, Ar=8.0, zc=zc, wz=0.06, Az=6.0); eb = cn and c.energy(G, E); tb = c.total(G)
            G, E = regrid(c, cn, G, E, mode=REMAP); c = cn; line += f" | regrid: energy ×{c.energy(G,E)/eb:.6f} total ×{c.total(G)/tb:.14f}"
        print(line, flush=True)

if len(sys.argv) > 1:
    go(sys.argv[1], int(sys.argv[2]), float(sys.argv[3])); sys.exit(0)

# ---------------- gate checks ----------------
ok = True; rng = np.random.default_rng(9)
co = crowded(48); cn = crowded(64, rc=0.62, wr=0.08, Ar=8.0, zc=0.36, wz=0.06, Az=6.0)
G = np.zeros((49, 49)); E = np.zeros((49, 49)); G[co.I, co.I] = rng.random((47, 47)); E[co.I, co.I] = rng.standard_normal((47, 47)); co.bc(G, E)
Gn, En = regrid(co, cn, G, E); Gb, Eb = regrid(co, cn, G, E, mode='points')
d1 = abs(cn.total(Gn)/co.total(G)-1); d2 = abs(cn.total(Gb)/co.total(G)-1)
print(f"1 overlap regrid 48 → 64 (different crowding): total changed by {d1:.1e} (must be < 1e-12)   KNOWN-BAD point copy: {d2:.1e} (must be > 1e-4)")
ok &= d1 < 1e-12 and d2 > 1e-4
c = crowded(64); M = overlap(edges(c.r), edges(crowded(96, rc=0.6, wr=0.08, Ar=8.0).r))
print(f"  every old cell sends out exactly what it held: column sums within {np.abs(M.sum(0)-1).max():.1e} of 1")
ok &= np.abs(M.sum(0)-1).max() < 1e-12
# sheet tool on a known sheet: η = tanh(distance across / δ) inside a long band; 10-90 thickness of tanh = 2·atanh(0.8)·δ
c = crowded(128); delta = 0.01; RR, ZZ = np.meshgrid(c.r, c.z, indexing='ij'); Ek = np.tanh((RR-0.6)/delta)*np.exp(-((ZZ-0.33)/0.15)**2)*(RR > 0.3)
sh = sheet(c, Ek); ex = 2*math.atanh(0.8)*delta
print(f"2 measuring a known sheet (δ = {delta}): thickness {sh['thick']:.5f} (exact {ex:.5f})   length {sh['length']:.3f} (wider than thick)")
ok &= abs(sh['thick']-ex)/ex < 0.05 and sh['length'] > 5*sh['thick']
Gp, Ep = regrid(co, cn, G, E, mode='plm'); d3 = abs(cn.total(Gp)/co.total(G)-1)
x = np.sin(np.linspace(0, 6, 47))[:, None]*np.ones((1, 3)); eo_, en_ = edges(co.r), edges(cn.r); L_ = np.diff(eo_)[:, None]
y = remap1d_plm(eo_, en_, x*L_)/np.diff(en_)[:, None]
print(f"3 sloped regrid: total changed by {d3:.1e} (must be < 1e-12); 1D no new peak: max {y.max():.6f} ≤ {x.max():.6f}, min {y.min():.6f} ≥ {x.min():.6f}")
ok &= d3 < 1e-12 and y.max() <= x.max()+1e-12 and y.min() >= x.min()-1e-12
print("INSIDE PEAK TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
