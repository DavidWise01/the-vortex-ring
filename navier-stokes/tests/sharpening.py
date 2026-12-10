"""v0+8: measure the sharpening directly, on uniform and on crowded (mapped) grids.
Usage: python3 sharpening.py uniform N T     — uniform grid (the v0+7 Can, loaded unchanged), log every 0.05
       python3 sharpening.py mapped  N T     — crowded grid: cells crowd where the peak travels
       python3 sharpening.py                 — gate checks
Log: t, peak |η|, its (r, z), width w = sqrt(half-peak area in the peak's lobe), steepest |∇η|, energy, total."""
import numpy as np, sys, math, os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'swirl_matched.py')).read()
exec(_src[_src.index('class Can'):_src.index("if len(sys.argv) > 1 and sys.argv[1] == 'study'")])   # the v0+7 code, unchanged

def stretch(N, bumps, A):
    """nodes x_i = X(i/N) on [0,1], density 1 + A·Σ exp(−((x−c)/w)²); returns x at nodes and half-nodes, and X′"""
    def F(x): return x + A*sum(w*math.sqrt(math.pi)/2*(math.erf((x-c)/w)+math.erf(c/w)) for c, w in bumps)
    F1 = F(1.0); rho = lambda x: 1 + A*sum(math.exp(-((x-c)/w)**2) for c, w in bumps)
    def X(xi):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            m = (lo+hi)/2; lo, hi = (m, hi) if F(m)/F1 < xi else (lo, m)
        return (lo+hi)/2
    full = np.array([X(i/N) for i in range(N+1)]); half = np.array([X((i+0.5)/N) for i in range(N)])
    d_full = np.array([F1/rho(x) for x in full]); d_half = np.array([F1/rho(x) for x in half])
    return full, half, d_full, d_half

class MCan:
    """Crowded can. r = R(ξ), z = Z(ζ), ξ, ζ uniform with step h = 1/N. Everything below is derived in calls-v0p8.md."""
    def __init__(s, N, rb=(), Ar=0.0, zb=(), Az=0.0, drop_Zp=False):
        s.N = N; s.h = h = 1.0/N; s.n = n = N-1; s.I = slice(1, N)
        s.r, rh, s.Rp, Rph = stretch(N, rb, Ar); s.z, zh, s.Zp, Zph = stretch(N, zb, Az)
        s.R = s.r[:, None]; s.W = (s.Rp[:, None]*s.Zp[None, :])*h*h             # area per node (dr dz)
        ri = s.r[1:N]; Zi = s.Zp[1:N]
        cr = 1.0/(rh*Rph)                                                       # radial face weight / Z′_j
        s.cr = cr; s.a = s.Rp[1:N]/ri                                            # height face weight = a_i / Z′_{j+½}
        s.drop_Zp = drop_Zp                                                      # KNOWN-BAD switch (push only)
        # radial tridiagonal Tr (symmetric, positive) on interior nodes 1..N−1
        s.Tr_d = cr[0:N-1] + cr[1:N]; s.Tr_o = -cr[1:N-1]
        # height: Tz with weights 1/Z′_{j+½}; generalised eigenproblem Tz v = μ M v, M = diag(Z′_j)
        cz = 1.0/Zph; Tz = np.diag(cz[0:N-1]+cz[1:N]) - np.diag(cz[1:N-1], 1) - np.diag(cz[1:N-1], -1)
        Mh = np.diag(1/np.sqrt(Zi)); mu, U = np.linalg.eigh(Mh @ Tz @ Mh); s.mu = mu; s.V = Mh @ U   # VᵀMV = I
    def solve(s, f):                                                            # B ψ = f, B = M⊗Tr + a⊗Tz (scaled)
        n = s.n; fh = f @ s.V                                                    # f̂ = Vᵀ f per mode (columns)
        # B ψ = Tr ψ M + a ⊙ (ψ Tz); with ψ = Φ Vᵀ: B ψ = (Tr Φ + a Φ μ) Vᵀ M, so per mode (Tr + μ_k a) φ_k = (f V)_k
        d = s.Tr_d[:, None] + s.mu[None, :]*s.a[:, None]; o = np.repeat(s.Tr_o[:, None], n, 1)
        cp = np.zeros((n, n)); bp = np.zeros((n, n)); cp[0] = o[0]/d[0]; bp[0] = fh[0]/d[0]
        for i in range(1, n):
            m = d[i] - o[i-1]*cp[i-1]; cp[i] = (o[i] if i < n-1 else 0)/m; bp[i] = (fh[i]-o[i-1]*bp[i-1])/m
        x = np.zeros((n, n)); x[-1] = bp[-1]
        for i in range(n-2, -1, -1): x[i] = bp[i] - cp[i]*x[i+1]
        return x @ s.V.T                                                         # ψ = Φ Vᵀ (v0+8 first draft had an extra diag(Z′): wrong)
    def psi(s, eta):
        p = np.zeros((s.N+1, s.N+1)); p[s.I, s.I] = s.solve((s.R[s.I]*eta[s.I, s.I]*s.W[s.I, s.I])); return p
    J = Can.J; fluxes = Can.fluxes; divflux = Can.divflux
    def K(s, G):                                                                # mirror with g = 2Γ/r² (metric-free)
        h = s.h; s.h = 1.0; out = Can.K(s, G); s.h = h; return out
    def bc(s, G, E):
        N = s.N; G[0, :] = G[N, :] = G[:, 0] = G[:, N] = 0; E[N, :] = E[:, 0] = E[:, N] = 0
        r1, r2 = s.r[1], s.r[2]; E[0, 1:N] = (r2**2*E[1, 1:N] - r1**2*E[2, 1:N])/(r2**2 - r1**2)
    def rhs(s, G, E, nu=0.0, push='matched'):
        I = s.I; ri = s.R[I]; Wi = s.W[I, I]; p = s.psi(E); dG = np.zeros_like(G); dE = np.zeros_like(E)
        dG[I, I] = -s.divflux(p, G)/(ri*Wi)
        Wp = Wi if not s.drop_Zp else Wi/s.Zp[None, 1:s.N]                       # KNOWN-BAD: Z′ dropped from the push only
        dE[I, I] = -s.J(p, E)*(s.h**2)/(ri*Wi) + s.K(G)[I, I]/(2*ri*Wp)
        return dG, dE
    def energy(s, G, E): p = s.psi(E); I = s.I; return ((G[I, I]**2/s.R[I] + p[I, I]*E[I, I]*s.R[I])*s.W[I, I]).sum()
    def total(s, G): return (G[s.I, s.I]*s.R[s.I]*s.W[s.I, s.I]).sum()
    def blob(s):
        G = (s.R**2)*np.exp(-((s.R-0.45)**2 + (s.z[None, :]-0.5)**2)/(2*0.12**2))*8; E = np.zeros_like(G); s.bc(G, E); return G, E
    run = Can.run

