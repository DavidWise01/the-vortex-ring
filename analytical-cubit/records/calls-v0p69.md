# v0+69 calls · committed alone and pushed alone, before any run

## Flags first
- **My own recommendation was half wrong.** A mutant that no gate line catches runs all six lines in any order. Reordering cannot touch that cost: 531 × 1.96 s ≈ 1041 s stays. Only the caught mutants can get cheaper (752 × 0.99 s ≈ 744 s). Getting under 25 minutes (1500 s) means the caught mean has to drop to about 0.53 s, roughly half. I don't know yet whether one cheap line catches that many.
- **check_clean.py does not change this turn.** The mutants are the same 1283, in the same order. If every row keeps v0+68's outcome, the backing of every survivor carries over unchanged: KINDS17, the CI net, the fixture trips, the conjuncts and the targeted faults. So I don't rerun those (about 1200 s saved). A gate line checks the carry row by row. It is measured, not assumed.
- **How the order is measured.** A sample of 200 of the 1283 rows (seed 69). Each sampled mutant runs every gate line separately, with `fail` reset before each line, and each line is timed. Then a greedy order: first the line that catches the most sampled mutants per second, then the line that catches the most of those still uncaught per second, and so on. The sample also predicts the run's total before the run.
- **Each row records which line caught it** (`by`), from the run itself.
- **The normalized text of a line.** Python's tokenizer over the whole source. A line's text is the tokens that start on it, minus COMMENT, NL, NEWLINE, INDENT and DEDENT, joined by one space. A string's contents count as code. Rows get `line_nsha`, the SHA-256 of that text. The fixed set and the twin search key on it.
- **The Lean model.** A probe at (1 + ε)·edge, with ε = e/f, K = k/q, rel = R/D. Clearing K(1 − rel) ≥ (1 + ε)(1 − K·rel) by hand gives (f + e)·q·D ≤ f·k·D + e·k·R. z3 checks it against the rational form. At e = 1, f = 4 it is v0+68's `Loose.rule`.

## Calls
| # | call |
|---|---|
| H1 | the reorder changes no outcome: v0+68 → v0+69, same source, all 1283 rows keep their outcome row by row (CAUGHT, VISIBLE, SILENT, NOT VALID) |
| H2 | known-bad: a gate line set whose only failing line is the last is CAUGHT by the early runner, and a runner that drops the last line misses it; and a real sampled mutant that only the new last line catches stays caught, if the sample has one |
| H3 | of the 4 lines edited only past character 140, at least 3 are comment-only or spacing-only edits, so under the normalized key their caught mutants no longer drop; lost 0 in all 12 rounds |
| H4 | known-bad: a comment-only edit to a caught mutant's line drops 0 under the normalized key; a code edit past character 140 (a string literal's tail) drops that line's caught mutants, each needing a twin, and finds one |
| C1 | the mutation run is faster than v0+68's 1842 s (AMBER: under 25 minutes, 1500 s) |
| C2 | the sample's prediction of the run's total is within 10% of the run |
| C3 | AMBER: the best first line is not 4ay, the current first; 4ba catches the most sampled mutants |
| L229 | `Near.caught_iff`: for T > 0, the (1+ε) probe's within equals `Near.rule e f k q R D`, which is (f + e)·q·D ≤ f·k·D + e·k·R; no axioms |
| L230 | controls: ε = 1/5 catches a tenth at rel = 1/2; ε = 2/9 catches it exactly at the boundary (equality); `Near.rule 1 4 = Loose.rule` |
| L231 | KnownBad70: "ε = 1/5 catches a tenth at rel = 0" and "ε = 1/4 catches a tenth at rel = 1/2", both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 72011bc and pushed alone; GitHub's log: 2026-12-22T18:12:22Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | check_clean.py byte-equal to v0+68's; 1283 rows against 1283, rows that differ 0 (kind, line, change, text, mark, outcome, line_sha); CAUGHT 752 · SILENT 531 · VISIBLE 0 |
| H2 | **held** | six lines, only the last fails: the early runner catches it (by z6), a runner without the last line misses it. Real: line 236 `0 → 1`, caught only by 4ba, which is 6th of 6 in the new order, stays CAUGHT |
| H3 | **broke** | 0 of the 4 lines are comment-only: 292 (`]` → `,`), 338 and 386 (counts inside f-strings), 363 (`and rows_paired(...)` inserted) are code edits, and their 30 caught mutants still drop and still find caught twins. A different line was comment-only: 420 in v0+59 → v0+60 (now 435, its comment cut), 2 caught mutants back in the fixed set. Lost 0 in all 12 rounds |
| H4 | **held** | a comment added to line 18: the normalized key drops 0, the whole line drops 1 of 1. Line 115, a string's character 142 changed: the first 140 characters unchanged, the normalized key drops 2 of 2 caught, both with caught twins |
| C1 | **held** (and the AMBER part) | 1110 s wall, 18.5 minutes; rows 1078 s against v0+68's 1788 s. But see the flag below: most of the drop is the machine |
| C2 | **held** | the sample predicted 1143 s for 1283 rows; the run's rows took 1078 s; off by 6.0% |
| C3 | **DEAD** | 4ay stays first: it is the cheapest line (0.041 s) and catches 18 of 200 alone. 4bk catches the most (52 of 200 in the sample, 363 of 752 in the run), not 4ba (21; and 4ba goes last) |
| L229 | **held** | `Near.caught_iff`: no axioms |
| L230 | **held** | `fifth_tenth_half`, `boundary_two_ninths` (220 = 198 + 22, equality), `quarter_is_loose` (= `Loose.rule`): no axioms; z3: within = cleared form, cleared = rule for T > 0, rule = K(1 − rel) ≥ (1 + ε)(1 − K·rel), in 1.6 s |
| L231 | **held** | KnownBad70: errors 2, by-decide 2 (gate line 2br) |

**The flag that matters: the order did a tenth, the machine did the rest.** Mutants that no line catches run all six lines in any order. On the same 531 mutants they took 1.96 s each in v0+68 and 1.32 s now: a ratio of 0.67, which is this machine running faster, not the order. Scale v0+68's 1788 s by it (0.674) and you get 1205 s; the new order took that to 1078 s, a saving of 127 s (11%), 18% of the whole 710 s drop. The sample predicted the same 10% (1269 s → 1143 s) before the run. At v0+68's machine speed, this run would have taken about 1600 s, 26.7 minutes: not under 25. v0+68's own "38.7 → 30.7 minutes" was never checked against a control like this; tombstone 131. **[nobody asked]** The difflib alignment paired old line 420 with new line 436; the normalized key found its real match at 435.

# GATE · appended
GATE: PASS · 1127 lines · 1084 s (the first attempt failed at line 0: no Lean on its path; rerun with it) · verdicts 524 → 549 (added 25, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 549 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES 287, collisions 0

# v0+69b · CI
Run 51144247900 on 0dfa4b5: both jobs passed (gate A, gate B; both on AMD EPYC 9V74) · GATE ORDER VS RUN, CARRY v0+69, NORMKEY v0+69, NEAR CLEARING v0+69 PASS on each · harvests: unrun PASS, witness v0p69 held (live 200 pushes), CI watch PASS, machines 103 of 103, 0 disagreements
