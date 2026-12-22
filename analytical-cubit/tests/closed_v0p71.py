#!/usr/bin/env python3
"""v0+71: z3 checks the closed form Lean's Closed uses (L236). Over integers with 0 < f, 0 ≤ e, 0 < q, 0 < D, 0 ≤ R < D, 0 ≤ k: the rule
(f + e)·q·D ≤ f·k·D + e·k·R equals (f + e)·q·D ≤ k·(f·D + e·R), and over the reals that equals K ≥ (1 + ε)/(1 + ε·rel), with K = k/q,
ε = e/f, rel = R/D. Then the threshold at a tenth for the calls' cases, in exact fractions."""
import sys, z3
from fractions import Fraction as F
e, f, k, q, R, D = z3.Ints("e f k q R D"); er, fr, kr, qr, Rr, Dr = [z3.ToReal(x) for x in (e, f, k, q, R, D)]
dom = z3.And(f > 0, e >= 0, q > 0, D > 0, R >= 0, R < D, k >= 0)
rule = (f + e) * q * D <= f * k * D + e * k * R; closed = (f + e) * q * D <= k * (f * D + e * R)
K, eps, rel = kr / qr, er / fr, Rr / Dr; thr = K >= (1 + eps) / (1 + eps * rel)
res = []
for name, a, b in (("the rule against the closed form", rule, closed), ("the closed form against K ≥ (1 + ε)/(1 + ε·rel)", closed, thr)):
    s = z3.Solver(); s.set("timeout", 120000); s.add(dom, a != b); res.append((name, str(s.check())))
T = lambda ep, rl: (1 + ep) / (1 + ep * rl)
cases = [("ε = 2/9, rel = 1/2", T(F(2, 9), F(1, 2)), F(11, 10)), ("ε = 1/5, rel = 1/2", T(F(1, 5), F(1, 2)), F(12, 11)), ("ε = 1/5, rel = 0", T(F(1, 5), F(0)), F(6, 5))]
ok = all(v == "unsat" for _, v in res) and all(t == w for _, t, w in cases)
print(f"CLOSED v0+71: {'PASS' if ok else 'FAIL'} · " + " · ".join(f"{n}: {'equal' if v == 'unsat' else v}" for n, v in res) + " · the threshold K*: "
      + " · ".join(f"{n} K* = {t} ({float(t):.4f}), a tenth caught {F(11, 10) >= t}" for n, t, _ in cases)); sys.exit(0 if ok else 1)
