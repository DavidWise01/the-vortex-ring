# Calls for v0+2 (2026-12-10), written before any code or search
## Radial friction (AxisSwirl v0+2, appended)
- R1 near the axis the inner neighbour pulls harder than the outer one (weights 2i/(2i-1) > 1 > 2i/(2i+1)). ~95%
- R2 the largest safe friction step is smallest right next to the axis (3/8 at i = 1, approaching 1/2 far out). ~85%
- R3 a weighted step with non-negative weights summing to at most 1 never makes a new peak. ~80%
- R4 witness: the far-away step size (1/2) used next to the axis DOES make a new valley. ~90%
## The 29 Lean blocks in pages
- At least half import Mathlib or use ℝ, so cannot compile here without it. ~75%
- Of the core-Lean ones, at least one compiles clean. ~70%
## Pages over 3 MB
- At least one page over 3 MB holds a Lean block. ~45%
- The September Quantum-Box file (md5 41fb19f4..., 11.6 MB) is somewhere in the account's repos. ~35%

## SCORED after the runs (appended; calls above untouched)
- R1 HIT · R2 HIT (3/8 at i = 1, 15/32, 35/72 ... all below 1/2) · R3 HIT · R4 HIT (stepHalf 0 1 0 = -1 < 0)
- ...but R4's first wording ("start of blow-up") was WRONG and is retracted: the explicit scheme stays stable up to κ ≈ 0.5004
  near the axis, same as plain heat. The axis costs the no-new-peak guarantee between 3/8 and 1/2, not stability.
- Half need Mathlib: HIT (36 of 56 blocks)
- At least one core-Lean block compiles clean: MISS (0 of 20; 12 cut/malformed text, 5 undefined names,
  2 proofs that do not go through, 1 missing instance)
- A page over 3 MB holds Lean: MISS (30 pages over 3 MB, 0 hold Lean)
- The September file is in the repos: MISS (md5 41fb19f4... matches nothing in 2,181 repos)
