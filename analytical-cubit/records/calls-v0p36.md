# v0+36 calls — written before any run (2026-12-17)

## False premise, flagged first
Rec 1 said: unset `OPENBLAS_CORETYPE` in CI so the two CPUs use different kernels. But `tests/run_calls_v21b.py` already pops
`OPENBLAS_CORETYPE` from every child's env and forces its own kernels (Haswell, Sandybridge, Prescott). So the parent's pin never
reaches the computation S2/S3 measure, and unsetting it is a no-op. v0+35's caveat ("the pin forces it") was therefore also wrong.
That is tombstone 050. The pin that DOES reach the children is `NPY_ENABLE_CPU_FEATURES=X86_V3`, numpy's own SIMD dispatch. Unsetting it
lets numpy use AVX-512 where the CPU has it (this machine does, and so do both CI CPUs from v0+35). That variant is the real second way.

## Calls
| id | call | confidence |
|---|---|---|
| K1 | the variant as asked, parent `OPENBLAS_CORETYPE` unset, leaves every S2/S3 operand bit-identical (a no-op) | high |
| K2 | the real variant, `NPY_ENABLE_CPU_FEATURES` unset (AVX-512 dispatch), moves every S2/S3 operand by < 1% of its bar | ~50% |
| K3 | on CI jobs A and B, K1 holds and K2's result matches this machine's (cleared or not) | medium |
| K4 | KB: the variant comparison does not clear a planted 2% change | high |
| D1 | adding measured drifts from two more scorer families (v0 closed forms: the ladder's A1 A2 A4 A6; v0+9's long-double move) leaves k = 10 | high |
| D2 | every measured drift has drift / B(k) ≤ 1, and the largest ratio is still v0+5 S1's (≈ 0.14) | high |
| D3 | KB: a measured set where k covers the AVERAGE ratio but not one case must fail calibration (KnownBad36 in code) | high |
| G1 | [nobody asked] every verdict cleared by a "< 1% of bar" rule has slack ≥ 1% of its bar, so L128/L129 apply to it | high |
| L128 | Lean: bar > 0, 100·(v − bar) ≥ bar, 100·c < bar ⇒ v − c > bar (above the bar, staying above) | high |
| L129 | Lean: 100·(bar − v) ≥ bar, 100·c < bar ⇒ v + c < bar (under the bar, staying under; the zero checks) | high |
| L130 | KnownBad37: "1% of the bar is always safe" (bar 1000, v 1001, change 5 lands at 996) and "a change under 1% means the slack is at least 1%" (change 1, slack 1) | high |

## Scores (appended after the runs; the calls above are unedited)

| call | result | stamp |
|---|---|---|
| K1 | V1 (parent OPENBLAS_CORETYPE unset): every S2/S3 operand bit-identical. A no-op, as the flagged premise said. | LIT |
| K2 | V2 (numpy SIMD unpinned, AVX-512): S2 moves 2.66e-15 against 1% of bar 3.2e-16 (8.3×), **not cleared**. S3 moves 6.66e-16 against 1.6e-14, cleared. The call said every operand would clear. | DEAD |
| K3 | pending CI jobs A and B (gate line 4ap prints both variants per CPU). Scored in v0+36b. | — |
| K4 | self-test: a planted 2% change is not cleared, an identical rerun is | LIT |
| D1 | k = 10 with 9 measured drifts (was 2) | LIT |
| D2 | every ratio ≤ 1; largest 0.1439, still v0+5 S1. Second is v0+9 at 0.0001; the other seven round to 0. | LIT |
| D3 | self-test: ratios 0.1 and 1.9 at k = 1 (average 1.0) → calibration refuses k = 1 and picks 10 | LIT |
| G1 | 0 cleared verdicts with slack < 1% of bar | LIT |
| L128 | `SameSide.stays_above`, restated one-sided: only a change toward the bar needs bounding. The linter found the first draft's upward bound unused. | LIT* |
| L129 | `SameSide.stays_below`, one-sided likewise | LIT* |
| L130 | KnownBad37: errors=2, by-decide=2 (gate line 2ak) | LIT |

*LIT once the full gate passes.

**S2 under V2, the verdict itself (the 1% rule doesn't look at this):** s1/10 = 2.285e-14, smallest other spread = 3.353e-14. S2 holds, and its slack grew from 9.2e-15 to 1.07e-14. Not flipped. Open under the 1% rule anyway, by name: tombstone 051.

**Ada's note on D2:** seven of the nine measured drifts sit near 0 against their bounds, so they don't constrain k. k = 10 still rests on one case (v0+5 S1). Adding cases that are far from the line doesn't test the factor. Only cases near ratio 1 do.

GATE v0+36: PASS (233 verdict lines unchanged; 3b: 551 theorems, 0 axioms outside the basics; 2ak 2/2; 4ap V1 identical). L128 L129 LIT* → LIT.

## v0+36b · after CI 50158133644 (dot-gate PASS, jobs A and B)

| call | result | stamp |
|---|---|---|
| K3 | Job A (AMD EPYC 7763, Zen 3, no AVX-512): V1 and V2 both bit-identical. Job B (AMD EPYC 9V74, Zen 4, AVX-512): V1 identical; V2 moves S2 by 2.66e-15 and S3 by 6.66e-16, digit for digit the same as this Intel machine. | LIT |

Finding: S2's move follows **AVX-512 dispatch**, not the vendor or the CPU model. Without AVX-512 there is no second way to take: V2 equals V0. With it, the move reproduces exactly across Intel and AMD. So V2 is deterministic, and the reopening of S2 is a property of the code path, not noise.
