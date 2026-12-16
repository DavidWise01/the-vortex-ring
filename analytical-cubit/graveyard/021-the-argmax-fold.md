# 021 · The argmax fold (v0+9 to v0+11; caught v0+12, G0)
WHAT IT WAS: "The fold" measured as the argmax of a 2-unit grid plus a ±1 bounded refine. That gave 28.75, 25.42, 25.31, 17.67 and others.
KILLED BY: G0: the exact 3-level model and the five-level model give IDENTICAL P(f) point for point, yet their "peaks" differed by 1.28. A fine scan showed the top is flat and rippled (rms 3e-5), so the argmax lands on whichever ripple crest is nearest.
CAUSE: I measured a location on a flat, rippled maximum with a method that only finds local tops.
REPLACED BY: the vertex of a quadratic fitted over ±10 around the grid max (R0: 27.52 on the 2-unit grid vs 27.50 on the fine one). Every earlier stamp survives re-measurement.
WHY IT'S KEPT: Three turns of numbers had ±1.3 of noise I didn't know about, and two of my "mechanism" stories (graveyard 018, 020) were partly built on it.
