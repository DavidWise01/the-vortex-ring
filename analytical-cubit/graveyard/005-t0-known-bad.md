# 005 · the t = 0 known-bad that used the lower-singlet J  (died 2026-12-15, v0+2)
WHAT IT WAS   N7: with tunnelling off, tilt noise should smear nothing; computed with J(ε) = ε/2 + √(ε²/4 + 2t²).
KILLED BY     the check itself: the visibility differed between noise levels.
CAUSE         at t = 0 that formula is max(ε, 0): for tilt > 0 it silently jumps to the (0,2) singlet, a different
              state. With no tunnelling the one-per-dot singlet's J is exactly 0 at every tilt.
REPLACED BY   J ≡ 0 for t = 0 in the known-bad.
WHY IT'S KEPT a closed form valid for t > 0 was carried to t = 0 without asking which branch it names.
