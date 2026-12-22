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
