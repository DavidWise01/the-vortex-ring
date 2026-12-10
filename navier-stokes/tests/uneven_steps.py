"""v0+4: radius + height friction with UNEVEN steps. ρ = Δr/Δz, κ = νΔt/Δr². Height neighbours pull ρ² each.
Exit 0 only if every check passes AND the known-bad is caught."""
from fractions import Fraction as F
import random, sys
ok = True
RHOS = [F(1,4), F(1,2), F(2,3), F(1), F(3,2), F(2), F(4)]
# 1. exact: safe step = 1/(wIn+wOut+2ρ²) = reciprocal sum of the two one-direction limits, all i, all ρ
bad = 0
for rho in RHOS:
    for i in range(1, 801):
        a, b = F(2*i, 2*i-1), F(2*i, 2*i+1)
        k = 1/(a+b+2*rho*rho); kr = F(4*i*i-1, 8*i*i); kz = 1/(2*rho*rho)
        if k != 1/(1/kr + 1/kz): bad += 1
        if i == 1 and k != F(3)/(8+6*rho*rho): bad += 1
print(f"1 reciprocal-sum rule and the axis formula 3/(8+6ρ²): {7*800} cases, {bad} failures")
ok &= bad == 0
print("  axis safe step by ρ:", "  ".join(f"ρ={r}: {F(3)/(8+6*r*r)}" for r in RHOS))
# 2. limits: ρ -> 0 gives 3/8; large ρ tracks the height limit 1/(2ρ²)
small = F(3)/(8+6*F(1,1000)**2); big = (F(3)/(8+6*F(1000)**2)) / (1/(2*F(1000)**2))
print(f"2 ρ = 1/1000: {float(small):.6f} (3/8 = 0.375)   ρ = 1000: ratio to height limit {float(big):.6f} (→ 1)")
ok &= abs(float(small) - 0.375) < 1e-5 and abs(float(big) - 1) < 1e-5
def run(k, rho, N=12, M=14, T=300, spike=True, seed=3):
    R = random.Random(seed); p = float(rho*rho)
    G = [[0.0]*(M+2) for _ in range(N+2)]
    for i in range(1, N+1):
        for j in range(1, M+1): G[i][j] = (1.0 if (i == 1 and j == M//2) else 0.0) if spike else R.random()
    lo = 0.0; peak = 0.0
    for _ in range(T):
        H = [[0.0]*(M+2) for _ in range(N+2)]
        for i in range(1, N+1):
            a, b = 2*i/(2*i-1), 2*i/(2*i+1)
            for j in range(1, M+1):
                c = G[i][j]; H[i][j] = c + k*(a*(G[i-1][j]-c) + b*(G[i+1][j]-c) + p*(G[i][j+1]-c) + p*(G[i][j-1]-c))
        G = H; v = [G[i][j] for i in range(1, N+1) for j in range(1, M+1)]
        lo = min(lo, min(v)); peak = max(peak, max(abs(x) for x in v))
    return lo, peak
# 3. at the safe step: no new dent, for every ρ; KNOWN-BAD: 1.05 × safe step makes one
for rho in [F(1,2), F(2)]:
    ks = float(F(3)/(8+6*rho*rho)); lo, _ = run(ks, rho, T=200); lo2, _ = run(ks*1.05, rho, T=1)
    print(f"3 ρ={rho}: safe step {ks:.4f} lowest {lo:.2e} (must be ≥ 0)   KNOWN-BAD 1.05× lowest {lo2:.2e} (must be < 0)")
    ok &= lo >= -1e-12 and lo2 < 0
# 4. stability: bisect vs plain-heat 1/(2+2ρ²)
for rho in [F(1,2), F(2)]:
    lo_, hi_ = 0.05, 0.9
    for _ in range(14):
        m = (lo_+hi_)/2
        if run(m, rho, N=10, M=10, T=500, spike=False)[1] > 10: hi_ = m
        else: lo_ = m
    pred = 1/(2+2*float(rho*rho)); safe = float(F(3)/(8+6*rho*rho))
    print(f"4 ρ={rho}: stability ≈ {lo_:.4f}   plain heat 1/(2+2ρ²) = {pred:.4f}   safe step {safe:.4f}")
    ok &= abs(lo_ - pred) / pred < 0.03 and safe < lo_
print("UNEVEN STEPS TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
