# Calls for v0+17 (2026-12-11), written before any run. "next" = recommendation 1; item 2 runs on the second core at
# no extra wall time; item 3 is free.
Flagged first: my estimate "1536 from 1024 at t = 0.50 ... about 1.5 h" is low. Cost per 0.025 goes as N^3: 1024 took
~620 s per sample, so 1536 is ~3.4x that, ~2100 s per sample, 4 samples to t = 0.60: ~2.3 h with both cores busy.
## 1. Settle the depth
- D0 (free) depth is NOT set by the grid: across 512/768/1024 it changes far less than 1/h (h halves, depth +8%). ~85%
- D1 1536 from 1024 at t = 0.50 (sloped remap): depth at t = 0.60 within 3% of 1024's 386. ~50%
- D2 with 768/1024/1536 the depth has a limit (order 1.5-3) at t = 0.55-0.60. ~40%
- D3 1536 width at 0.60 within 2% of the 0.00428 limit fitted last turn (an out-of-sample check of that fit). ~60%
## 2. 1024 past t = 0.60, to 0.70
- P1 the width keeps thinning but its rate over 0.60-0.70 is below the 0.475-0.60 rate (3.33). ~55%
- P2 same three T* rules on the 1024 width series to 0.70: no T*. ~80%
- P3 the sheet stays resolved: width >= 8 cells (h = 0.00026) to t = 0.70. ~60%
## 3. The opposite-swirl layer
- O1 present at t = 0.40-0.60 on 768 and 1024, its strength 5-12% of the trough depth at every sample. ~60%
- O2 its strength (as a fraction of depth) does not grow over 0.45-0.60. ~50%

## Scored (appended; nothing above changed)
Runs: 1536 resumed from 1024 at t = 0.50 (sloped remap: total identical to 12 digits, width 0.006074 -> 0.006076), to
t = 0.60 in 10802 s (3.0 h; ~45 min per 0.025 alone, the 2.3 h estimate was still low). 1024 continued from its own
t = 0.60 snapshot to 0.70 (identity remap exact; 2387 s). Tables: records/depth_v0p17/.
- D0 HIT (LIT). Depth across 512 / 768 / 1024 changes by 1-6% per refinement while 1/h grows 1.50x then 1.34x.
  The peak is not set by the grid.
- D1 HIT (LIT). 1536 depth at t = 0.60: 392.9, +1.8% on 1024's 385.8.
- D2 PARTLY (AMBER). 768 / 1024 / 1536 depth limits: 0.55 -> 314.5 (order 2.72), 0.575 -> 361.1 (order 1.34, outside
  1.5-3), 0.60 -> 399.1 (order 1.88). Two of three in the asymptotic range; every limit within 0.8-2.4% of 1536.
  At 0.525 the 1024 -> 1536 step is 0.2%: converged faster than any fitted power.
- D3 MISS by 0.1 point (DEAD as written). 1536 width at 0.60 is 0.004371, 2.1% above last turn's limit 0.00428 (needed
  2%). At 0.525 / 0.55 / 0.575 it lands +0.1 / +1.1 / +0.4%. The new 768/1024/1536 limit at 0.60 is 0.00429,
  0.3% from last turn's 512/768/1024 limit: two different grid triples give the same answer.
- P1 HIT (AMBER, one grid). 1024 width rate 0.60-0.70: 2.70, down from 3.33 (0.475-0.60) and ~5.5 (0.375-0.50).
  Not every step slows (0.625 -> 0.65 ratio 0.921 vs 0.947 before), but the trend does.
- P2 HIT (LIT). Same three T* rules on the best series to 0.70 (768 to 0.45, 1024 after): no T*.
- P3 HIT (LIT). 13.1 cells across at t = 0.70.
- O1 MISS (DEAD). The opposite-sign layer is ABSENT at t <= 0.425 and grows: 3.5% of depth at 0.45, 8.2% at 0.50,
  14.5% at 0.60 (768); 1024 agrees within ~1 point. Width 0.010 -> 0.024, closing in from 0.013 to 0.008 from the
  trough centre.
- O2 MISS (DEAD). It grows every sample.
