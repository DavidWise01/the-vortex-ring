# 037 · "W2 is certified by the four-way margin at REFINE 1 vs 8" (v0+27 call P3)
WHAT IT WAS: The call that once W2's pick carried its chain of tie verdicts, the four-way test (4 × largest move < smallest slack) would certify it.
KILLED BY: the p 3 vs p 4 link. At 8× its ΔP moved 4.9e-5, larger than the whole chain's smallest slack (1.7e-5). That move took ΔP from −7.2e-5 to −1.2e-4, AWAY from the boundary.
CAUSE: The instrument took the largest move anywhere against the smallest slack anywhere, and counted moves in both directions. L98 as proved bounds each link by its OWN slack, and counts only moves toward the boundary.
REPLACED BY: harmful() and links_stand() in tests/margins.py: each link must pass 4 × (largest harmful move) < its own slack. W2 is certified-per-link, and so is v0+15 S7.
WHY IT'S KEPT: The proof said "only the harmful direction counts" one turn before the instrument used it.
