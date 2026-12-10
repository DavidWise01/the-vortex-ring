"""v0+5: the 2D carrying term on the wrapped box (periodic N×N). ω = vorticity (spin), ψ = stream function.
Three ways to write the carrying term J(ψ, ω), all ×4h² so integers stay integers:
  J1 'plain'   ψ_x ω_y − ψ_y ω_x at cell centres
  J2 'flux 1'  ∂x(ψ ω_y) − ∂y(ψ ω_x)
  J3 'flux 2'  ∂y(ω ψ_x) − ∂x(ω ψ_y)
  JA = J1 + J2 + J3 (the average, ×3)
Energy exchange Σψ·J, enstrophy exchange Σω·J. Exit 0 only if checks pass AND known-bads are caught."""
import numpy as np, sys
ok = True; rng = np.random.default_rng(7)
S = lambda a, di, dj: np.roll(np.roll(a, -di, 0), -dj, 1)      # S(a,1,0)[i,j] = a[i+1,j]
def J(p, w, which):
    if which == 1: return (S(p,1,0)-S(p,-1,0))*(S(w,0,1)-S(w,0,-1)) - (S(p,0,1)-S(p,0,-1))*(S(w,1,0)-S(w,-1,0))
    if which == 2: return (S(p,1,0)*(S(w,1,1)-S(w,1,-1)) - S(p,-1,0)*(S(w,-1,1)-S(w,-1,-1))
                         - S(p,0,1)*(S(w,1,1)-S(w,-1,1)) + S(p,0,-1)*(S(w,1,-1)-S(w,-1,-1)))
    if which == 3: return (S(w,0,1)*(S(p,1,1)-S(p,-1,1)) - S(w,0,-1)*(S(p,1,-1)-S(p,-1,-1))
                         - S(w,1,0)*(S(p,1,1)-S(p,1,-1)) + S(w,-1,0)*(S(p,-1,1)-S(p,-1,-1)))
    return J(p, w, 1) + J(p, w, 2) + J(p, w, 3)
# 1. exact integers, 300 random (ψ, ω) pairs on boxes 3..12
res = {k: [0, 0] for k in (1, 2, 3, 'A')}; n_tr = 0
for _ in range(300):
    n = int(rng.integers(3, 13)); p = rng.integers(-20, 21, (n, n)).astype(object); w = rng.integers(-20, 21, (n, n)).astype(object); n_tr += 1
    for k in res:
        Jk = J(p, w, k if k != 'A' else 0)
        res[k][0] += int((p*Jk).sum()) != 0; res[k][1] += int((w*Jk).sum()) != 0
for k in res: print(f"1 form {k!s:>2}: energy broken in {res[k][0]:3d}/{n_tr}, enstrophy broken in {res[k][1]:3d}/{n_tr}")
ok &= res['A'] == [0, 0]
ok &= all(res[k][0] > 0 or res[k][1] > 0 for k in (1, 2, 3))                 # KNOWN-BAD: each single form breaks one
# 2. time: two same-sign vortices + a small stir, N = 64, box 2π, ω_t = −J(ψ, ω), ∇²ψ = −ω
N = 64; h = 2*np.pi/N; x = np.arange(N)*h; X, Y = np.meshgrid(x, x, indexing='ij')
def blob(cx, cy, s=0.35): return np.exp(-(((X-cx+np.pi) % (2*np.pi)-np.pi)**2 + ((Y-cy+np.pi) % (2*np.pi)-np.pi)**2)/(2*s*s))
w = blob(np.pi-0.55, np.pi) + blob(np.pi+0.55, np.pi) + 0.01*np.sin(3*X)*np.cos(2*Y)
k = np.fft.fftfreq(N, 1/N); KX, KY = np.meshgrid(k, k, indexing='ij'); K2 = KX**2+KY**2; K2[0, 0] = 1
def psi(w): wh = np.fft.fft2(w); wh[0, 0] = 0; return np.real(np.fft.ifft2(wh/K2))
def rhs(w): return -J(psi(w), w, 0)/(12*h*h)
E0 = (psi(w)*w).sum(); Z0 = (w*w).sum(); M0 = np.abs(w).max(); dt = 0.02
def peaks(w):
    m = w > 0.5*w.max(); c = 0
    for i in range(N):
        for j in range(N):
            if m[i, j] and w[i, j] >= max(w[(i+a) % N, (j+b) % N] for a in (-1, 0, 1) for b in (-1, 0, 1)): c += 1
    return c
# while the flow is resolved (t ≤ 10 on 64×64) the peak spin must hold within 2%: carried, never stretched.
# Later, filaments thinner than a cell turn into grid noise and the peak overshoots; doubling the grid shrinks
# that overshoot (t = 20: 1.135 on 64², 1.046 on 128² — recorded in WORKFLOW v0+5, too slow to rerun every gate).
p0 = peaks(w); pk = []
for step in range(500):
    k1 = rhs(w); k2 = rhs(w+dt/2*k1); k3 = rhs(w+dt/2*k2); k4 = rhs(w+dt*k3); w = w+dt/6*(k1+2*k2+2*k3+k4)
    pk.append(np.abs(w).max()/M0)
E = (psi(w)*w).sum(); Z = (w*w).sum()
print(f"2 two vortices, t = {500*dt:.0f}: energy drift {abs(E-E0)/E0:.1e}, enstrophy drift {abs(Z-Z0)/Z0:.1e} (both must be < 1e-6)")
print(f"  peak spin / start: highest {max(pk):.4f}, lowest {min(pk):.4f} (must stay within 2%)   strong peaks: {p0} -> {peaks(w)}")
ok &= abs(E-E0)/E0 < 1e-6 and abs(Z-Z0)/Z0 < 1e-6 and 0.98 < min(pk) and max(pk) < 1.02
print("BOX 2D TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
