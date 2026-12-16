# Calls · analytical cubit · v0+16 · 2026-12-16 (appended; v0 to v0+15 untouched)
Default: ε_off −16000, T_R 9, gentle landing g = (1 − sin(πx/2))^1.5. Exact 3-level model; tie rule from tests/floor.py.

## Rec 1 · where does gentler stop paying?
Landing powers p ∈ {2, 3, 4} at T_R 9 (plus p = 1.5, the default, and p = 1, the old). Reasoning before the run: a higher p lingers
longer where the gap is small (less excitation), but the ramp also reaches small ε earlier, so the gradient pushes during the pulse for
longer (a larger fold, and more push error to absorb).

| id | call | scored by |
|----|------|-----------|
| W1 | The ripple keeps falling through p = 4 (each p below the previous one's, or both under 1e-8) | 3-level |
| W2 | P at the vertex turns around by p = 3: the best p is 1.5 or 2 (by the tie rule, a tie counts as no gain) | 3-level + rule |
| W3 | The fold grows with p (13.1 at p = 1, 12.0 at 1.5, then larger again?): called as "the fold at p = 4 exceeds the fold at p = 1.5" | 3-level |
| W4 | KNOWN-BAD: p = 0.5 (a steeper landing than the soft one) has a ripple above the soft landing's 2.3e-6 | must make noise |
If a p beats 1.5 by the rule on P, a five-level check comes first (second round, written before it runs).

## Rec 2 · deterministic records
Drop wall-clock `build_s` from results-v0p14.json; timings go to tests/.timing/ (git-ignored). Commit the gate's outputs once. New
scripts/check_clean.py (JSON compared by value to 1e-9 relative, so cross-machine float noise passes; other files byte for byte): fails if the gate left any tracked file under analytical-cubit/ changed. CI runs it after the gate.

| id | call | scored by |
|----|------|-----------|
| C1 | After the outputs are committed, a full gate run leaves `git status` clean under analytical-cubit/ | check_clean |
| C2 | KNOWN-BAD: a scorer that writes the date into a tracked record must make check_clean FAIL | must make noise |

## Rec 3 · Lean: landing order
Near the landing, g ≈ c·(1 − x)²: the time spent below δ satisfies c·t² = δ. With T = t² (to stay in ℕ, no reals or rationals):
c·T = δ.

| id | call | scored by |
|----|------|-----------|
| L58 | For all c, T_s, T_c, δ: c·T_s = δ and (2c)·T_c = δ with c > 0 give T_s = 2·T_c (the soft landing's c is half the cosine's: twice the squared time) | Nat lemmas |
| L59 | Monotone: c₁ < c₂, c₁·T₁ = c₂·T₂, T₂ > 0 → T₂ < T₁ (a gentler landing spends longer) | Nat lemmas |
| L60 | Concrete: c = 1 vs 2, δ = 8: T = 8 vs 4 | decide |
| L61 | KNOWN-BAD: "the cosine spends longer near the landing" (T_c > T_s), and "the time doesn't depend on c" (T_s = T_c). Both FALSE | exactly 2 errors |

## Second round (written after W1–W4, before this ran)
The 3-level scan: ripple is least at p = 2 (3.0e-8) and rises after; P is best at p = 3 (0.999854, beating p = 2 by 1.8e-5 against a floor of
8e-7). The rule written above picks on P, so p = 3 gets the five-level check:
| id | call | scored by |
|----|------|-----------|
| X1 | Five-level p = 3 fold within 0.3 of the 3-level 10.34 | five-level |
| X2 | Five-level P at the vertex beats the default's 0.999806, by the tie rule | five-level + rule |
| X3 | Leak ≤ 2e-4 | five-level |
All LIT → default p = 3. The trade is recorded either way: p = 3 carries 6× the ripple of the current default (7.7e-7 vs 1.2e-7).

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| W0 | PASS | p = 1 and 1.5 reproduce v0+14/v0+15 |
| W1 | DEAD | the ripple bottoms out at **p = 2 (3.0e-8)**, then rises: 7.7e-7 (p 3), 2.8e-5 (p 4) |
| W2 | DEAD | P keeps rising to **p = 3 (0.999854)**, turns at p = 4 (0.999782); best by the rule: p = 3 |
| W3 | DEAD | the fold SHRINKS with p: 13.09, 11.98, 11.24, 10.34, then 10.95 at p = 4 |
| W4 | PASS | p = 0.5: ripple 5.2e-5, made noise |
| X1 | LIT | five-level p = 3 fold 10.344 |
| X2 | LIT | five-level P 0.999854 vs 0.999806: +4.8e-5 > floor 9e-7 |
| X3 | LIT | leak 1.1e-5 |
| L58–L60 | LIT | half_steep_twice_time, gentler_longer, concrete; propext / Quot.sound only |
| L61 | PASS | KnownBad17: cosine longer ✗, steepness-free ✗ |
**Re-examined:** "gentler is always better" is wrong in both directions. A landing too gentle forces the ramp to fall from ε_off faster in
the middle, where the gap is moderate, and the ripple climbs back. The best ripple (p = 2) and the best P (p = 3) differ.
**New default by the written rule (P): ε_off −16000, T_R 9, landing power p = 3.** The trade, recorded: P +4.8e-5 against 6× the ripple
(7.7e-7) and 15× the leak (1.1e-5) of p = 1.5, both still under the 2e-4 bound.
C1 and C2 are scored by CI and the self-test after the commit (below).

## C1 and C2 scored (CI run 49815189622, then a second round written before its own CI run)
| id | score | measured |
|----|-------|----------|
| C1 | DEAD | CI's fresh gate changed 7 records beyond 1e-9: folds by ~1e-7 relative (e.g. 25.415388 vs 25.415393), and v0+13's Q5 "period" 2.4e-4 vs 1.9e-4 |
| C2 | PASS | the self-test catches a written date (local and CI) |
Re-examined: the fold numbers come out of bounded optimizers with xatol 1e-3. Where an optimizer stops inside its tolerance depends on
last-bit arithmetic, which differs between machines. The records are only DEFINED to about 1e-4 (1e-3 on folds ≈ 10), so 1e-9 asked for
precision the method never had. Q5's "period" is a sinusoid fitted to a residual of 8e-16: a number with no meaning, recorded anyway.
| id | call | scored by |
|----|------|-----------|
| C3 | Tolerance 1e-4 relative (the optimizers' own precision), and Q5 records no period when the residual is < 1e-12: the next CI run's clean check PASSES | CI |
| C4 | KNOWN-BAD: still caught at 1e-4: the self-test's written date (a new key), and a fold moved by 1% | must make noise |

## C3 scored, and a third round (written before its run)
| id | score | measured (CI run 49816534040) |
|----|-------|----------|
| C3 | DEAD | at 1e-4 relative, 6 records still differ: near-zero folds (7e-6 vs 3.3e-6, defined only to xatol 1e-3 ABSOLUTE), fitted ripple amplitudes (0.2–0.6%), noise-floor rms (6e-11). One tolerance cannot fit quantities of different precision |
Re-examined: what must not change between machines is the VERDICTS. CI's 182 verdict lines (LIT / DEAD / PASS / FAIL, every call
across v0 to v0+16) are IDENTICAL to the local gate's. Only digits below each method's own precision differ.
| id | call | scored by |
|----|------|-----------|
| C5 | records/verdicts.txt (the gate's 182 verdict lines, sorted) is reproduced byte for byte by CI's fresh gate: BLOCKING | CI |
| C6 | KNOWN-BAD: one verdict flipped in a gate log (a LIT made DEAD) must fail the verdict check | must make noise |
| C7 | The JSON value comparison stays, reported but NOT blocking, until each scorer declares its numbers' precision (next turn) | CI log |

## Third round scored (CI run 49818067754, success)
| id | score | measured |
|----|-------|----------|
| C5 | LIT | CI's fresh gate reproduced all 182 verdict lines byte for byte |
| C6 | PASS | one flipped verdict caught, in CI's own log |
| C7 | LIT (advisory) | this run the values also matched within 1e-4 (18 records rewritten, all equal by value). The previous CI run's did not, so runners differ between runs; the verdicts held on both |
