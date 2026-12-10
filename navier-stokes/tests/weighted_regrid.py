"""v0+10: a regrid weighted by the swirl energy. Usage: python3 weighted_regrid.py (gate) | moving N T
Swirl energy E_s = Σ m²/μ, m = Γ r W (amount), μ = r³ W (the energy's weight), separable: μ = a_i b_j with
a = r³ R′ h, b = Z′ h. The plan moves each old cell's amount by overlap of CUMULATIVE a (radius) and b (height):
every old cell sends out all it held (total exact), and new cell j receives κ·μ_new,j, κ = Σμ_old/Σμ_new.
Cauchy-Schwarz: E_s,new ≤ κ·E_s,old, exactly."""
import numpy as np, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); _g = {'__file__': os.path.join(HERE, 'inside_peak.py'), '__name__': 'lib'}
_sv = sys.argv; sys.argv = ['x']; _s = open(_g['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1:\n    go(")], _g); sys.argv = _sv
crowded, regrid, sheet, measure, step, overlap = _g['crowded'], _g['regrid'], _g['sheet'], _g['measure'], _g['step'], _g['overlap']
def plan(wo, wn):                                # 1D plan by cumulative weight; columns add to 1
    co = np.concatenate([[0], np.cumsum(wo)])/wo.sum(); cn = np.concatenate([[0], np.cumsum(wn)])/wn.sum(); return overlap(co, cn)
def weights(c):
    h = c.h; I = c.I; return c.r[1:c.N]**3*c.Rp[1:c.N]*h, c.Zp[1:c.N]*h, c.Rp[1:c.N]*h
def wregrid(co, cn, G, E):
    I = co.I; ao, bo, ro = weights(co); an, bn, rn = weights(cn)
    Gn = np.zeros((cn.N+1, cn.N+1)); En = np.zeros_like(Gn)
    m = G[I, I]*co.R[I]*co.W[I, I]; Gn[cn.I, cn.I] = (plan(ao, an) @ m @ plan(bo, bn).T)/(cn.R[cn.I]*cn.W[cn.I, cn.I])
    mE = E[I, I]*co.W[I, I]; En[cn.I, cn.I] = (plan(ro, rn) @ mE @ plan(bo, bn).T)/cn.W[cn.I, cn.I]    # η: by area, no promise
    cn.bc(Gn, En); kappa = (ao.sum()*bo.sum())/(an.sum()*bn.sum()); return Gn, En, kappa
def Es(c, G): I = c.I; return (G[I, I]**2/c.R[I]*c.W[I, I]).sum()

if len(sys.argv) > 1 and sys.argv[1] == 'moving':
    N, T = int(sys.argv[2]), float(sys.argv[3]); c = crowded(N); G, E = c.blob(); e0, t0 = c.energy(G, E), c.total(G)
    print(f"moving crowded N={N} regrid=swirl-energy-weighted", flush=True)
    for k in range(int(round(T/0.05))):
        hmin = min(np.diff(c.r).min(), np.diff(c.z).min()); n_sub = max(1, int(math.ceil(0.05/(0.1*hmin)))); dt = 0.05/n_sub
        for _ in range(n_sub): G, E = step(c, G, E, dt)
        t = (k+1)*0.05; pk, rr, zz, w, sl = measure(c, E); sh = sheet(c, E)
        line = f"  t={t:.2f} peak {pk:8.2f} width {w:.4f} | sheet thick {sh['thick']:.5f} cells {sh['cells']:5.1f} | energy {c.energy(G,E)/e0:.9f} total {c.total(G)/t0:.12f}"
        if t >= 0.2-1e-9 and t < T-1e-9:
            zc = zz if zz < 0.5 else 1-zz; cn = crowded(N, rc=rr, wr=0.08, Ar=8.0, zc=zc, wz=0.06, Az=6.0)
            es0 = Es(c, G); G, E, kap = wregrid(c, cn, G, E); c = cn; es1 = Es(c, G)
            line += f" | regrid: swirl energy ×{es1/es0:.6f} bound κ = {kap:.6f} {'OK' if es1 <= kap*es0*(1+1e-12) else 'BROKEN'}"
        print(line, flush=True)
    sys.exit(0)

ok = True; rng = np.random.default_rng(10); worst = 0.0; kmax = 0.0; area_broke = 0
for trial in range(30):
    No, Nn = int(rng.integers(24, 64)), int(rng.integers(24, 64))
    co = crowded(No, rc=rng.uniform(.4, .8), wr=rng.uniform(.06, .2), Ar=rng.uniform(0, 8), zc=rng.uniform(.2, .45), wz=rng.uniform(.05, .15), Az=rng.uniform(0, 6))
    cn = crowded(Nn, rc=rng.uniform(.4, .8), wr=rng.uniform(.06, .2), Ar=rng.uniform(0, 8), zc=rng.uniform(.2, .45), wz=rng.uniform(.05, .15), Az=rng.uniform(0, 6))
    G = np.zeros((No+1, No+1)); E = np.zeros_like(G); G[co.I, co.I] = rng.standard_normal((No-1, No-1)); co.bc(G, E)
    Gn, En, kap = wregrid(co, cn, G, E); ratio = Es(cn, Gn)/(kap*Es(co, G)); worst = max(worst, ratio); kmax = max(kmax, abs(kap-1))
    ok &= abs(cn.total(Gn)/co.total(G)-1) < 1e-11
    Ga, _ = regrid(co, cn, G, E); area_broke += Es(cn, Ga) > kap*Es(co, G)*(1+1e-12)
print(f"1 swirl-energy-weighted regrid, 30 random grid pairs: largest E_new/(κ·E_old) = {worst:.12f} (must be ≤ 1)   largest |κ−1| = {kmax:.1e}")
print(f"  total kept on all 30: {bool(ok)}   KNOWN-BAD area-weighted regrid broke the swirl bound on {area_broke}/30 (must be > 0)")
ok &= worst <= 1+1e-12 and area_broke > 0
print("WEIGHTED REGRID TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
