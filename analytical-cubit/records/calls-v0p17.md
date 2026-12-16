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
