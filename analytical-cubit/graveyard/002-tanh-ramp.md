# 002 · the tanh ramp  (died 2026-12-15, v0+1)
WHAT IT WAS   ε(s) = e0 + (e1−e0)·½(1+tanh((s−3τ)/τ)) on [0, 6τ].
KILLED BY     call B5: 5.5% leaked into the upper charge state.
CAUSE         tanh(3) = 0.995, so the ramp stopped about 1 unit short of e1 and the next segment jumped the rest, at
              the anticrossing, where a jump of 1 is not small against a gap of 2.8.
REPLACED BY   a cosine ramp that lands exactly with zero slope; then the constant-adiabaticity (arctan) ramp.
WHY IT'S KEPT a smooth function cut at a finite window is not smooth at the cut.