def zcoords(c): return getattr(c, 'z', c.r)
def measure(c, E):
    I = c.I; A = np.abs(E[I, I]); k = np.unravel_index(A.argmax(), A.shape); pk = A[k]; z = zcoords(c)
    zi = z[1:c.N]; lobe = (zi >= 0.5) if zi[k[1]] >= 0.5 else (zi < 0.5)
    area_w = c.W[I, I] if hasattr(c, 'W') else np.full(A.shape, c.h*c.h)
    w = math.sqrt((area_w*((A >= pk/2) & lobe[None, :])).sum())
    r = c.r; er = (E[2:, I]-E[:-2, I])/(r[2:]-r[:-2])[:, None]; ez = (E[I, 2:]-E[I, :-2])/(z[2:]-z[:-2])[None, :]
    return pk, r[k[0]+1], z[k[1]+1], w, np.sqrt(er**2+ez**2).max()

def study(kind, N, T):
    c = Can(N) if kind == 'uniform' else MCan(N, rb=((0.70, 0.15),), Ar=4.0, zb=((1/3, 0.10), (2/3, 0.10)), Az=3.0)
    G, E = c.blob(); hmin = min(np.diff(c.r).min(), np.diff(zcoords(c)).min()); dt = 0.1*hmin
    e0, t0 = c.energy(G, E), c.total(G); every = max(1, int(round(0.05/dt))); dt = 0.05/every; t = 0.0
    print(f"{kind} N={N} smallest cell {hmin:.5f} (uniform 1/N = {1/N:.5f}) dt={dt:.2e}", flush=True)
    for k in range(int(round(T/dt))):
        k1 = c.rhs(G, E, 0.0); a = (G+dt/2*k1[0], E+dt/2*k1[1]); c.bc(*a)
        k2 = c.rhs(*a, 0.0); b = (G+dt/2*k2[0], E+dt/2*k2[1]); c.bc(*b)
        k3 = c.rhs(*b, 0.0); cc = (G+dt*k3[0], E+dt*k3[1]); c.bc(*cc); k4 = c.rhs(*cc, 0.0)
        G = G+dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); E = E+dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); c.bc(G, E)
        if (k+1) % every == 0:
            pk, rr, zz, w, sl = measure(c, E)
            print(f"  t={(k+1)*dt:.2f} peak {pk:8.2f} at r={rr:.3f} z={zz:.3f}  width {w:.4f}  steepest {sl:10.1f}  energy {c.energy(G,E)/e0:.9f}  total {c.total(G)/t0:.12f}", flush=True)

if len(sys.argv) > 1:
    study(sys.argv[1], int(sys.argv[2]), float(sys.argv[3])); sys.exit(0)

