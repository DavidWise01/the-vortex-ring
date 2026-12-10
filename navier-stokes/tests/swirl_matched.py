"""v0+7: the swirl builds its own flow — fast solver, matched push, finer grids, watch the wall.
Node grid r_i = i h, z_j = j h on [0,1]². ψ = 0 on all walls and the axis.
Flow solve (conservative):  r_i [(ψ_{i+1}−ψ_i)/r_{i+½} − (ψ_i−ψ_{i−1})/r_{i−½}]/h² + δzz ψ = −r² η   (L = r·A, A symmetric)
Γ carried in FLUX form, face values centred, wall/axis faces carry nothing:  r Γ_t = −div(F Γ_face) / h²
η carried by the averaged form J;  push S = K(Γ)/(2r) where Σ (2Γ/r²)·div(FΓ)/h² = Σ ψ·K(Γ)   (the mirror)
Energy E = Σ Γ²/r + Σ ψ η r.  Exit 0 only if every check passes AND the known-bads are caught.
Usage: python3 swirl_matched.py            (gate checks, N = 32)
       python3 swirl_matched.py study      (frictionless resolution study, 32/48/64/96, to t = 1)"""
import numpy as np, sys

class Can:
    def __init__(s, N):
        s.N = N; s.h = h = 1.0/N; s.n = n = N-1; s.r = np.arange(N+1)*h; s.R = s.r[:, None]; s.I = slice(1, N)
        k = np.arange(1, N); s.S = np.sin(np.pi*np.outer(k, k)/N)                 # sine transform, S·S = (N/2)·I
        s.lam = (2-2*np.cos(np.pi*k/N))/h**2                                       # the grid's own height eigenvalues
        ri = s.r[1:N]; rp = s.r[1:N]+h/2; rm = s.r[1:N]-h/2
        s.lo = ri/(rm*h*h); s.up = ri/(rp*h*h); s.dg = -(s.lo+s.up)                # radial conservative stencil
    def solve(s, rhs, lam=None):                                                   # L ψ = rhs on interior nodes
        lam = s.lam if lam is None else lam; N, n = s.N, s.n
        b = rhs @ s.S * (2.0/N)                                                     # to height-modes (columns)
        a = np.repeat(s.lo[:, None], n, 1); c = np.repeat(s.up[:, None], n, 1); d = s.dg[:, None] - lam[None, :]
        cp = np.zeros((n, n)); bp = np.zeros((n, n)); cp[0] = c[0]/d[0]; bp[0] = b[0]/d[0]
        for i in range(1, n):
            m = d[i] - a[i]*cp[i-1]; cp[i] = c[i]/m; bp[i] = (b[i]-a[i]*bp[i-1])/m
        x = np.zeros((n, n)); x[-1] = bp[-1]
        for i in range(n-2, -1, -1): x[i] = bp[i] - cp[i]*x[i+1]
        return x @ s.S
    def dense(s):
        N, n, h, r = s.N, s.n, s.h, s.r; A = np.zeros((n*n, n*n)); kk = lambda i, j: (i-1)*n+(j-1)
        for i in range(1, N):
            for j in range(1, N):
                A[kk(i,j), kk(i,j)] = s.dg[i-1] - 2/h**2
                for ii, jj, c in ((i+1, j, s.up[i-1]), (i-1, j, s.lo[i-1]), (i, j+1, 1/h**2), (i, j-1, 1/h**2)):
                    if 1 <= ii < N and 1 <= jj < N: A[kk(i,j), kk(ii,jj)] = c
        return A
    def psi(s, eta):
        p = np.zeros((s.N+1, s.N+1)); p[s.I, s.I] = s.solve(-(s.R[s.I]**2)*eta[s.I, s.I]); return p
    def J(s, p, f):
        N = s.N; P = lambda di, dj: p[1+di:N+di, 1+dj:N+dj]; F = lambda di, dj: f[1+di:N+di, 1+dj:N+dj]
        j1 = (P(1,0)-P(-1,0))*(F(0,1)-F(0,-1)) - (P(0,1)-P(0,-1))*(F(1,0)-F(-1,0))
        j2 = P(1,0)*(F(1,1)-F(1,-1)) - P(-1,0)*(F(-1,1)-F(-1,-1)) - P(0,1)*(F(1,1)-F(-1,1)) + P(0,-1)*(F(1,-1)-F(-1,-1))
        j3 = F(0,1)*(P(1,1)-P(-1,1)) - F(0,-1)*(P(1,-1)-P(-1,-1)) - F(1,0)*(P(1,1)-P(1,-1)) + F(-1,0)*(P(-1,1)-P(-1,-1))
        return (j1+j2+j3)/(12*s.h*s.h)
    def fluxes(s, p):                                    # Fr[i, j]: face i+½ at height j;  Fz[i, j]: face j+½ at radius i
        N = s.N; Fr = np.zeros((N, N+1)); Fz = np.zeros((N+1, N))
        Fr[:, 1:N] = -(p[:-1, 2:] - p[:-1, :-2] + p[1:, 2:] - p[1:, :-2])/4
        Fz[1:N, :] = (p[2:, :-1] - p[:-2, :-1] + p[2:, 1:] - p[:-2, 1:])/4
        Fr[0, :] = 0; Fr[N-1, :] = 0; Fz[:, 0] = 0; Fz[:, N-1] = 0                   # axis and walls carry nothing
        return Fr, Fz
    def divflux(s, p, G):                                # div(F Γ_face) at interior nodes
        Fr, Fz = s.fluxes(p); N = s.N
        gr = Fr*(G[:-1, :]+G[1:, :])/2; gz = Fz*(G[:, :-1]+G[:, 1:])/2
        return (gr[1:N, 1:N] - gr[0:N-1, 1:N]) + (gz[1:N, 1:N] - gz[1:N, 0:N-1])
    def K(s, G):                                         # the mirror: Σ g·div(F Γ_face) = Σ ψ·K, g = 2Γ/(r² h²)
        N = s.N; g = np.zeros_like(G); g[s.I, s.I] = 2*G[s.I, s.I]/(s.R[s.I]**2*s.h**2)
        ar = (G[:-1, :]+G[1:, :])/2*(g[:-1, :]-g[1:, :]); az = (G[:, :-1]+G[:, 1:])/2*(g[:, :-1]-g[:, 1:])
        ar[0, :] = 0; ar[N-1, :] = 0; az[:, 0] = 0; az[:, N-1] = 0
        Kf = np.zeros_like(G)
        # Fr[i,j] = −(ψ[i,j+1]−ψ[i,j−1]+ψ[i+1,j+1]−ψ[i+1,j−1])/4 , weight ar[i,j], j = 1..N−1
        a = ar[:, 1:N]/4
        Kf[:-1, 2:] -= a; Kf[:-1, :-2] += a; Kf[1:, 2:] -= a; Kf[1:, :-2] += a
        # Fz[i,j] = (ψ[i+1,j]−ψ[i−1,j]+ψ[i+1,j+1]−ψ[i−1,j+1])/4 , weight az[i,j], i = 1..N−1
        b = az[1:N, :]/4
        Kf[2:, :-1] += b; Kf[:-2, :-1] -= b; Kf[2:, 1:] += b; Kf[:-2, 1:] -= b
        return Kf
    def bc(s, G, E):
        N = s.N; G[0, :] = G[N, :] = G[:, 0] = G[:, N] = 0
        E[N, :] = E[:, 0] = E[:, N] = 0; E[0, 1:N] = (4*E[1, 1:N]-E[2, 1:N])/3
    def rhs(s, G, E, nu, push='matched'):
        I, R, h = s.I, s.R, s.h; ri = R[I]; p = s.psi(E); dG = np.zeros_like(G); dE = np.zeros_like(E)
        dG[I, I] = -s.divflux(p, G)/(ri*h*h)
        S = s.K(G)[I, I]/(2*ri) if push == 'matched' else ((G[I, 2:]**2 - G[I, :-2]**2)/(2*h))/ri**4
        if nu:
            dG[I, I] += nu*((G[2:, I]-2*G[I, I]+G[:-2, I])/h**2 - (G[2:, I]-G[:-2, I])/(2*h*ri) + (G[I, 2:]-2*G[I, I]+G[I, :-2])/h**2)
            dE[I, I] += nu*((E[2:, I]-2*E[I, I]+E[:-2, I])/h**2 + 3*(E[2:, I]-E[:-2, I])/(2*h*ri) + (E[I, 2:]-2*E[I, I]+E[I, :-2])/h**2)
        dE[I, I] += -s.J(p, E)/ri + S
        return dG, dE
    def energy(s, G, E): p = s.psi(E); I = s.I; return (G[I, I]**2/s.R[I]).sum() + (p[I, I]*E[I, I]*s.R[I]).sum()
    def total(s, G): return (G[s.I, s.I]*s.R[s.I]).sum()
    def blob(s):
        G = (s.R**2)*np.exp(-((s.R-0.45)**2 + (s.r[None, :]-0.5)**2)/(2*0.12**2))*8; E = np.zeros_like(G); s.bc(G, E); return G, E
    def run(s, G, E, nu, T, dt, push='matched', watch=0):
        G = G.copy(); E = E.copy(); s.bc(G, E); e0 = s.energy(G, E); t0 = s.total(G); log = []; steps = int(round(T/dt))
        for k in range(steps):
            k1 = s.rhs(G, E, nu, push); a = (G+dt/2*k1[0], E+dt/2*k1[1]); s.bc(*a)
            k2 = s.rhs(*a, nu, push); b = (G+dt/2*k2[0], E+dt/2*k2[1]); s.bc(*b)
            k3 = s.rhs(*b, nu, push); c = (G+dt*k3[0], E+dt*k3[1]); s.bc(*c); k4 = s.rhs(*c, nu, push)
            G = G+dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); E = E+dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); s.bc(G, E)
            if watch and (k+1) % watch == 0:
                q = np.unravel_index(np.abs(E[s.I, s.I]).argmax(), (s.n, s.n))
                log.append(((k+1)*dt, np.abs(E).max(), s.r[q[0]+1], s.r[q[1]+1], s.energy(G, E)/e0))
        return G, E, s.energy(G, E)/e0, s.total(G)/t0, log

