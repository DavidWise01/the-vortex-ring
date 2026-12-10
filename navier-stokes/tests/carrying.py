"""v0+4: the water carrying itself — the nonlinear term, on a periodic ring (1D Burgers model, u_t + u u_x = ν u_xx).
Three ways to write the carrying term at cell i (δ = centred difference, ring wraps):
  plain   A_i = u_i (u_{i+1} − u_{i−1})
  flux    B_i = u_{i+1}² − u_{i−1}²
  skew    S_i = A_i + B_i          (the (1/3)[u δu + δ(u²)] form, times 6h)
Energy exchange Σ u_i·(term)_i. Exit 0 only if every check passes AND the known-bad is caught."""
import random, math, sys
ok = True
R = random.Random(11)
def ring_terms(u):
    n = len(u); A = [u[i]*(u[(i+1)%n]-u[i-1]) for i in range(n)]; B = [u[(i+1)%n]**2-u[i-1]**2 for i in range(n)]
    return A, B
# 1. exact integers: skew moves no energy, every ring size 3..40, 2000 random states
fails = 0; plain_nonzero = flux_nonzero = 0; trials = 0
for n in range(3, 41):
    for _ in range(50):
        u = [R.randint(-9, 9) for _ in range(n)]; A, B = ring_terms(u); trials += 1
        if sum(u[i]*(A[i]+B[i]) for i in range(n)) != 0: fails += 1
        plain_nonzero += sum(u[i]*A[i] for i in range(n)) != 0; flux_nonzero += sum(u[i]*B[i] for i in range(n)) != 0
print(f"1 skew form, exact integers: {trials} rings (sizes 3-40), energy made {fails} times (must be 0)")
print(f"  KNOWN-BAD plain form alone made/destroyed energy in {plain_nonzero}/{trials}; flux form alone {flux_nonzero}/{trials} (must be > 0)")
ok &= fails == 0 and plain_nonzero > 0 and flux_nonzero > 0
# the plain and flux pieces cancel each other exactly: Σ u·A = −Σ u·B
u = [R.randint(-9, 9) for _ in range(7)]; A, B = ring_terms(u)
print(f"  witness ring {u}: Σu·plain = {sum(a*b for a,b in zip(u,A))}, Σu·flux = {sum(a*b for a,b in zip(u,B))}  (equal and opposite)")
ok &= sum(a*b for a,b in zip(u,A)) == -sum(a*b for a,b in zip(u,B))
# 2. time: u0 = sin x on [0, 2π), n points, skew form, RK4. No friction: slope steepens, blows up near t = 1.
def rhs(u, h, nu):
    n = len(u); A, B = ring_terms(u)
    return [-(A[i]+B[i])/(6*h) + nu*(u[(i+1)%n]-2*u[i]+u[i-1])/(h*h) for i in range(n)]
def evolve(n, nu, T, dt):
    h = 2*math.pi/n; u = [math.sin(i*h) for i in range(n)]; t = 0.0; E0 = sum(x*x for x in u)*h; out = []
    while t < T - 1e-12:
        k1 = rhs(u, h, nu); k2 = rhs([a+dt/2*b for a,b in zip(u,k1)], h, nu); k3 = rhs([a+dt/2*b for a,b in zip(u,k2)], h, nu)
        k4 = rhs([a+dt*b for a,b in zip(u,k3)], h, nu); u = [a+dt/6*(p+2*q+2*r+s) for a,p,q,r,s in zip(u,k1,k2,k3,k4)]; t += dt
        slope = max(abs(u[(i+1)%n]-u[i])/h for i in range(n)); out.append((t, slope, sum(x*x for x in u)*h/E0))
    return out
n = 256; h = 2*math.pi/n
inv = evolve(n, 0.0, 0.95, 0.002)
for tt in (0.5, 0.8, 0.9, 0.95):
    s = min(inv, key=lambda o: abs(o[0]-tt)); print(f"2 no friction t={s[0]:.2f}: steepest slope {s[1]:7.2f}  (exact 1/(1−t) = {1/(1-s[0]):6.2f})   energy kept {s[2]:.6f}")
# a grid cannot show a slope going to infinity: near t = 1 it is resolution-limited. So check (a) where it is
# resolved (t = 0.8) it matches 1/(1−t) within 3%, (b) doubling the grid moves t = 0.95 closer to 20,
# (c) energy is kept. (v0+4: the first version demanded 8% at t = 0.95 on 256 points — wrong threshold, see WORKFLOW.)
s80 = min(inv, key=lambda o: abs(o[0]-0.8)); s95 = min(inv, key=lambda o: abs(o[0]-0.95))
inv2 = evolve(512, 0.0, 0.95, 0.002); s95b = min(inv2, key=lambda o: abs(o[0]-0.95))
print(f"  resolution: t=0.95 slope {s95[1]:.2f} on 256 points ~~> {s95b[1]:.2f} on 512 (exact 20): closing in")
ok &= abs(s80[1]*(1-s80[0]) - 1) < 0.03 and s95[1] < s95b[1] < 20 and abs(s95[2]-1) < 1e-4
# 3. with friction: slope bounded, smaller for more friction; energy only falls
prev = None
for nu in (0.02, 0.05, 0.1):
    o = evolve(n, nu, 2.0, 0.002); mx = max(x[1] for x in o); mono = all(o[k+1][2] <= o[k][2]+1e-12 for k in range(len(o)-1))
    print(f"3 friction ν={nu}: steepest slope ever {mx:6.2f}   energy never rose: {mono}   energy at t=2: {o[-1][2]:.4f}")
    ok &= mono and (prev is None or mx < prev); prev = mx
print("CARRYING TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
