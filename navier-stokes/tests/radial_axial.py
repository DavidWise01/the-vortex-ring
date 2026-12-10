"""v0+3: friction across the radius AND up the height, explicit step, Γ = r·u_θ on an (r, z) grid.
Γ_t = ν (Γ_rr − Γ_r / r + Γ_zz). Cells i = 1..N in r (i = 0 is the axis, Γ = 0), j = 1..M in z, ends held at 0.
Exit 0 only if every check passes AND the known-bad is caught."""
from fractions import Fraction as F
import random, sys
ok = True
def say(s): print(s)

# 1. exact safe step per radius: κ_safe(i) = 1 / (wIn + wOut + 2)
def wts(i): return F(2*i, 2*i-1), F(2*i, 2*i+1)
safe = []
for i in range(1, 2001):
    a, b = wts(i); k = 1 / (a + b + 2); safe.append(k)
    par = 1 / (1/F(4*i*i-1, 8*i*i) + 1/F(1, 2))          # parallel rule: radial limit with height limit
    if k != par or k != F(4*i*i-1, 16*i*i-2): ok = False
say(f"1 safe step at i=1,2,3: {safe[0]}, {safe[1]}, {safe[2]}   min over 2000 radii = {min(safe)}   all < 1/4: {all(k < F(1,4) for k in safe)}")
say(f"  parallel rule 1/κ = 1/κ_radial + 1/κ_height exact at all 2000 radii: {ok}")
if min(safe) != F(3,14) or not all(k < F(1,4) for k in safe): ok = False

def step(G, k, N, M):
    H = [[0.0]*(M+2) for _ in range(N+2)]
    for i in range(1, N+1):
        a, b = 2*i/(2*i-1), 2*i/(2*i+1)
        for j in range(1, M+1):
            c = G[i][j]
            H[i][j] = c + k*(a*(G[i-1][j]-c) + b*(G[i+1][j]-c) + (G[i][j+1]-c) + (G[i][j-1]-c))
    return H
def run(k, N=16, M=16, T=400, seed=1, spike=False):
    R = random.Random(seed); G = [[0.0]*(M+2) for _ in range(N+2)]
    for i in range(1, N+1):
        for j in range(1, M+1): G[i][j] = (1.0 if (spike and i == 1 and j == M//2) else (0.0 if spike else R.random()))
    lo = hi = 0.0; peak = 0.0
    for _ in range(T):
        G = step(G, k, N, M); v = [G[i][j] for i in range(1, N+1) for j in range(1, M+1)]
        lo = min(lo, min(v)); hi = max(hi, max(v)); peak = max(peak, max(abs(x) for x in v))
    return lo, hi, peak
# 2. monotone at 3/14: a spike next to the axis never goes negative
lo, hi, _ = run(3/14, spike=True); say(f"2 κ = 3/14, spike at the axis: lowest {lo:.3e}  highest {hi:.3f}  (must stay in [0, 1])")
if lo < -1e-12 or hi > 1 + 1e-12: ok = False
# 3. KNOWN-BAD: κ = 1/4 (the far-away 2D step) next to the axis must make a new valley
lo, _, _ = run(0.25, spike=True, T=1); say(f"3 KNOWN-BAD κ = 1/4 at the axis: lowest {lo:.4f}  (must be < 0: a new valley)")
if not lo < 0: ok = False
# 4. stability: bisect the step at which random data stops decaying
def grows(k): return run(k, N=12, M=12, T=600, seed=7)[2] > 10
a, b = 0.2, 0.4
for _ in range(14):
    m = (a+b)/2
    if grows(m): b = m
    else: a = m
say(f"4 stability limit (bisect, 12x12, 600 steps): κ ≈ {a:.4f}   [3/14 = {3/14:.4f}, 1/4 = 0.2500]")
if not (3/14 < a < 0.27): ok = False
say("RADIAL+AXIAL TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
