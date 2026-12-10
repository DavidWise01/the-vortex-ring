"""v0+5: a given poloidal flow carries the swirl Γ inside the can, flux form.
Cells (i, j), i = 1..N radius, j = 1..M height; cell volume V_i ∝ r_i = (i − 1/2) h.
ψ lives on cell corners, zero on every wall. Fluxes: radial face (i, j) [between cells i and i+1]:
Fr = ψ(i, j) − ψ(i, j−1); height face (i, j) [between cells j and j+1]: Fz = −(ψ(i, j) − ψ(i−1, j)).
Exit 0 only if every check passes AND the known-bads are caught."""
import random, sys
ok = True; R = random.Random(5); N, M = 14, 16
def corners():
    P = [[0.0]*(M+1) for _ in range(N+1)]
    for i in range(1, N):
        for j in range(1, M): P[i][j] = R.uniform(-1, 1)
    return P
def fluxes(P):
    Fr = [[P[i][j]-P[i][j-1] for j in range(M+1)] for i in range(N+1)]       # Fr[i][j], i = 0..N faces, j = 1..M cells
    Fz = [[-(P[i][j]-P[i-1][j]) for j in range(M+1)] for i in range(N+1)]    # Fz[i][j], i = 1..N cells, j = 0..M faces
    return Fr, Fz
# 1. exact integers: net inflow of every cell is 0 for random integer ψ
P = [[0]*(M+1) for _ in range(N+1)]
for i in range(1, N):
    for j in range(1, M): P[i][j] = R.randint(-50, 50)
Fr, Fz = fluxes(P); worst = max(abs((Fr[i][j]-Fr[i-1][j]) + (Fz[i][j]-Fz[i][j-1])) for i in range(1, N+1) for j in range(1, M+1))
walls = max([abs(Fr[0][j]) for j in range(1, M+1)] + [abs(Fr[N][j]) for j in range(1, M+1)] + [abs(Fz[i][0]) for i in range(1, N+1)] + [abs(Fz[i][M]) for i in range(1, N+1)])
print(f"1 integer ψ: largest net inflow into any cell = {worst} (must be 0); largest wall flux = {walls} (must be 0)")
ok &= worst == 0 and walls == 0
V = [0] + [(i-0.5) for i in range(1, N+1)]
def step(G, Fr, Fz, dt, form='flux', nu=0.0):
    H = [[0.0]*(M+2) for _ in range(N+2)]
    for i in range(1, N+1):
        for j in range(1, M+1):
            if form == 'flux':
                def up(F, a, b): return F*(a if F > 0 else b)                    # upwind face value
                out = up(Fr[i][j], G[i][j], G[i+1][j]) - up(Fr[i-1][j], G[i-1][j], G[i][j]) + up(Fz[i][j], G[i][j], G[i][j+1]) - up(Fz[i][j-1], G[i][j-1], G[i][j])
                d = -out/V[i]
            else:                                                                 # KNOWN-BAD: centred u·∇Γ, non-flux
                ur = (Fr[i][j]+Fr[i-1][j])/2/V[i]; uz = (Fz[i][j]+Fz[i][j-1])/2/V[i]
                d = -(ur*(G[i+1][j]-G[i-1][j])/2 + uz*(G[i][j+1]-G[i][j-1])/2)
            a, b = 2*i/(2*i-1), 2*i/(2*i+1); c = G[i][j]
            fr = nu*(a*(G[i-1][j]-c) + b*(G[i+1][j]-c) + (G[i][j+1]-c) + (G[i][j-1]-c))
            H[i][j] = c + dt*d + fr
    return H
def total(G): return sum(V[i]*G[i][j] for i in range(1, N+1) for j in range(1, M+1))
P = corners(); Fr, Fz = fluxes(P)
G0 = [[0.0]*(M+2) for _ in range(N+2)]
for i in range(1, N+1):
    for j in range(1, M+1): G0[i][j] = R.random()
cfl = min(V[i]/sum(max(0, -x) for x in (Fr[i][j], -Fr[i-1][j], Fz[i][j], -Fz[i][j-1])) if sum(max(0, -x) for x in (Fr[i][j], -Fr[i-1][j], Fz[i][j], -Fz[i][j-1])) > 0 else 1e9
          for i in range(1, N+1) for j in range(1, M+1))
# inflow per cell = sum of fluxes coming IN; dt·inflow ≤ V keeps the update a weighted average
def inflow(i, j): return max(0, -Fr[i][j]) + max(0, Fr[i-1][j]) + max(0, -Fz[i][j]) + max(0, Fz[i][j-1])
dtmax = min(V[i]/inflow(i, j) for i in range(1, N+1) for j in range(1, M+1) if inflow(i, j) > 0)
# 2-3. flux form, dt = dtmax: total kept, no new peak or dent
G = G0; T0 = total(G); lo0 = min(G0[i][j] for i in range(1, N+1) for j in range(1, M+1)); hi0 = max(G0[i][j] for i in range(1, N+1) for j in range(1, M+1))
lo, hi = lo0, hi0
for _ in range(400):
    G = step(G, Fr, Fz, dtmax); v = [G[i][j] for i in range(1, N+1) for j in range(1, M+1)]; lo = min(lo, min(v)); hi = max(hi, max(v))
drift = abs(total(G)-T0)/T0
print(f"2 flux form, 400 steps: total swirl drift {drift:.1e} (must be < 1e-12)")
print(f"3 range stayed inside the start [{lo0:.4f}, {hi0:.4f}]: now [{lo:.4f}, {hi:.4f}]")
ok &= drift < 1e-12 and lo >= lo0-1e-12 and hi <= hi0+1e-12
# 3b KNOWN-BAD: 1.5× the safe step makes a new peak or dent
G = G0; lo2, hi2 = lo0, hi0
for _ in range(60):
    G = step(G, Fr, Fz, 1.5*dtmax); v = [G[i][j] for i in range(1, N+1) for j in range(1, M+1)]; lo2 = min(lo2, min(v)); hi2 = max(hi2, max(v))
print(f"  KNOWN-BAD 1.5× step: range [{lo2:.3f}, {hi2:.3f}] (must leave the start range)")
ok &= lo2 < lo0-1e-9 or hi2 > hi0+1e-9
# 4. KNOWN-BAD: non-flux form drifts the total
# measured while still bounded (small step, 20 steps), so this is a LEAK, not a blow-up (v0+5: first version blew up)
G = G0
for _ in range(20): G = step(G, Fr, Fz, dtmax*0.05, form='centred')
d2 = abs(total(G)-T0)/T0; mg = max(abs(G[i][j]) for i in range(1, N+1) for j in range(1, M+1))
print(f"4 KNOWN-BAD centred non-flux form: total drift {d2:.1e} (must be > 1e-6) while still bounded, max|Γ| = {mg:.4f}")
ok &= d2 > 1e-6 and mg < 1.01
# 5. friction too, walls at 0: total only falls
G = G0; prev = total(G); mono = True
for _ in range(400):
    G = step(G, Fr, Fz, dtmax/2, nu=0.08); t = total(G); mono &= t <= prev + 1e-12; prev = t
print(f"5 carrying + friction: total only fell: {mono}; kept {prev/T0:.3f} of the start (drained through the walls)")
ok &= mono and prev < T0
print("SWIRL CARRY TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
