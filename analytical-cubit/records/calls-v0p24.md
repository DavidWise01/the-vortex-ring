# Calls · analytical cubit · v0+24 · 2026-12-16 (appended; v0 to v0+23b untouched)

## Rec 1 · re-score every verdict at an 8× finer step, verdict by verdict
One switch, `CUBIT_REFINE` (default 1, nothing changes), divides every stepped propagator's step by 8: dot5.run (all five-level and the
early three-level scorers), v0+1's own two-level stepper, the ramp segments of v0+10 … v0+13 (n×8) and make() (nper×8, so 1000 → 8000).
Not refined: v0+20 and v0+21, which are step studies with their own explicit step lists, and analytical code (no step).
Every scorer the gate runs is re-run in two clean copies, REFINE 1 and REFINE 8, in gate order. For every verdict: flipped or not, and the
largest relative change of the numbers it prints (its **shift**). Where the message states a value and its threshold (patterns "X vs Y",
"≤ T", "< T", "> T", "floor F"), its **slack** is |value − threshold| and the margin theorem (v0+23 L87) applies: **certified** if
2·shift ≤ slack, **held uncertified** (named) if it held without that, **flipped** otherwise.
| id | call | scored by |
|----|------|-----------|
| V1 | The REFINE 1 copy reproduces records/verdicts.txt exactly (the switch changes nothing by default) | verdict diff |
| V2 | At REFINE 8, at most 10 of the verdicts flip, and every flip is an instrument check ("reproduces …", a known-bad tuned to the old step) or a call whose quantity the step was already known to move (the π/Δ line, folds) | verdict diff |
| V3 | No default-choosing verdict flips (the tie-rule family, v0+14 A6, v0+16 X2, v0+18 E8, v0+21 C1/C2) | verdict diff |
| V4 | Of the verdicts with a parseable threshold, at least 80% are certified by the margin theorem | slack table |
| V5 | KNOWN-BAD: a fabricated verdict that flips (LIT → DEAD) must show up in the table as "flipped", and one with shift > slack/2 that holds must be named "held uncertified" | must make noise |

## Rec 2 · the machine list as a check, and a live count on the page
| id | call | scored by |
|----|------|-----------|
| G1 | The gate fails if records/machines.json lists any disagreement since the pin, and passes now (0 disagreements, 4 models) | gate |
| G2 | KNOWN-BAD: a machines.json with one injected disagreement makes the check fail | must make noise |
| G3 | The page shows the machine count read live from records/machines.json, so each harvest raises it without editing the page | screenshot |

## Rec 3 · Lean: only regeneration proves the recipe exists
A record is (producer : Option (input → output), input, output). Regeneration check: the producer exists and producer input = output. File check:
output = a copy's output.
| id | call | scored by |
|----|------|-----------|
| L91 | regen fails for every record with no producer | cases |
| L92 | regen fails for every record whose producer no longer makes its output | Lean |
| L93 | file_check is blind: two records with no producer and the same output pass the file check and fail regeneration | decide |
| L94 | KNOWN-BAD (KnownBad25): "two identical copies prove it can be made again" (that pair passes regen), and "a record without a producer has one" (isSome). Both FALSE | exactly 2 errors |

