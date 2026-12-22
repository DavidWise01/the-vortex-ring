#!/usr/bin/env python3
"""v0+68: z3 checks the cleared form Lean's Loose uses. within loosened by K = k/q, at rel = R/D, T = A + 10·R: the outside probe's move
1.25 × the edge is within exactly when T·(5·q·D + 4·(k·R)) ≤ T·(4·k·D + k·R + 4·(k·R)) (L226). Also: for T > 0 that equals the rule
5·q·D ≤ 4·k·D + k·R, and the rule equals K·(1 − rel) ≥ 1.25·(1 − K·rel) over the rationals."""
import sys, z3
A0, R0, D0, k0, q0 = z3.Ints("A R D k q"); Ar, Rr, Dr, kr, qr = [z3.ToReal(x) for x in (A0, R0, D0, k0, q0)]
dom = z3.And(D0 > 0, A0 >= 0, R0 >= 0, R0 < D0, q0 > 0, k0 >= 0)
ab, rl, K = Ar / Dr, Rr / Dr, kr / qr; tol = ab + rl * 10; edge = tol / (1 - rl); x = 10 + 1.25 * edge
within = z3.If(x - 10 >= 0, x - 10, 10 - x) <= K * (ab + rl * z3.If(x >= 10, x, 10))
T = A0 + 10 * R0
cleared = T * (5 * q0 * D0 + 4 * (k0 * R0)) <= T * (4 * k0 * D0 + k0 * R0 + 4 * (k0 * R0))
rule = 5 * q0 * D0 <= 4 * k0 * D0 + k0 * R0
res = []
for name, extra, a, b in (("the probe's within against the cleared form", [], within, cleared), ("the cleared form against the rule, T > 0", [T > 0], cleared, rule),
                          ("the rule against K·(1 − rel) ≥ 1.25·(1 − K·rel)", [], rule, K * (1 - rl) >= 1.25 * (1 - K * rl))):
    s = z3.Solver(); s.set("timeout", 60000); s.add(dom, *extra, a != b); res.append((name, str(s.check())))
ok = all(v == "unsat" for _, v in res)
print(f"LOOSE CLEARING v0+68: {'PASS' if ok else 'FAIL'} · " + " · ".join(f"{n}: {'equal' if v == 'unsat' else v}" for n, v in res)); sys.exit(0 if ok else 1)