if len(sys.argv) > 1 and sys.argv[1] == 'study':
    for N in [int(x) for x in sys.argv[2:]] or (32, 48, 64, 96):
        c = Can(N); G, E = c.blob(); dt = 0.1/N
        _, _, e, tot, log = c.run(G, E, 0.0, 1.0, dt, watch=int(round(0.1/dt)))
        print(f"N={N:3d} " + "  ".join(f"t={t:.1f}:{m:6.1f}@(r{r:.2f},z{z:.2f})" for t, m, r, z, _ in log) + f"   energy {e:.6f} total {tot:.12f}", flush=True)
    sys.exit(0)

ok = True; c = Can(32)
# 1. fast solve vs dense; known-bad: continuous eigenvalues
rng = np.random.default_rng(3); rhs = rng.standard_normal((c.n, c.n)); A = c.dense()
xd = np.linalg.solve(A, rhs.ravel()).reshape(c.n, c.n); xf = c.solve(rhs); xb = c.solve(rhs, lam=(np.pi*np.arange(1, c.N))**2)
e1 = np.abs(xf-xd).max()/np.abs(xd).max(); e2 = np.abs(xb-xd).max()/np.abs(xd).max()
print(f"1 fast solve vs dense: {e1:.1e} (must be < 1e-10)   KNOWN-BAD continuous eigenvalues: {e2:.1e} (must be > 1e-3)")
ok &= e1 < 1e-10 and e2 > 1e-3
# 1b. the solve operator is symmetric after dividing by r (what the energy needs)
M = A / np.repeat(c.r[1:c.N], c.n)[:, None]
print(f"  (1/r)·L symmetric: largest asymmetry {np.abs(M-M.T).max():.1e} (must be < 1e-9)")
ok &= np.abs(M-M.T).max() < 1e-9
# 2. the mirror is exact: Σ g·div(FΓ) == Σ ψ·K for random ψ, Γ
p = np.zeros((33, 33)); G = np.zeros((33, 33)); p[c.I, c.I] = rng.standard_normal((31, 31)); G[c.I, c.I] = rng.standard_normal((31, 31))
g = 2*G[c.I, c.I]/(c.R[c.I]**2*c.h**2); lhs = (g*c.divflux(p, G)).sum(); rhs_ = (p*c.K(G)).sum()
print(f"2 mirror: Σ g·div(FΓ) = {lhs:.6e}, Σ ψ·K = {rhs_:.6e}, relative gap {abs(lhs-rhs_)/abs(lhs):.1e} (must be < 1e-12)")
ok &= abs(lhs-rhs_)/abs(lhs) < 1e-12
# 3-4. frictionless: total exact; energy drift only from time stepping (falls ~16× per halving); known-bad: centred push
G0, E0 = c.blob(); res = {}
for dt in (0.008, 0.004, 0.002):
    _, _, e, t_, _ = c.run(G0, E0, 0.0, 0.4, dt); res[dt] = (e, t_)
    print(f"3 matched, dt={dt}: energy kept {e:.12f}   total swirl kept {t_:.14f}")
