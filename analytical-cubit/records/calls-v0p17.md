# Calls · analytical cubit · v0+17 · 2026-12-16 (appended; v0 to v0+16 untouched)

## Rec 1 · every number's precision, declared
There are 2301 numeric leaves in 23 records, most with terse names. Declaring them field by field from memory would be guessing. Instrument
instead: numpy/scipy use OpenBLAS with DYNAMIC_ARCH, so `OPENBLAS_CORETYPE` forces another CPU's kernels, which is the same last-bit
difference that separates CI's runners. Plan, fixed now:
(a) run the full gate in a copy under CORETYPE=Prescott (SSE3) and list EVERY leaf that differs from the committed records;
(b) declare precision classes BY METHOD in records/precision.json, path rules with a stated reason each:
    exact propagation (default) rel 1e-9 · polyfit vertices on flat tops rel 1e-6 · bounded-optimizer outputs abs 2e-3 ·
    sinusoid fits rel 3e-2 · noise floors (both |x| < 1e-8, or fits to noise) "no digits";
(c) test the table on a HELD-OUT core type (Sandybridge) it was not built from;
(d) only then make the value check blocking in CI.

| id | call | scored by |
|----|------|-----------|
| V1 | The Prescott run changes some leaves beyond 1e-9, and every changed leaf falls in a class whose stated precision covers it | Prescott diff |
| V2 | HELD-OUT: under the same table, the Sandybridge run passes the value check with no edits to the table | Sandybridge diff |
| V3 | All verdicts identical under both core types (as across CI's runners) | verdict check |
| V4 | KNOWN-BADS still caught under the table: a written date, a fold +1%, an undeclared number moved by 1e-6 | must make noise |
| V5 | CI, with the value check BLOCKING, passes | CI |

## Rec 2 · constant-adiabaticity ramp
STOP-FLAG: "sweep rate ∝ Δ²" holds the MIXING RATE constant, not the adiabaticity. For the singlet pair, θ̇ = √2t·ε̇/Δ² and the
adiabaticity parameter is θ̇/Δ, so constant adiabaticity needs **ε̇ ∝ Δ³**. And Δ² is EXACTLY the "linear" ramp of v0+15/v0+16
(u = arctan(ε/√8) linear in time). Schedules, all at ε_off −16000, T_R 9:
- Δ²: dt ∝ dε/Δ² (= linear-u);
- Δ³: dt ∝ dε/Δ³, constant adiabaticity, which starts and stops at a finite rate (a kink in θ̇ at both ends);
- Δ³·Hann: the adiabaticity ramped in and out, ε̇ ∝ Δ³·sin²(πx).

| id | call | scored by |
|----|------|-----------|
| K1 | Instrument: the Δ² schedule reproduces v0+16's "linear" ramp (fold 8.19, ripple 2.07e-4) to 1e-3 | 3-level |
| K2 | Δ³: ripple below the Δ² ramp's but above p = 2's 3.0e-8 (its end kinks still excite) | 3-level |
| K3 | Δ³·Hann: ripple below p = 2's 3.0e-8 | 3-level |
| K4 | Δ³·Hann: P no worse than p = 3's 0.999854, by the tie rule | 3-level + rule |
| K5 | KNOWN-BAD: an inverted window (ε̇ ∝ Δ³·cos²(πx), fast at both ends) has a ripple > 10× p = 2's | must make noise |
If K3 and K4 are LIT, a five-level check comes before any change of default (a second round, written first).

## Rec 3 · Lean: the time budget
| id | call | scored by |
|----|------|-----------|
| L62 | For every split of T into a landing slice a and the rest: a + Σrest = T and (a + d) + Σrest′ = T give Σrest′ + d = Σrest | simp + omega |
| L63 | Over a whole list: raising any one slice by d with the total fixed takes exactly d from the other slices (List.set) | induction |
| L64 | Concrete: slices [3, 5, 1], landing +2 → the rest must sum 4 | decide |
| L65 | KNOWN-BAD: "more time at the end costs nothing elsewhere" ([5, 5, 1] still totals 9), and "the total can stay 9 with the rest unchanged". Both FALSE | exactly 2 errors |

## Second round (written after the Prescott run, before this ran)
Prescott (a forced older OpenBLAS kernel) reproduced all 182 verdicts and moved only 6 leaves, all noise floors (1e-11 to 1e-28). The folds
that moved ~1e-7 on CI did NOT move. So CPU kernels don't explain CI. The real difference: CI pip-installs the LATEST numpy (2.5.5)
on its own Python, while this machine has numpy 2.5.3. V1's premise (that Prescott stands in for a CI runner) is wrong. V2 (held-out
Sandybridge) is dropped: it would only test the kernel axis, which barely matters.
| id | call | scored by |
|----|------|-----------|
| V1b | A gate run in a venv with numpy 2.5.5 + scipy 1.18.1 (CI's versions) moves folds and fit amplitudes beyond 1e-9, like CI did | venv diff |
| V2b | The declared table, built from the venv run's FULL diff list, by method, passes CI's own fresh run with the value check BLOCKING (CI is the held-out machine) | CI |
| V6 | CI pins numpy==2.5.5 and scipy==1.18.1 (the versions the table was built against), so the environment itself is reproducible | workflow |

## Third round (written before the held-out run) · the second round was a measurement error
The second round's premise was wrong. I read the Prescott diff with the OLD tolerance (rel 1e-4), not 1e-9, so it showed only 6 noise
leaves. At 1e-9, Prescott moved **33 leaves**: optimizer folds (abs to 5.5e-6), fitted amplitudes (rel to 5.5e-5), the A1 slope (3.7e-5),
the Q4 ripple rms (2e-9 rel) and the noise floors. **V1b scored: DEAD.** The numpy 2.5.5 + scipy 1.18.1 venv (CI's versions) moved
**0** leaves beyond 1e-9. The library version is not the axis; the CPU kernel is. V2b and V6 are withdrawn (V6 kept as a recommendation).
**V1 scored: LIT.** Every one of the 33 falls in a declared class. The table needed two classes the plan didn't name: `fit-slope`
(A1) and Q4 as a `fit`. The tolerances are tightened to the brief's numbers (folds abs 1e-3, fits rel 1e-2), not the plan's 2e-3 / 3e-2.
V2 (Sandybridge, held out) is restored and runs next with the table frozen as written.

## Scores (appended after the runs; the calls above are untouched)
**Rec 1.** V1 **LIT** (third round: all 33 leaves the Prescott kernel moved fall inside their declared class). V1b **DEAD** (CI's numpy/scipy
versions moved nothing; the CPU kernel is the axis). **V2 LIT, held out:** the Sandybridge kernel also moved 33 leaves beyond 1e-9, and with
the table frozen as written, 0 fall outside it. V3 **LIT**: all 182 verdicts are identical under both kernels and under the CI-version venv.
V4: scored at commit time below. V5: scored by CI.
Margins: optimizer folds moved ≤ 5.5e-6 against 1e-3 (×180 headroom). Fits moved ≤ 5.5e-5 relative here, but CI moved them 0.2–0.6%
against 1% (only ×1.7 headroom). **CI is where the fit tolerance is thinnest.**
**Rec 2.** K1 **LIT** (Δ² = the old linear ramp, identical to 4 digits). K2 **DEAD** (Δ³ ripple 4.25e-4, worse than Δ²). K3 **DEAD**
(Hann 7.3e-7 vs p 2's 3.0e-8). K4 **DEAD** (P 0.999740 < 0.999854). K5 **PASS** (inverted 9.2e-4). Default stays p = 3; no five-level round.
Tombstone 027.
**Rec 3.** L62 **LIT** · L63 **LIT** · L64 **LIT** · L65 **PASS** (KnownBad18: 2 errors, both by decide). Axioms: propext, Quot.sound.

## V5 scored by CI: DEAD (run 49834028339)
Verdicts: 187 identical (PASS). Values: **10 records failed**, in three ways the two stand-in kernels never showed:
(1) fitted amplitudes moved past 1% (powers.3.amp 2.4%, linear.amp 1.07%, ramps.18.amp 1.2%);
(2) optimizer outputs that no rule named (M5b[0], M6[0], none[0], G0[0], plus G0[1], the P at an optimum, moved 5.6e-9);
(3) "exact" numbers that are zero in double precision (A4 1.8e-15, E1 3.7e-33, curve[0][2], B6b[1] 4.7e-12).
The held-out test was easier than the real machine (W5's dissent in the v0+17 row, now confirmed).
Rethink: forcing CORETYPE=Zen or Haswell, or switching off numpy's AVX-512 dispatch, does NOT reproduce CI (amp moves ≤ 5e-8). CI differs
somewhere else (libm, MINPACK build), which can't be emulated here. So measure the method instead of hunting the machine
(tests/precision_probe.py): with the 200 scan values perturbed by 1e-10, the amplitude spreads 2.6e-4 (p 2) / 1.3e-5 (p 3). But shifting the
SCAN WINDOW by 1e-6, which is well inside the fold's own 1e-3 class, spreads it **0.3% / 0.6%**. The fit inherits the fold's imprecision
through where its window starts. **Root cause: a number was passed downstream at more precision than it has.**

## Fourth round · v0+17b (written before the fix ran)
Fix: anchor each amplitude scan at the fold **rounded to its declared precision** (1e-3), not at its last bits. Declare the missing classes:
any peak() fold in v0p10–12 is `optimizer`; the P at an optimum is `optimum-value` (abs 1e-7: δP ≈ ½|P''|δf² with δf ≤ 1e-3); floor_amps are
`fit`; any pair both below 1e-10 in magnitude is double-precision zero ("no digits").
| id | call | scored by |
|----|------|-----------|
| Z1 | Re-anchoring changes amplitudes by < 3% and changes **no verdict** (187 identical) | full gate |
| Z2 | KNOWN-BAD (instrument): un-rounded anchor shifted 1e-6 moves the p 3 amplitude by > 0.1% | probe (measured 0.6%) |
| Z3 | CI (a fresh runner) passes the value check, blocking, with the amended table | CI |
| Z4 | Still noisy: date, fold +1%, undeclared P × (1+1e-6) all caught | self-tests |

## Fourth-round scores (appended)
**Z1 split.** No verdict changed (187 identical): **LIT**. Amplitudes changed by < 3%: **DEAD**. They moved up to 33% (powers.4), 19%
(powers.3: 7.65e-7 → 9.48e-7), 14% (powers.2), and A1 from −3.86 to −4.12. The probe says why: anchors anywhere inside the fold's own
±5e-4 give p 3 amplitudes from 5.4e-7 to 1.3e-6 (×2.4) and p 2 from 2.9e-8 to 3.9e-8 (×1.3). The "ripple amplitude" is **reproducible to
~1e-4 at a fixed anchor, but defined only to a factor ~2** as a description of the ripple at the operating point. Every conclusion drawn
from it has a margin far wider than that (p 2 vs p 3: ×27; Hann vs p 2: ×18), which is why no verdict moved. Tombstone 028.
**Z2 PASS** (anchor shifted 1e-6 → spread 0.3% / 0.6%). Z3: scored by CI. Z4: scored at commit time.

## Z3 scored by CI (run 49839015662): split
**Every results record passed** the blocking value check on a fresh runner: 22 records, 0 leaves outside their class. The anchor fix
worked; the amplitudes now agree across machines. The one failure was the probe's own row: the spread under a **1e-12** perturbation
was 9.6e-8 on CI vs 1.0e-6 here, a factor of 10 against its "order of magnitude" class. A perturbation that small is at the size of the
machines' own last-bit noise in P, so it measures the machine, not the method. **Z3: results LIT · probe row DEAD.**
## Fifth round · v0+17c (written before CI runs it)
| id | call | scored by |
|----|------|-----------|
| Z5 | With the 1e-12 row declared noise (no digits), CI passes the value check, blocking, on its next runner | CI |

## Z5 scored by CI (run 49840285720): DEAD
A third runner, a third new leaf: `results-v0p3.json .C_scan[7][2]`, 3.18400286e-10, moved 3.5e-19 **absolute** (1.1e-9 relative, just over).
The exact class was purely relative, which holds a small number to a precision its arithmetic never had: last-bit noise in O(1) probabilities
is absolute (~1e-16), not relative. Every CI exact-class move so far is ≤ 6.7e-16 absolute.
## Sixth round · v0+17d (written before CI runs it)
| id | call | scored by |
|----|------|-----------|
| Z6 | With `exact` = rel 1e-9 **+ abs 1e-14**, the next CI runner passes the value check, blocking | CI |
| Z7 | Still noisy: the three self-tests (date, fold +1%, undeclared P × (1+1e-6) = 1e-6 absolute ≫ 1e-14) all caught | self-tests |

## Z6 · Z7 scored (CI run 49842997010, a fourth runner)
**Z6 LIT.** CLEAN: PASS, 19 tracked records rewritten by the gate, all equal by value to their declared class, BLOCKING. Verdicts 188 identical.
**Z7 PASS.** In CI and locally: a written date, a fold +1%, and an undeclared P × (1+1e-6) each make the check fail.
The value check has blocked since v0+17. It failed three times before it was right; each failure is recorded above with its cause.
