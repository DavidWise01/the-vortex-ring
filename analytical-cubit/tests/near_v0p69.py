#!/usr/bin/env python3
"""v0+69: z3 checks the cleared form Lean's Near uses. within loosened by K = k/q, at rel = R/D, T = A + 10·R, probed at (1 + ε)·edge
with ε = e/f: within holds exactly when T·((f + e)·q·D) ≤ T·(f·k·D + e·k·R) (L229). For T > 0 that equals the rule
(f + e)·q·D ≤ f·k·D + e·k·R, and the rule equals K·(1 − rel) ≥ (1 + ε)·(1 − K·rel) over the rationals. Then the three cases of the
calls, in exact fractions."""
import sys, z3
from fractions import Fraction as F
A0, R0, D0, k0, q0, e0, f0 = z3.Ints("A R D k q e f"); Ar, Rr, Dr, kr, qr, er, fr = [z3.ToReal(x) for x in (A0, R0, D0, k0, q0, e0, f0)]
dom = z3.And(D0 > 0, A0 >= 0, R0 >= 0, R0 < D0, q0 > 0, k0 >= 0, f0 > 0, e0 >= 0)
ab, rl, K, eps = Ar / Dr, Rr / Dr, kr / qr, er / fr; tol = ab + rl * 10; edge = tol / (1 - rl); x = 10 + (1 + eps) * edge
within = z3.If(x - 10 >= 0, x - 10, 10 - x) <= K * (ab + rl * z3.If(x >= 10, x, 10))
T = A0 + 10 * R0
cleared = T * ((f0 + e0) * q0 * D0) <= T * (f0 * k0 * D0 + e0 * k0 * R0)
rule = (f0 + e0) * q0 * D0 <= f0 * k0 * D0 + e0 * k0 * R0
res = []
for name, extra, a, b in (("the probe's within against the cleared form", [], within, cleared), ("the cleared form against the rule, T > 0", [T > 0], cleared, rule),
                          ("the rule against K·(1 − rel) ≥ (1 + ε)·(1 − K·rel)", [], rule, K * (1 - rl) >= (1 + eps) * (1 - K * rl))):
    s = z3.Solver(); s.set("timeout", 120000); s.add(dom, *extra, a != b); res.append((name, str(s.check())))
r = lambda K, rel, e: K * (1 - rel) >= (1 + e) * (1 - K * rel)
cases = [("ε = 1/5, a tenth, rel = 1/2", r(F(11, 10), F(1, 2), F(1, 5)), True), ("ε = 2/9, a tenth, rel = 1/2 (equality)", r(F(11, 10), F(1, 2), F(2, 9)) and F(11, 10) * F(1, 2) == F(11, 9) * F(9, 20), True),
         ("ε = 1/5, a tenth, rel = 0", r(F(11, 10), F(0), F(1, 5)), False), ("ε = 1/4, a tenth, rel = 1/2", r(F(11, 10), F(1, 2), F(1, 4)), False)]
ok = all(v == "unsat" for _, v in res) and all(g == w for _, g, w in cases)
print(f"NEAR CLEARING v0+69: {'PASS' if ok else 'FAIL'} · " + " · ".join(f"{n}: {'equal' if v == 'unsat' else v}" for n, v in res)
      + " · exact: " + " · ".join(f"{n} caught {g} (called {w})" for n, g, w in cases)); sys.exit(0 if ok else 1)
