# Addendum to VERDICT.md (v0+19, 2026-12-11). The verdict itself is unchanged; this records what came after it.
- Everything VERDICT.md says about t ≤ 0.70 stands.
- One sentence in it is now wrong and is RETRACTED: "at 2.7 per unit time, a 1024 grid runs out of cells near
  t ≈ 1.25". The rate did not stay at 2.7. On 1024 it rose to ~10 per unit time by t = 0.775-0.80, and both grids lost
  resolution: 768 by t ≈ 0.80, 1024 by about 0.80-0.825 (grid-scale zigzag share rising past 0.04-0.06).
- Past t = 0.70 the two grids part ways (30% apart in width by 0.80). The late acceleration is seen only where the
  grids disagree and resolution is failing, so it cannot yet be told apart from a resolution effect. A late-window
  power-law fit on 1024 alone gives T* ≈ 0.835; it fails the pre-set rules (one point moves it 0.09; 768 disagrees).
- "Shows no sign of a finite-time collapse" is true of t ≤ 0.70 and NOT established for 0.70-0.80. What happens there
  is open, and needs a finer grid started at t ≈ 0.70.