## Scores (appended after the runs; the calls above are untouched)
**V1 LIT:** at REFINE 1 the copy reproduces all 221 verdicts exactly. **V2 LIT:** at REFINE 8, **2 of 221 flip**, both instrument checks
("reproduces the nper-1000 record": v0+15 S0, v0+16 W0). **V3 LIT:** no default-choosing verdict flips.
**V4 LIT, with its coverage stated:** 57 of 221 verdicts print a value and its threshold in a form the table can parse; of those, **54 are
certified** by the margin theorem (2·shift ≤ slack), 95%. **Held without the certificate, named:**
- v0+17 K1 (Δ² = linear ramp): an equality call, "3.2340 vs 3.2340"; slack 0 by construction, so no shift can be certified. A parse artifact of an exact-match call, not a near miss.
- v0+18 E6 (strongest line ×5 the π/Δ line, DEAD): its π/Δ-line numbers moved a lot (that line is mostly step artifact, 031). Still DEAD.
- v0+18 E7 (fit < envelope/3, LIT): the fit and the envelope both moved with the step. Still LIT.
**162 of 221 print no parseable threshold** (text verdicts, multi-number messages, counts). For those the table records only that they held and how
far their numbers moved; the margin theorem isn't applied to them. Saying so is the honest coverage.
**V5 PASS** (fabricated flip, uncertified hold and certified hold each classified; the gate runs this as 4ag).
Cost: the 8× run took ≈ 55 min (v0+6b 14 min, v0+8 11 min, v0+9 7 min); it is a one-off, scripts/rescore_all.sh, not part of the gate.
**Rec 2.** **G1 LIT** (gate 4af: 4 CPU models, 0 disagreements). **G2 PASS** (an injected disagreement fails it). G3: scored on the page.
**Rec 3.** L91 · L92 · L93 **LIT** · L94 **PASS** (KnownBad25 2/2). Axioms: propext, Quot.sound (452 theorems).

## CI scored v0+24 (run 49912866339): job B PASS, job A FAIL
Job B (Intel 6975P-C) passed everything. **Job A drew an AMD EPYC 9V74 that reported NO AVX-512** (v0+23's 9V74 had it). There, all 221 verdicts
were identical, but the dot5-based records (v0+1 … v0+13, and the five-level files) moved by 1e-15 … 1e-13: above the 1e-14 exact class of
v0+22, and the bit-exact five-level regeneration (4ad) failed. **v0+22 T5 and v0+23's "bit-for-bit on every machine" held only on AVX-512
runners.** The cause: OpenBLAS was pinned (v0+21), but numpy's own dispatch was not, and it takes AVX-512 paths (X86_V4) where it can.
Tested before any change: with `NPY_ENABLE_CPU_FEATURES=X86_V3` here, v0+2 N5[0] matches the AMD runner exactly and v0+10 T4[2] lands
1.1e-15 from it (it was 1.1e-13 off).
## Third round · v0+24b (written before it runs)
Pin numpy to X86_V3 in check.sh, the fast gate and CI; rebuild the records under it. 4ad compares by value at the exact class (abs 1e-14), not bit for bit.
The fingerprint prints the pins; the machine list counts a run only if it ran under both pins (Haswell + X86_V3). Earlier runs move to
"history", and this run's disagreement is kept there.
| id | call | scored by |
|----|------|-----------|
| N1 | Under both pins, the local rebuild changes records only by ≤ 1e-12 and no verdict | gate + report |
| N2 | Both CI jobs pass the gate and the value check at the 1e-14 exact class under both pins | CI |
| N3 | If the next CI draw includes a machine without AVX-512, it agrees with the records within 1e-14 too | CI (only if drawn) |
**Round-three scores so far.** **N1 DEAD by its threshold:** under both pins the rebuilt records moved by up to 1.62e-12 (results-v0p9 base[2]) and a
five-level vertex by 1.06e-10 (gentle), more than the ≤ 1e-12 called; **no verdict changed** (221 identical). The five-level records were regenerated
under the pins by tests/five_level.py and pass 4ad at the exact class.
**Found by the fixed harvest:** the classifier missed "CLEAN: FAIL" lines (they print no file count). Fixed (its self-test now includes one), and the
history now holds **two disagreements, both on runners without AVX-512**: this run (AMD EPYC 9V74) and **the v0+22b run 49880543711, job B, AMD EPYC
7763, which also failed its value check. I never checked that run's result.** v0+22b's "T5 LIT on AMD" stands for the 9V45 jobs only.
N2, N3: scored by the next CI run.
**N2 LIT, N3 LIT** (CI run 49919863781): job A on AMD EPYC 9V45 (AVX-512), job B on **AMD EPYC 7763 without AVX-512**, the kind of runner that
disagreed twice. Under both pins, both pass: gate PASS, 221 verdicts identical, five-level regeneration within the exact class, CLEAN PASS with
**0 records rewritten** at 1e-14. With numpy held to X86_V3, the AVX-512 and the AVX2-only runner agree with the records. The machine list restarts
under both pins with these two.
