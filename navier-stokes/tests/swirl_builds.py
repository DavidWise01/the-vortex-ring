"""v0+6: the swirl builds its own flow (axisymmetric, in a can r ∈ [0, 1], z ∈ [0, 1]).
Nodes r_i = i h, z_j = j h. Γ = r u_θ (swirl), η = ω_θ / r (ring-shaped spin), ψ (stream function):
  u_r = −ψ_z / r,  u_z = ψ_r / r,   ψ_rr − ψ_r / r + ψ_zz = −r² η,   ψ = 0 on every wall and on the axis
  Γ_t = −(1/r) J(ψ, Γ) + ν(Γ_rr − Γ_r/r + Γ_zz)
  η_t = −(1/r) J(ψ, η) + ∂z(Γ²)/r⁴ + ν(η_rr + 3η_r/r + η_zz)
J = the averaged carrying form (proved energy/enstrophy-neutral on the wrapped box; here walls, so MEASURED).
Walls: Γ = 0 on the axis and every wall (the can holds the swirl still); η = 0 on the walls, η flat across the axis.
Energy E = Σ Γ²/r + Σ ψ η r over interior nodes (swirl part + up-and-down part).
Exit 0 only if every check passes AND the known-bads are caught."""
import numpy as np, sys
ok = True; N = 32; h = 1.0/N; r = np.arange(N+1)*h; R = r[:, None]
I = slice(1, N); n = N-1
# elliptic operator on interior nodes, dense inverse (961 unknowns)
A = np.zeros((n*n, n*n)); k = lambda i, j: (i-1)*n + (j-1)
for i in range(1, N):
    for j in range(1, N):
        A[k(i,j), k(i,j)] = -4/h**2
        for di, dj, c in ((1, 0, 1/h**2 - 1/(2*h*r[i])), (-1, 0, 1/h**2 + 1/(2*h*r[i])), (0, 1, 1/h**2), (0, -1, 1/h**2)):
            ii, jj = i+di, j+dj
            if 1 <= ii < N and 1 <= jj < N: A[k(i,j), k(ii,jj)] = c
Ainv = np.linalg.inv(A)
def solve_psi(eta):
    psi = np.zeros((N+1, N+1)); psi[I, I] = (Ainv @ (-(R[I]**2)*eta[I, I]).ravel()).reshape(n, n); return psi
def J(p, f):                                         # averaged form on interior nodes, ×1/(12h²)
    P = lambda di, dj: p[1+di:N+di, 1+dj:N+dj]; F = lambda di, dj: f[1+di:N+di, 1+dj:N+dj]
    j1 = (P(1,0)-P(-1,0))*(F(0,1)-F(0,-1)) - (P(0,1)-P(0,-1))*(F(1,0)-F(-1,0))
    j2 = P(1,0)*(F(1,1)-F(1,-1)) - P(-1,0)*(F(-1,1)-F(-1,-1)) - P(0,1)*(F(1,1)-F(-1,1)) + P(0,-1)*(F(1,-1)-F(-1,-1))
    j3 = F(0,1)*(P(1,1)-P(-1,1)) - F(0,-1)*(P(1,-1)-P(-1,-1)) - F(1,0)*(P(1,1)-P(1,-1)) + F(-1,0)*(P(-1,1)-P(-1,-1))
    return (j1+j2+j3)/(12*h*h)
def bc(G, E):
    G[0, :] = G[N, :] = G[:, 0] = G[:, N] = 0
    E[N, :] = E[:, 0] = E[:, N] = 0; E[0, 1:N] = (4*E[1, 1:N] - E[2, 1:N])/3
def rhs(G, E, nu, src='centred'):
    psi = solve_psi(E); dG = np.zeros_like(G); dE = np.zeros_like(E); ri = R[I]
    G2 = G*G
    dz = (G2[I, 2:] - G2[I, :-2])/(2*h) if src == 'centred' else (G2[I, 2:] - G2[I, 1:-1])/h   # known-bad: one-sided
    dG[I, I] = -J(psi, G)/ri + nu*((G[2:, I]-2*G[I, I]+G[:-2, I])/h**2 - (G[2:, I]-G[:-2, I])/(2*h*ri) + (G[I, 2:]-2*G[I, I]+G[I, :-2])/h**2)
    dE[I, I] = -J(psi, E)/ri + dz/ri**4 + nu*((E[2:, I]-2*E[I, I]+E[:-2, I])/h**2 + 3*(E[2:, I]-E[:-2, I])/(2*h*ri) + (E[I, 2:]-2*E[I, I]+E[I, :-2])/h**2)
    return dG, dE
