# Calls for v0+23 (2026-12-11), written before any run, page or proof
Flagged first: my "6-8 h" for 2048 0.80-0.85 is high by the same N³ rule that set it: 1536 took ~2700-3100 s per 0.025,
×(2048/1536)³ = ×2.37 → ~6400-7400 s per 0.025, so 0.05 is ~3.6-4.1 h, plus the hand-off. Called: under 5 h.
## 1. Second verdict, frozen at t = 0.82 — records/verdict_v0p23/VERDICT_082.md, scoped like the first.
## 2. 2048 from the 1536 state at 0.80, to 0.85, read at the peak every 0.005
- G1 hand-off keeps the total to 12 digits and moves the peak width by < 1%. ~70%
- G2 2048 and 1536 depth agree within 3% at every shared time 0.805-0.82. ~60%
- G3 2048 depth growth rate over 0.80-0.85 stays below 4 (the slowing continues). ~55%
- G4 2048 zigzag share stays ≤ 0.04 to 0.85. ~50%
- G5 the main sheet is still one piece above half its peak at 0.85. ~60%
- G6 fixed rules on 1/depth with 2048 appended: no T*. ~75%
## 3. Lean: non-rising window rates cannot fit a finite-time blow-up
Model: a growth law's log-depth slope per window. For a power-law blow-up D = A (T* − t)^(−β), the slope over any
later window is LARGER than over an earlier one (it rises toward T*). So a sequence of window slopes that never rises
contradicts any such law. Formalised on whole-number slopes: a blow-up model forces strictly rising slopes; the
measured slopes 74 > 44 > 32 (×10) are not rising; hence no blow-up law fits them. Known-bad: "74, 44, 32 is rising".
- L1 compiles, 0 outside the basics; known-bad 2 errors. ~85%

## Scored (appended; nothing above changed)
- V (item 1) DONE: records/verdict_v0p23/VERDICT_082.md, frozen.
- L1 HIT (LIT). NoBlowupFit: one power-law blow-up D = A(T*−t)^(−β) gives a log-growth rate that never falls between
  two windows; the measured falling depth rates 74 > 44 > 32 (×10) fit no such law, for any T* and β. KnownBad13: 2 errors.
2048 (item 2): the run was STOPPED by the workspace pausing after its first sample (t = 0.805, 1635 s). Not restarted:
the remaining 0.805-0.85 costs ~3.7 h more, and a run only survives while this conversation is actively waiting on it.
- G1 MISS (DEAD). Hand-off: total kept to 12 digits, depth −0.09%, but the peak width moved 0.002318 → 0.002210 (−4.7%,
  needed < 1%) and energy −4.0e-4 relative. Sharp sheets lose more in a sloped remap than smooth ones.
- G2 one shared time only (AMBER): at 0.805, 2048 depth 797.0 vs 1536 796.7 (+0.05%); width 0.001536 vs 0.001548 (−0.8%).
- G3, G4, G5, G6: not tested (run stopped).