# ---------------- gate checks ----------------
ok = True
# M1: identity map == uniform v0+7 code (same fields after 40 steps)
u = Can(32); m = MCan(32); Gu, Eu = u.blob(); Gm, Em = m.blob()
for _ in range(40):
    du = u.rhs(Gu, Eu, 0.0); dm = m.rhs(Gm, Em)
    Gu = Gu+0.002*du[0]; Eu = Eu+0.002*du[1]; u.bc(Gu, Eu); Gm = Gm+0.002*dm[0]; Em = Em+0.002*dm[1]; m.bc(Gm, Em)
d1 = max(np.abs(Gu-Gm).max()/np.abs(Gu).max(), np.abs(Eu-Em).max()/np.abs(Eu).max())
print(f"1 identity map vs the uniform code, 40 steps: largest relative difference {d1:.1e} (must be < 1e-10)")
ok &= d1 < 1e-10
# M2a: crowded solve vs a dense build of the same symmetric operator
c = MCan(24, rb=((0.7, 0.15),), Ar=4.0, zb=((1/3, 0.1), (2/3, 0.1)), Az=3.0); n = c.n; Bm = np.zeros((n*n, n*n)); kk = lambda i, j: (i-1)*n+(j-1)
r_, z_ = c.r, c.z; rh = (r_[:-1]+r_[1:])/2
for i in range(1, c.N):
    for j in range(1, c.N):
        wr_p = c.Zp[j]*c.cr[i]; wr_m = c.Zp[j]*c.cr[i-1]
        Zph = stretch(c.N, ((1/3, 0.1), (2/3, 0.1)), 3.0)[3]
        wz_p = c.a[i-1]/Zph[j]; wz_m = c.a[i-1]/Zph[j-1]
        Bm[kk(i,j), kk(i,j)] = wr_p+wr_m+wz_p+wz_m
        for ii, jj, w in ((i+1, j, wr_p), (i-1, j, wr_m), (i, j+1, wz_p), (i, j-1, wz_m)):
            if 1 <= ii < c.N and 1 <= jj < c.N: Bm[kk(i,j), kk(ii,jj)] = -w
f = np.random.default_rng(4).standard_normal((n, n)); xd = np.linalg.solve(Bm, f.ravel()).reshape(n, n); xf = c.solve(f)
e2 = np.abs(xd-xf).max()/np.abs(xd).max(); print(f"2 crowded fast solve vs dense: {e2:.1e} (must be < 1e-10)   operator symmetric: {np.abs(Bm-Bm.T).max():.1e}")
ok &= e2 < 1e-10 and np.abs(Bm-Bm.T).max() < 1e-12
# M2b: crowded grid, frictionless: total exact; energy drift falls fast with dt
c = MCan(32, rb=((0.7, 0.15),), Ar=4.0, zb=((1/3, 0.1), (2/3, 0.1)), Az=3.0); G0, E0 = c.blob(); res = {}
for dt in (0.002, 0.001):
    _, _, e, t_, _ = c.run(G0, E0, 0.0, 0.2, dt); res[dt] = (e, t_)
    print(f"3 crowded grid, dt={dt}: energy kept {e:.12f}   total kept {t_:.14f}")
ratio = abs(res[0.002][0]-1)/max(abs(res[0.001][0]-1), 1e-300); print(f"  energy-drift ratio per halving: {ratio:.1f} (time error only: ≥ 8)")
ok &= all(abs(v[1]-1) < 1e-12 for v in res.values()) and ratio > 8
# M3 KNOWN-BAD: drop Z′ from the radial weights
cb = MCan(32, rb=((0.7, 0.15),), Ar=4.0, zb=((1/3, 0.1), (2/3, 0.1)), Az=3.0, drop_Zp=True)
_, _, eb1, _, _ = cb.run(G0, E0, 0.0, 0.2, 0.002); _, _, eb2, _, _ = cb.run(G0, E0, 0.0, 0.2, 0.001)
print(f"4 KNOWN-BAD Z′ dropped from the push (mirror broken): energy kept {eb1:.6f}, {eb2:.6f} (does not shrink with dt)")
ok &= abs(eb2-1) > 100*abs(res[0.001][0]-1) and abs(eb1-eb2) < 0.2*abs(eb2-1)
# W: the measuring tools on a known shape: a Gaussian bump of known half-max area and slope
c = Can(64); E = np.exp(-((c.R-0.5)**2+(c.r[None, :]-0.3)**2)/(2*0.05**2)); pk, rr, zz, w, sl = measure(c, E)
w_ex = math.sqrt(math.pi*2*0.05**2*math.log(2)); s_ex = math.exp(-0.5)/0.05
print(f"5 measuring a known bump: width {w:.4f} (exact {w_ex:.4f})   steepest {sl:.2f} (exact {s_ex:.2f})")
ok &= abs(w-w_ex)/w_ex < 0.05 and abs(sl-s_ex)/s_ex < 0.05
print("SHARPENING TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
