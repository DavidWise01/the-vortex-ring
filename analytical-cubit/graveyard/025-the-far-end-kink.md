# 025 · "Smooth the ramp's far end" (v0+15, S1–S3; my recommendation from v0+14)
WHAT IT WAS: My v0+14 recommendation: the soft landing has a kink where it leaves ε_off, so a ramp smooth at both ends (cosine) should cut the ripple without the push cost.
KILLED BY: S1–S3: the cosine's ripple was 8× LARGER, its P lower, its fold larger.
CAUSE: The far-end kink sits where Δ ≈ 16000, which suppresses it. The cosine fixed a harmless kink and, to do it, landed twice as steeply (c = π²/4 vs π²/8 in g ≈ c(1 − x)²), crossing the small-gap region in 1/√2 of the time. S5 confirmed it: a soft landing compressed by √2 matches the cosine (1.34×).
REPLACED BY: a GENTLER landing, g = (1 − sin(πx/2))^1.5, approaching as (1 − x)³: ripple 18× smaller, P better, leak 60× smaller. Confirmed in the five-level model; now the default.
WHY IT'S KEPT: My recommendation pointed at the wrong end of the ramp. Asking where the gap is small found the right end.
