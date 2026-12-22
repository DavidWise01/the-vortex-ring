# v0+66 calls · committed alone and pushed alone, before any run

## Flags first
- **Why `tol / 2 → tol / 1` can't be caught by logic as the line stands.** For an upward move d at 10, `within` holds exactly when d·(1 − rel) ≤ tol, so the boundary is tol / (1 − rel), which is at least tol. The mutant's move of tol lands on or inside that boundary, and the boundary counts as inside (≤). Only rounding, at rel = 0, ever pushed it out.
- **The margin probe.** Name the inside move once, `d_in = tol / 2` (and `d2_in = tol2 / 2` at 0.5), and add one more probe on the same line: `within(t, 10.0, 10.0 + 1.5 * d_in)`. The original moves 0.75·tol, 25% inside the tolerance and further inside the boundary. The mutant moves 1.5·tol, 50% past the tolerance, which is outside for every class with rel < 1/3 by a wide margin. That's what "past the tolerance on purpose" means here. The edits stay on lines 103–104 and 108–109, so no line moves.
- **"Caught by logic" is measured in exact arithmetic.** The class sweep is evaluated with Python Fractions (each class's abs and rel read from their decimal text). A mutant is caught by logic when the exact count differs from the original's. z3 over the real domain is a second check.
- **Reading a named loss.** A dropped caught mutant whose counterpart survives is a LOSS only if the counterpart is the same mutant in the same role: the same operator on the same token, with the same text on each side of it. If the token's surroundings changed, it is a ROLE CHANGE: the old check was rewritten and what it guarded is now guarded elsewhere. That is a reading rule, written down, so it can be checked. Each reading also goes in a record, with a sentence on what the code does.
- **The planted loss is planted in the records.** A copy of this turn's record gets one line's text rewritten (spacing only) and one of its counterparts made to survive with the same surroundings. That's what a deleted catching check looks like to this measurement. I won't re-run mutation on a deliberately broken check_clean for it.
- **The Lean model: rationals as cleared fractions.** A class is abs = A/D and rel = R/D, with naturals A, R and D > 0, R < D. Clearing denominators by hand, the inside probe holds exactly when T·D ≤ 2·T·D + R·T, and the outside probe is within exactly when 2·T ≤ T, where T = A + 10·R (the tolerance times D). z3 checks those two clearings against the rational statements (LIT). Lean proves the corner on the cleared form.

## Calls
| # | call |
|---|---|
| M1 | with the margin probe, both `tol / 2 → tol / 1` mutants (lines 104 and 109) are caught by the gate, and their exact count differs from the original's (caught by logic) |
| M2 | known-bad: on v0+65's source, with the margin absent, both have the same exact count as the original, and z3 finds them equal over the reals |
| M3 | after the change, CAUGHT BY ROUNDING on the class lines reports 0 |
| M4 | the class claims still stand: every logic survivor on lines 104 and 109 is proved equal to the original over every class with a tolerance |
| M5 | fixed set v0+64 → v0+66: lost 0; DROPPED: every caught mutant on the rewritten lines 103–104 and 108–109 has a caught twin |
| K1 | the mutation run finishes in under 35 minutes, on the first try |
| R1 | the 5 unread named losses (v0+57 → v0+58 line 340 → 374, four; v0+58 → v0+59 line 328 → 366, one) are all role changes, none a loss (AMBER) |
| R2 | known-bad: the planted counterpart, same surroundings, made to survive, is read as a LOSS and fails; the control, with its surroundings changed, is read as a role change |
| R3 | every named loss in the history, 29, has a reading on record; unread 0 |
| L220 | `Corner.agree`: for every class with T > 0, the original and `and → or` give the same boolean; no axioms |
| L221 | `Corner.differ_at_zero`: at A = R = 0, they differ, for every D; control `Corner.sample` (A = 1, R = 2, D = 200: abs 1/200, rel 1/100) agrees, by decide |
| L222 | KnownBad67, "the claim holds at zero tolerance": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 60f51f9 and pushed alone; GitHub's log: 2026-12-22T00:06:54Z)
| # | result | measured |
|---|---|---|
| M1 | **held** | with the margin probe, `tol / 2 → tol / 1` (now on lines 103 and 108, where `d_in` and `d2_in` are named) is caught by the gate, the exact Fraction count differs from the original's, and z3 finds them different over the reals |
| M2 | **held** | on v0+65's source (e42d83c) with v0+64's record: both mutants (lines 104 and 109) have the original's exact count, and z3 finds them equal over the reals |
| M3 | **held** | of 60 caught mutants on lines 103, 104, 108 and 109, 0 equal the original over the reals |
| M4 | **held** | 8 survivors now rest on classes-104 and classes-109 (the `and → or` flips both of a line's ands), each proved equal to the original for every class with a tolerance |
| M5 | **broke** | fixed set v0+64 → v0+66: 844 matched, caught 671 then and now, lost 0. But DROPPED, by the rule as written, finds a caught twin on the aligned line for 44 of 48. The other 4 (`/ → *` and `2 → 1` on `tol / 2`, lines 104 and 109) moved with `d_in` to the line above, where the rule doesn't look. Read and checked: each twin is the same token on line 103 or 108, and caught (126) |
| K1 | **held** | 956 mutants in 2024 s, under 35 minutes, on the first try |
| R1 | **held** (AMBER call) | all 5 role changes: v0+57 → v0+58's four 1s are sys.exit's exit code, the `rc == 1` check having moved to line 373 where its mutants are caught; v0+58 → v0+59's `cases[:3]` sits inside zip with three-entry `which`, so `cases[:4]` changes nothing |
| R2 | **held** | the planted spacing-only rewrite with its counterpart made to survive: LOSS, and it fails; the control with the token's surroundings changed: role change. The first plant put its spacing within 6 characters of the token and read as a role change; it now plants in the comment |
| R3 | **held** | 29 named in the history, 29 read, each reading agrees with the rule |
| L220 | **held** | `Corner.agree`: no axioms. The first proof used Nat.mul_assoc, which carries propext; it now goes through two_mul, mul_comm and mul_add |
| L221 | **held** | `Corner.differ_at_zero` (no axioms) and `Corner.sample` by decide; z3 checks both cleared forms equal to the rational statements |
| L222 | **held** | KnownBad67: errors 2, by-decide 2 (gate line 2bo) |

**[nobody asked]** Re-reading v0+65's 24 showed its explanation was wrong though its verdict stands. The tuple checks didn't become list indices; v0+62 moved them, intact, to the next line, where all their mutants are caught (125). The headline is 731 / (956 − 5) = 76.9%, down from 77.9%, while the fixed set holds: 112 new mutants, 60 of them caught.

## GATE
GATE: PASS, 1019 lines, on the first run (1215 s). Verdicts, as a multiset: +18 −7, each reviewed. Added: CALLS ORDER v0p66, WITNESS v0p66, MARKER 60f51f9, CLASS PROOFS v0+66, EXACT v0+66, CAUGHT BY ROUNDING v0+66, CLEARING v0+66, DROPPED v0+66, DROPPED READ v0+66 and its self-test, CLAIMS v0+66, CONJUNCTS v0+66 and its self-test, FIXED v0+66, the follow line, KINDS15 with its self-test and check_clean row. Removed: the three KINDS14 rows (carried to KINDS15), CLAIMS v0+64, and v0+65's class-proof lines (carried to v0+66). Record 474 → 485. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (485), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS (223 names, 0 collisions, 4 cut names listed). 3b: 731 → 736, Corner's 5. check_clean: 731 / (956 − 5) = 76.9% headline; on v0+64's mutants on unchanged lines 671 / 844 both turns.
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+66b · CI
Run 50944187838 on 5be3da9 (message checked for skip markers before committing: none). Both jobs passed, on AMD EPYC 9V74 80-Core Processor and INTEL(R) XEON(R) PLATINUM 8573C. In each job's log: GATE: PASS; VERDICTS: PASS (485); EXACT v0+66: PASS; CLEARING v0+66: PASS; DROPPED READ v0+66: PASS; KINDS15: PASS; VERDICT NAMES: PASS; CI EXPECT: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p66: held. The v0+65b records commit's own run (on ad00889) had passed too.
Harvests afterwards: unrun — 40 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p66 held, and the live compare matches (191 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 97 of 97 runs since the pin).