def run(G, E, nu, T, dt, src='centred', every=0):
    G = G.copy(); E = E.copy(); bc(G, E); t = 0.0; log = []
    def en(G, E): psi = solve_psi(E); return (G[I, I]**2/R[I]).sum() + (psi[I, I]*E[I, I]*R[I]).sum()
    def tot(G): return (G[I, I]*R[I]).sum()
    e0, s0 = en(G, E), tot(G)
    steps = int(round(T/dt))
    for s in range(steps):
        k1 = rhs(G, E, nu, src); a = (G+dt/2*k1[0], E+dt/2*k1[1]); bc(*a)
        k2 = rhs(*a, nu, src); b = (G+dt/2*k2[0], E+dt/2*k2[1]); bc(*b)
        k3 = rhs(*b, nu, src); c = (G+dt*k3[0], E+dt*k3[1]); bc(*c)
        k4 = rhs(*c, nu, src)
        G = G + dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); E = E + dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); bc(G, E); t += dt
        if every and (s+1) % every == 0: log.append((t, np.abs(E).max(), en(G, E)/e0, tot(G)/s0))
    return G, E, en(G, E)/e0, tot(G)/s0, log
# a swirl blob: Γ = r² · bump, centred mid-height (Γ² rises below the centre, falls above)
G0 = (R**2)*np.exp(-((R-0.45)**2 + (r[None, :]-0.5)**2)/(2*0.12**2))*8; E0 = np.zeros_like(G0)
# 0. exact integers on the can (zero walls): the averaged form keeps Σf·J and Σψ·J, but NOT ΣJ (walls break it)
rng = np.random.default_rng(1); pi_ = np.zeros((N+1, N+1)); fi_ = np.zeros((N+1, N+1))
pi_[I, I] = rng.integers(-9, 10, (n, n)); fi_[I, I] = rng.integers(-9, 10, (n, n)); Jv = np.rint(J(pi_, fi_)*12*h*h)
print(f"0 integer fields, walls at 0: Σψ·J = {(pi_[I, I]*Jv).sum():.0f}, Σf·J = {(fi_[I, I]*Jv).sum():.0f} (both 0)   ΣJ = {Jv.sum():.0f} (NOT 0: the walls)")
ok &= (pi_[I, I]*Jv).sum() == 0 and (fi_[I, I]*Jv).sum() == 0 and Jv.sum() != 0
# 1-2. no friction: total swirl and energy are NOT exact here (v0+6 calls F1, F2 missed). Pinned as measurements:
# both leaks come from space, not time (same at dt and dt/2), and stay small.
res = []
for dt in (0.004, 0.002):
    G, E, e, s, _ = run(G0, E0, 0.0, 0.4, dt); res.append((e, s))
    print(f"1 ν = 0, t = 0.4, dt = {dt}: total swirl kept {s:.12f}   energy kept {e:.8f}   peak |η| {np.abs(E).max():.3f}")
(e1, s1), (e2, s2) = res
ok &= abs(s1-s2) < 1e-10 and abs(s2-1) < 1e-5 and abs(e1-e2) < 1e-5 and abs(e2-1) < 0.05
e_fine = e2
# 3. the push: where Γ² rises with height (below the blob centre) the ring-spin comes out one sign; above, the other
lo_half = E[I, 1:N//2]; hi_half = E[I, N//2:N]
print(f"3 ring-spin below centre: {'+' if lo_half.sum() > 0 else '−'} (sum {lo_half.sum():.2f})   above centre: {'+' if hi_half.sum() > 0 else '−'} (sum {hi_half.sum():.2f})   (must be opposite)")
ok &= np.sign(lo_half.sum()) == -np.sign(hi_half.sum())
# 3b. flip Γ → −Γ: η must be identical (only Γ² pushes)
_, E_neg, _, _, _ = run(-G0, E0, 0.0, 0.4, 0.004)
_, E_pos, _, _, _ = run(G0, E0, 0.0, 0.4, 0.004)
print(f"  flip the swirl direction: largest change in η = {np.abs(E_neg-E_pos).max():.1e} (must be 0)")
ok &= np.abs(E_neg-E_pos).max() == 0
# 3c. flip height z → 1 − z: η must flip sign, mirrored
_, E_mir, _, _, _ = run(G0[:, ::-1].copy(), E0, 0.0, 0.4, 0.004)
print(f"  flip up and down: η(z) + η(1−z) largest = {np.abs(E_mir[:, ::-1] + E_pos).max():.1e} (must be ~0: the circulation reverses)")
ok &= np.abs(E_mir[:, ::-1] + E_pos).max() < 1e-10
# 4. KNOWN-BAD: a one-sided push term
_, _, e_bad, _, _ = run(G0, E0, 0.0, 0.4, 0.002, src='onesided')
print(f"4 KNOWN-BAD one-sided push: energy kept {e_bad:.6f} (vs {e_fine:.6f} centred)")
ok &= abs(e_bad-1) > abs(e_fine-1)
# 5. growth of the ring-spin, then friction: three frictions
for nu in (0.002, 0.005, 0.01):
    _, _, e, s, log = run(G0, E0, nu, 1.5, 0.002, every=25)
    pk = max(log, key=lambda o: o[1])
    print(f"5 ν = {nu}: peak |η| {pk[1]:.3f} at t = {pk[0]:.2f}, then {log[-1][1]:.3f} at t = 1.5   energy left {log[-1][2]:.3f}")
print("SWIRL BUILDS TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
