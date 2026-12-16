# Calls · analytical cubit · v0+22 · 2026-12-16 (appended; v0 to v0+21b untouched)

## Rec 1 · label every record with its step, then re-score at nper 8000
Choice (CONTINUANCE): rebuilding v0+8 … v0+20 in place would make the gate ~8× slower on every run. Instead: (a) `records/steps.json`
labels every results file with the ramp step its numbers were computed at, read from the code; the gate fails on an unlabelled file;
(b) a one-off **re-score**: the six `make()`-based scorers (v0+14 … v0+19) re-run in a copy at nper 8000, and every verdict that flips is
listed. Records stay as committed, now labelled. The five-level records (dt 1e-3) are labelled, not re-run (≈ 3 min each at 8×).
Step-induced shift, for scale: the p 3 fold moved 0.074, P 7e-6, envelopes ×0.3 … ×1.1 (v0+21).
| id | call | scored by |
|----|------|-----------|
| K1 | Of the verdicts the six scorers print, at most 5 flip at nper 8000 | re-score diff |
| K2 | None of the default-choosing verdicts flips (v0+16 W2/X2, v0+17 K4, v0+18 E8 on the tie rule): v0+21 C1/C2 already confirm them | re-score diff |
| K3 | v0+19 D1 (strongest line at Δ/2π within 3%) holds: a period doesn't depend on the step | re-score diff |
| K4 | v0+14/v0+19's T_R power law moves by < 0.5 at nper 8000 | re-score |
| K5 | KNOWN-BAD: a results file missing from steps.json makes the label check fail | must make noise |

## Rec 2 · tighten now that CI is bit-identical
exact → abs 1e-14 + rel 1e-15 (from rel 1e-9 + abs 1e-14); residual → abs 1e-14 (from 1e-9). Other classes unchanged.
CI runs as a two-job matrix (A, B), so each push meets two runners. GitHub doesn't let a free runner be chosen by CPU, so an AMD
runner is likely but not guaranteed; the fingerprint records which machines ran.
| id | call | scored by |
|----|------|-----------|
| T4 | Locally, the gate passes with the tightened table (records rebuilt bit-identical) | gate |
| T5 | Both CI jobs pass the value check at the tightened table | CI |
| T6 | At least one of the two CI jobs runs on a different CPU model from the other | CI fingerprints |
| T7 | KNOWN-BAD: a P moved by 1e-12 and a residual moved by 1e-12 are each caught at the tightened table | must make noise |

## Rec 3 · Lean: the fold ladder converges
Scaled units of 1e-5: the measured moves under halving are 6200 (1000→2000), 1000 (2000→4000), 220 (4000→8000), 67 (8000→16000).
| id | call | scored by |
|----|------|-----------|
| L83 | Each measured move is at most half the previous one: 2·1000 ≤ 6200, 2·220 ≤ 1000, 2·67 ≤ 220 | decide |
| L84 | If every move is at most half the previous (e(k+1)·2 ≤ e(k)), then e(k)·2^k ≤ e(0) for all k | induction |
| L85 | From nper 8000 on (e(0) = 67 < 100 = 1e-3), every later move stays below 100 | from L84 |
| L86 | KNOWN-BAD (KnownBad23): "convergence means the next halving moves nothing" (67 = 0), and "three more halvings reach exactly 0" (67 / 2³ = 0). Both FALSE | exactly 2 errors |

## Scores (appended after the runs; the calls above are untouched)
**Instrument note first:** the first re-score ran every scorer at 1000 then 8000 in ONE copy, so later scorers read records the earlier
8000 runs had just rewritten (v0+17 K1 appeared to flip). Discarded. Re-run in two clean copies, one per step.
**K1 LIT:** of 47 verdicts, **2 flip**, and both are instrument checks that say "reproduces the nper-1000 record" (v0+15 S0, v0+16 W0),
which must flip at a different step by design. **No physics verdict flips.** **K2 LIT** (none of the default-choosing verdicts).
**K3 LIT** (D1 at nper 8000: 1.001 · 1.001 · 1.000). **K4 split:** the envelope power law moves −4.01 → −3.86 (0.15, LIT), but the v0+14
sinusoid-fit law moves −4.12 → −3.30 (0.82, DEAD). The fit was on the second harmonic (029), which is step-sensitive. **K5 PASS**
(a removed label fails the check). All 29 results files are labelled in records/steps.json; v0+7's step is marked NOT AUDITED.
**Rec 2.** **T4 LIT** (gate PASS at exact abs 1e-14 + rel 1e-15 and residual abs 1e-14; report: no number moved). **T7 PASS** (scored after
commit, on a clean tree). T5, T6: CI.
**Rec 3.** L83 · L84 · L85 **LIT** · L86 **PASS** (KnownBad23 2/2). Axioms: propext, Quot.sound (440 theorems).
**T5 LIT** (CI run 49878875459, both matrix jobs): verdicts 221 identical, CLEAN PASS with **0 records rewritten** at exact/residual 1e-14, on
**AMD EPYC 9V45** runners, a different vendor from v0+21's Intel 6975P-C, bit-for-bit with the Haswell kernel pinned. The 1e-12 and label
self-tests caught their planted faults in CI too. **T6 DEAD:** both jobs landed on the same CPU model; a two-job matrix doesn't guarantee two machines.
Across the last two pushes, though, Intel and AMD have each reproduced the records bit-for-bit.
