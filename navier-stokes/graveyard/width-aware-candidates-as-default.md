# width-aware-candidates-as-default  (proposed v0+36, refused by the runs v0+37)
WHAT IT WAS   The plan to make the exact-for-quadratics candidates (Lean WidthAware/WenoBlend) the default on stretched grids once
              the smoothness indicators were rebuilt from the widths too.
KILLED BY     B2–B4 and the split test. Width-aware indicators moved the counts only 3–7% (81 → 77, 150 → 140, 120 → 116). Swapping
              only the candidates back to equal-spacing, keeping width-aware linear weights, took focused Γ WENO5 from 145 to 0.
CAUSE         Not established. What is measured: the energy step-ups follow the candidates, not the weights or the indicators.
REPLACED BY   "Width weights only" as the lab default (0 step-ups on all three grids at N = 96), gate 40.
WHY IT'S KEPT The candidates are correct (gate 39, Lean WenoBlend) and still in the lab as "Width-aware (exact)". Correct and
              default turned out to be different questions.
