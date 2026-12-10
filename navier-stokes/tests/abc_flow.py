"""ABC flow test (v0+1, 2026-12-10). The exact decaying Arnold–Beltrami–Childress flow on the periodic box T³
(the same model as quanta ADA-159R: A = B = C = 1, every axis shifted by −π/4, density 1, pressure −|u|²/2):
    u(x, t) = e^(−νt) · (sin z' + cos y', sin x' + cos z', sin y' + cos x'),   x' = x − π/4 (each axis)
It solves the unforced Navier–Stokes equations exactly. Here the PDE residual
    R = u_t + (u·∇)u + ∇p − νΔu       and the divergence ∇·u
are computed with centred finite differences of step h at fixed random points. For an exact solution both
must vanish like h² (each halving of h divides them by 4). Known-bad: the same flow decaying twice too fast,
e^(−2νt), is NOT a solution; its residual must stay large as h shrinks. Pure python, no libraries."""
import math, random, sys
NU = 0.05; S = -math.pi / 4
def U(x, y, z, t, rate=1.0):
    e = math.exp(-rate * NU * t); X, Y, Z = x + S, y + S, z + S
    return (e * (math.sin(Z) + math.cos(Y)), e * (math.sin(X) + math.cos(Z)), e * (math.sin(Y) + math.cos(X)))
def P(x, y, z, t, rate=1.0):
    u = U(x, y, z, t, rate); return -0.5 * (u[0] ** 2 + u[1] ** 2 + u[2] ** 2)
def residual(pt, h, rate):
    x, y, z, t = pt; f = lambda dx, dy, dz, dt: U(x + dx, y + dy, z + dz, t + dt, rate)
    p = lambda dx, dy, dz: P(x + dx, y + dy, z + dz, t, rate)
    u0 = f(0, 0, 0, 0); E = [(h, 0, 0), (0, h, 0), (0, 0, h)]
    du = [[(f(*e, 0)[c] - f(*[-q for q in e], 0)[c]) / (2 * h) for e in E] for c in range(3)]   # du[c][k] = ∂u_c/∂x_k
    lap = [sum((f(*e, 0)[c] - 2 * u0[c] + f(*[-q for q in e], 0)[c]) / h ** 2 for e in E) for c in range(3)]
    ut = [(f(0, 0, 0, h)[c] - f(0, 0, 0, -h)[c]) / (2 * h) for c in range(3)]
    gp = [(p(*e) - p(*[-q for q in e])) / (2 * h) for e in E]
    R = max(abs(ut[c] + sum(u0[k] * du[c][k] for k in range(3)) + gp[c] - NU * lap[c]) for c in range(3))
    D = abs(du[0][0] + du[1][1] + du[2][2])
    return R, D
def sweep(rate):
    random.seed(159); pts = [(random.uniform(0, 6.3), random.uniform(0, 6.3), random.uniform(0, 6.3), random.uniform(0, 2)) for _ in range(300)]
    out = []
    for h in (0.1, 0.05, 0.025, 0.0125):
        rs = [residual(q, h, rate) for q in pts]; out.append((h, max(r for r, _ in rs), max(d for _, d in rs)))
    return out
ok = True
good = sweep(1.0)
for h, R, D in good: print(f"exact   h={h:<7} residual={R:.3e}  divergence={D:.3e}")
ratios = [good[i][1] / good[i + 1][1] for i in range(3)]
print("exact   residual ratio per halving:", [round(r, 3) for r in ratios])
if not all(3.8 <= r <= 4.2 for r in ratios): ok = False; print("FAIL: exact solution is not second order")
if not (good[-1][2] < 1e-4): ok = False; print("FAIL: divergence does not vanish")
per = max(abs(a - b) for a, b in zip(U(0.3, 1.1, 2.2, 0.7), U(0.3 + 2 * math.pi, 1.1 + 2 * math.pi, 2.2 + 2 * math.pi, 0.7)))
print(f"periodic box: |u(x + 2π) − u(x)| = {per:.1e}"); ok &= per < 1e-12
bad = sweep(2.0)
print("known-bad (decays twice too fast) residual:", [f"{R:.3e}" for _, R, _ in bad])
if not (bad[-1][1] > 1e-2 and bad[-1][1] > 0.5 * bad[0][1]): ok = False; print("FAIL: the known-bad was not caught")
print("ABC TEST:", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
