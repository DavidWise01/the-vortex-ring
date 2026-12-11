# Calls for v0+22 (2026-12-11), written before any count, fit or proof
## 1. Count and track the strips (1536 snapshots: 0.725-0.80 every 0.025, 0.8025-0.82 every 0.0025)
Strip = a local maximum of |eta| in the lower ring, at least 50% of that sample's peak, at least 0.004 from any stronger
one (so grid-scale ripples on one strip don't count twice). Width = half-depth width through it along its own Hessian axis.
Linked sample to sample by nearest position (≤ 0.006 apart). Gate: 3 planted strips → 3; one strip + grid-scale
noise → 1; two strips 0.002 apart (closer than the merge distance) → 1 (the known limit, stated).
- K1 the count at 0.725 is 1 or 2 and grows to ≥ 4 by 0.82. ~60%
- K2 the strip that is strongest at 0.805 is already present (≥ 50% of peak) at 0.80. ~70%
- K3 every tracked strip still has width ≥ 5 cells (≥ 0.0011) at the sample where it is strongest. ~50%
## 2. Depth with the same three fixed rules
Depth grows, so the quantity fitted is 1/depth (it shrinks; a finite-time blow-up of depth is 1/depth → 0 by a power
law). Same window (t ≥ 0.35), same three rules; (c) compares the 1024 series and the 1536 series.
- D1 no T* passes on 1/depth. ~75%
- D2 the exponential growth rate of depth over 0.70-0.82 is below 4. ~55%
## 3. Lean: a counting cap
Strips as disjoint intervals of width ≥ w side by side in a section of length L: n·w ≤ L. Fed with the measured spread
and a 5-cell minimum resolvable width it caps what 1536 can resolve.
- C1 compiles, 0 outside the basics; known-bad 2 errors. ~85%

## Scored (appended; nothing above changed)
✓ caught by a control, before any real count: the first strip counter (separated local maxima) counted 25-33 "strips"
on every 1536 snapshot. They were beads along ONE ridge crest — the sheet's crest is so flat (all within 1-2% of the
peak along its length) that maxima pop up every few cells along it. A planted long ridge with a 2% rippled crest now
gives 7 to that counter and 1 to the replacement (gate step 27). Replacement: a strip is a separate connected piece
of {|eta| ≥ 50% of the peak}. That also retracts v0+21's "8 local maxima → the sheet is breaking into strips".
- K1 MISS (DEAD as written). Pieces ≥ 50% of the peak: 3, 4, 3, 1, 4, 2, 3, 4, 3, 4, 5, 4 over 0.725-0.82. But the
  main sheet is ONE piece at every sample. The others are separate, weaker structures (51-60% of the peak): one near
  r 0.71, z 0.42 (to 0.81) and, from 0.8025, a broad one near r 0.82, z 0.24 (width 0.010-0.022).
- K2 HIT (LIT). The strongest point at 0.805 sits on the same piece as at 0.80. The "hops" of v0+21 are the maximum
  sliding along one flat crest, not jumps between strips.
- K3 HIT (LIT). The main sheet at its strongest: width 0.00147-0.00259 (≥ 6 cells of 0.00023) at every sample.
- D1 HIT (LIT). Same three rules on 1/depth: no T* on the 1024 series (to 0.80) or the 1536 series (to 0.82); the
  power law runs to the scan edge, the exponential fits better on both.
- D2 HIT (LIT). Depth growth rate 0.70-0.82: 3.15 (1024), 3.22 (1536). It FALLS: 7.39 (0.375-0.50), 4.36 (0.50-0.70),
  ~3.2 (0.70-0.82). Growth that blows up in finite time would rise.
- C1 HIT (LIT). StripCount: n side-by-side strips of width ≥ w ending by L need n·w ≤ L; 1536's finest radial band is
  426 cells, so at most 85 five-cell strips. KnownBad12: 2 errors.