r1 = abs(res[0.008][0]-1)/max(abs(res[0.004][0]-1), 1e-300); r2 = abs(res[0.004][0]-1)/max(abs(res[0.002][0]-1), 1e-300)
print(f"  energy-drift ratio per halving: {r1:.1f}, {r2:.1f} (RK4 time error: ~16)")
ok &= all(abs(v[1]-1) < 1e-12 for v in res.values()) and r2 > 8
_, _, eb1, _, _ = c.run(G0, E0, 0.0, 0.4, 0.004, push='centred'); _, _, eb2, _, _ = c.run(G0, E0, 0.0, 0.4, 0.002, push='centred')
print(f"4 KNOWN-BAD centred push: energy kept {eb1:.6f} (dt 0.004), {eb2:.6f} (dt 0.002) — does not shrink: from space")
ok &= abs(eb2-1) > 100*abs(res[0.002][0]-1) and abs(eb1-eb2) < 0.1*abs(eb2-1)
# 5. consistency: the matched push approaches ∂z(Γ²)/r⁴ as the grid refines (judged for r ≥ 0.2)
errs = []
for N in (32, 64, 128):
    cc = Can(N); Gs, _ = cc.blob(); I = cc.I; ri = cc.R[I]
    Sm = cc.K(Gs)[I, I]/(2*ri); r_ = cc.R[I]*np.ones((1, N-1)); zz = cc.r[None, 1:N]*np.ones((N-1, 1))
    ex = lambda rr, z: (rr**2*np.exp(-((rr-0.45)**2+(z-0.5)**2)/(2*0.12**2))*8)**2
    Sexact = (ex(r_, zz+1e-6)-ex(r_, zz-1e-6))/(2e-6)/r_**4
    m = r_ >= 0.2; errs.append(np.abs(Sm-Sexact)[m].max()/np.abs(Sexact[m]).max())
print(f"5 matched push vs exact ∂z(Γ²)/r⁴ (r ≥ 0.2): {errs[0]:.2e} → {errs[1]:.2e} → {errs[2]:.2e}  ratios {errs[0]/errs[1]:.2f}, {errs[1]/errs[2]:.2f}")
ok &= errs[2] < errs[1] < errs[0]
print("SWIRL MATCHED TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
