# 001 · the C6 range [0.04, 0.08]  (died 2026-12-15, v0)

WHAT IT WAS   my call that the depolarising break-even of the 7-qubit code lies in [0.04, 0.08].
KILLED BY     exact enumeration of all 16,384 error patterns: p* = 0.08108.
CAUSE         I counted the leading term as 2 × 21 × (2p/3)², treating X and Z failures as separate
              events. A Y error is ONE event that hits both. The true count is 147 (p/3)² ≈ 16.3 p².
REPLACED BY   the measured value 0.08108, held by gate check 4 to ±1e-4.
WHY IT'S KEPT the reasoning error is general: correlated X/Z parts get double-counted whenever the two
              halves of a CSS code are scored as if independent.
