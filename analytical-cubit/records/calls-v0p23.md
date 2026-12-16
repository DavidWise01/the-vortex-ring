# Calls · analytical cubit · v0+23 · 2026-12-16 (appended; v0 to v0+22b untouched)

## Rec 1 · the five-level records at a finer step, and v0+7
**Found first:** the three five-level records (results-v0p14-five9, -v0p15-five-gentle, -v0p16-five) were written by three scripts that
lived only in /tmp and were never committed. Their producer isn't in the repo. Now committed as `tests/five_level.py` (one script, the case
and the step as arguments; the code is the /tmp scripts', unchanged). dot5's step comes from `CUBIT_DT` (default 1e-3, unchanged).
**v0+7, audited by reading:** a 2×2 model propagated with exact eigen-exponentials (U = V·e^{−iwt}·V†), no stepped ramp. Label: no step.
Re-check at dt 1.25e-4 (8× finer, the five-level twin of nper 8000), in a copy. Three-level at nper 8000, to compare: T_R 9 soft 13.08 ·
gentle 11.98 · p 3 10.418.
| id | call | scored by |
|----|------|-----------|
| F1 | Each five-level fold at dt 1.25e-4 lands within 0.02 of its three-level nper-8000 fold (Bz = 0, where the two models agree, v0+12) | five_level.py |
| F2 | At dt 1e-3, the committed script reproduces the committed five-level records exactly (the /tmp code, now in the repo) | five_level.py |
| F3 | The p 3 five-level leak changes by less than ×2 between dt 1e-3 and 1.25e-4 | five_level.py |
| F4 | Re-scored with the fine five-level files, the five-vs-three verdicts (v0+14 A5–A7, v0+15 S8-type, v0+16 X1–X3) don't flip | re-score |
| F5 | KNOWN-BAD: the label check fails if v0+7's entry is removed (and passes now that v0+7 is audited) | must make noise |

## Rec 2 · more machines, on purpose
A matrix can't pick hardware, so time is used instead: the workflow gains `schedule` (weekly) and `workflow_dispatch`, and uploads its
fingerprint as an artifact. **CI is not given write access to the repo**: `scripts/machines.py` harvests fingerprints and CLEAN results from
past CI logs (gh API) and writes `records/machines.json`, committed each turn. Only runs since the Haswell pin (v0+21) count as reproductions.
| id | call | scored by |
|----|------|-----------|
| M1 | The harvest finds ≥ 2 distinct CPU models that reproduced the records bit-for-bit (CLEAN PASS, 0 rewritten) | machines.json |
| M2 | Every harvested run since the pin reports CLEAN PASS with 0 rewritten (no runner disagrees) | machines.json |
| M3 | KNOWN-BAD: a fabricated log line with "1 tracked file(s) rewritten" is classified as NOT reproduced | must make noise |

## Rec 3 · Lean: a verdict with margin m survives changes under m/2
| id | call | scored by |
|----|------|-----------|
| L87 | If a − b ≥ m and each input moves by less than k with 2k ≤ m, then (a + da) − (b + db) > 0: the verdict stands | omega |
| L88 | The tie-rule form: if ΔP − floor ≥ m and ΔP and the floor each move by less than m/2, ΔP′ > floor′ | omega |
| L89 | Concrete (units 1e-7): p 3 over p 2 at nper 1000: ΔP 180, floor 125 → slack 55; the step moved ΔP by +69 and the floor by −80, both larger than 55/2, yet the verdict held (the theorem is sufficient, not necessary) | decide |
| L90 | KNOWN-BAD (KnownBad24): "a verdict survives any input change": margin 4, a change of 5 keeps it (4 − 5 > 0); and "margin 4 survives a change of 2 on each side, 4 total" (4 − 2 − 2 > 0). Both FALSE | exactly 2 errors |
**Correction to L89, before it was compiled:** its numbers were written from memory and are wrong (ΔP 180, floor 125, moves +69/−80). The
records say: v0+18 E8, nper 1000, ΔP 1.82e-5 vs floor 8.20e-6 → 182 and 82, slack 100; v0+21, nper 8000, ΔP 2.49e-5 vs floor 4.5e-6 → 249
and 45. ΔP moved +67 (> slack/2 = 50) and the floor −37. The point stands, and the theorem uses the recorded numbers.

## Scores (appended after the runs; the calls above are untouched)
**F1 LIT:** five-level folds at dt 1.25e-4: T_R 9 soft 13.082 · gentle 11.979 · p 3 10.418, against three-level nper 8000 13.08 · 11.979 ·
10.418 (all within 0.01). P: 0.999702 · 0.999807 · 0.999861. **F2 LIT:** the committed script reproduces all three committed records
exactly at dt 1e-3; the gate now checks this every run (4ad). **F3 LIT:** p 3 leak 1.13e-5 → 6.7e-6 (×1.7). Not called, recorded: the T_R 9
leak moved ×2.2 (4.8e-5 → 2.2e-5). **F4 LIT:** with the fine five-level files, 0 of 29 verdicts of v0+14 … v0+16 flip (A5–A7, X1–X3 stay LIT).
**F5 PASS:** v0+7 audited (exact eigen-exponentials, no stepped ramp); the label self-test now removes v0+7's entry and is caught. Every one
of the 30 results files carries an audited step label. Committed records stay at dt 1e-3, labelled; the fine values are in results-v0p23.json.
**Rec 2.** **M1 LIT** (2 CPU models reproduced: Intel Xeon 6975P-C, AMD EPYC 9V45). **M2 LIT** (0 disagreements among the readable jobs;
one run's two job logs came back empty and are recorded as unreadable, not as reproductions). **M3 PASS.** Weekly schedule + manual trigger
added; fingerprint uploaded as an artifact; CI stays read-only.
**Rec 3.** L87 · L88 · L89 (recorded numbers) **LIT** · L90 **PASS** (KnownBad24 2/2). Axioms: propext, Quot.sound (445 theorems).
**CI run 49886283538 (this commit):** job A on **AMD EPYC 9V74**, job B on **Intel Xeon Platinum 8573C**, two different machines this time. Both:
gate PASS, 221 verdicts identical, the committed five-level producer regenerated all three records identically (4ad), CLEAN 0 rewritten.
Harvest re-run: **4 CPU models** have reproduced the records bit-for-bit (AMD 9V45, AMD 9V74, Intel 6975P-C, Intel 8573C), 0 disagreements.
