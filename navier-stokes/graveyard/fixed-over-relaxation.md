# fixed-over-relaxation  (v0+24 to v0+28, replaced v0+29)
WHAT IT WAS   The lab's stream-function solve: over-relaxed Gauss–Seidel at a fixed ω = 1.85 with a fixed sweep count.
KILLED BY     The N = 192 focused run: energy 1.0045 at t = 0.3, a rise the three-stage step and the exact exchange both rule out.
CAUSE         The best ω grows toward 2 as the grid gets finer. At 1.85 and 60 sweeps, ψ at N = 192 was still far from solved, so
              energy was read against the wrong ψ. Smaller copies of the same error sat inside every focused number since v0+26.
REPLACED BY   ω = 2/(1 + 3/N), sweeps scaled with N, a converge-until-still start. Gate 33 plants the old setting as a known-bad.
WHY IT'S KEPT A fixed number that was right for the grid it was tuned on and wrong for every other. The fault showed up as a
              physics claim (a rise) before it showed up as a solver fault.
