"""v0+5: shocks. Burgers u_t + (u²/2)_x = 0 on a ring, no friction at all.
SHOCK-CAPTURING flux at each face: F = (f(a) + f(b))/2 − (s/2)(b − a), s = max(|a|, |b|), f(u) = u²/2
(upwind-biased; it adds just enough rubbing exactly where the wave is steep). Flux form: u_i -= dt/h (F_{i+½} − F_{i−½}).
Exit 0 only if every check passes AND the known-bads are caught."""
import math, sys
ok = True
f = lambda u: u*u/2
def F(a, b): s = max(abs(a), abs(b)); return (f(a)+f(b))/2 - s/2*(b-a)
def step_capture(u, lam):
    n = len(u); Fs = [F(u[i], u[(i+1) % n]) for i in range(n)]
    return [u[i] - lam*(Fs[i]-Fs[i-1]) for i in range(n)]
def step_skew(u, lam):          # the v0+4 energy-neutral form, frictionless (known-bad past the cliff), RK2 for stability
    n = len(u)
    def r(v): return [-(v[i]*(v[(i+1) % n]-v[i-1]) + v[(i+1) % n]**2 - v[i-1]**2)/6 for i in range(n)]
    k1 = r(u); m = [a+lam/2*b for a, b in zip(u, k1)]; k2 = r(m); return [a+lam*b for a, b in zip(u, k2)]
def step_nonflux(u, lam):       # KNOWN-BAD: upwind u·u_x, not in flux form
    n = len(u); return [u[i] - lam*u[i]*((u[i]-u[i-1]) if u[i] > 0 else (u[(i+1) % n]-u[i])) for i in range(n)]
TV = lambda u: sum(abs(u[(i+1) % len(u)]-u[i]) for i in range(len(u)))
def run(step, n, T, cfl=0.4):
    h = 2*math.pi/n; u = [math.sin(i*h) for i in range(n)]; t = 0; dt = cfl*h; lam = dt/h
    mx0, mn0, tv, E0, S0 = max(u), min(u), TV(u), sum(x*x for x in u)*h, sum(u)*h
    tv_up = new_ext = 0; Es = []
    while t < T-1e-12:
        u = step(u, lam); t += dt; tvn = TV(u)
        tv_up += tvn > tv + 1e-9; tv = tvn; new_ext += (max(u) > mx0+1e-9) or (min(u) < mn0-1e-9); Es.append((t, sum(x*x for x in u)*h/E0))
    return u, tv_up, new_ext, Es, abs(sum(u)*h-S0)
u, tvu, ne, Es, ds = run(step_capture, 256, 2.0)
e = lambda tt: min(Es, key=lambda o: abs(o[0]-tt))[1]
print(f"1 shock-capturing, sin x to t = 2: total variation rose {tvu} times, new peaks/dents {ne} (both must be 0), total u drift {ds:.1e}")
print(f"  energy kept: t=0.5 {e(0.5):.4f}  t=1 {e(1.0):.4f}  t=1.5 {e(1.5):.4f}  t=2 {e(2.0):.4f}   (falls at the shock, after t = 1)")
ok &= tvu == 0 and ne == 0 and ds < 1e-12 and e(2.0) < e(1.0) - 0.02
u2, _, _, Es2, _ = run(step_capture, 512, 2.0); e2 = min(Es2, key=lambda o: abs(o[0]-2))[1]
def exact_E(t, n=20000):
    # exact: follow each bit of water on its straight path x = ξ + t·sin ξ (u = sin ξ) up to the shock at x = π
    a_, b_ = 0.0, (math.acos(-1/t) if t > 1 else math.pi); g = lambda xi: xi + t*math.sin(xi) - math.pi
    if g(b_) < 0: xs = math.pi
    else:
        for _ in range(80):
            m = (a_+b_)/2; a_, b_ = (m, b_) if g(m) < 0 else (a_, m)
        xs = a_
    d = xs/n; return 2*sum(math.sin((k+.5)*d)**2*(1+t*math.cos((k+.5)*d))*d for k in range(n))/math.pi
ex = exact_E(2.0)
print(f"  energy kept at t=2: exact {ex:.4f} · 256 points {e(2.0):.4f} · 512 points {e2:.4f} (gap must shrink, 512 within 1%)")
ok &= abs(e2-ex) < abs(e(2.0)-ex) and abs(e2-ex) < 0.01
_, tvu_s, ne_s, _, _ = run(step_skew, 256, 2.0, cfl=0.2)
print(f"2 KNOWN-BAD frictionless skew form, same wave: total variation rose {tvu_s} times, new peaks/dents {ne_s} (must be > 0: the ringing)")
ok &= tvu_s > 0 and ne_s > 0
# 3. a step 1 -> 0 (and back 0 -> 1 elsewhere): the jump should travel at (f(1) − f(0)) / (1 − 0) = 1/2
def shock_pos(step, n=400, T=4.0):
    L = 20.0; h = L/n; u = [1.0 if 2.0 <= i*h < 8.0 else 0.0 for i in range(n)]; lam = 0.4; t = 0
    while t < T-1e-12: u = step(u, lam); t += lam*h
    for i in range(int(8.0/h)-5, n-1):
        if u[i] >= 0.5 > u[i+1]: return (i+0.5)*h
    return float('nan')
xc = shock_pos(step_capture); xn = shock_pos(step_nonflux)
print(f"3 step 1 -> 0 starting at x = 8, after t = 4: flux form at {xc:.2f} (exact 8 + 4/2 = 10.00)   KNOWN-BAD non-flux at {xn:.2f} (frozen)")
ok &= abs(xc-10.0) < 0.15 and abs(xn-8.0) < 0.15
print("SHOCK TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
