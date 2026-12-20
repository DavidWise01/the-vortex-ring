# v0+59 calls · committed alone and pushed alone, before any run

## Flags first
- **The "missing" half reads the record, and the record must not change to test it.** The 6 long lines can't go into records/untracked-verdicts.txt, or the real gate would fail. So the child will take its list of named lines from a file named by `CC_NAMED`, which only the untracked self-test sets, to a temp file holding the record's 3 lines plus 6 planted ones of 130 characters. This is a new way in. The child honours it only for a file under the temp directory. The real gate never sets it, and a known-bad checks that a non-temp path is ignored.
- **"Second fixture" may not be what these 7 need.** All 7 survivors still trip, but the *amount* they trip by moved: a row planted twice, a row added without removing the one it replaced, seven long lines turned into six or eight, the wrong case run twice. What's missing is a check on **how much changed**, not another input. I'll make CC_DETAIL print the rows that left and arrived. Then each self-test checks that exactly its planted rows moved (−1 +1 for one flip, −6 +6 for six, and so on). If one of the 7 still survives after that, it gets a second fixture and its name in the record.
- **Line numbers move again,** so check_clean's mutation record, the CI replay and the fixture measurement are all rerun on the new source.

## Calls
| # | call |
|---|---|
| R1 | with 6 long named lines missing, all 8 survivors on the two "missing" slices (check_clean 263 and its copy in child_expect: 5 → 4, 5 → 6, 120 → 119, 120 → 121, ×2) are caught by the gate |
| R2 | known-bad: a copy of check_clean whose "missing" list slices at 4 fails the untracked self-test; the unchanged copy passes |
| R3 | known-bad: with `CC_NAMED` pointing at a file outside the temp directory, the child reads the record anyway |
| W1 | after each self-test checks the rows its plant moved, all 7 v0+58 "still trips" survivors are caught by the gate; 0 left to name |
| W2 | known-bad: a fixture edit that flips six other rows (the same count, shifted by one) shows as **different** under the new CC_DETAIL and as **same** under v0+58's |
| W3 | the new own-fixture survivors of check_clean, measured again: 0 trip differently |
| K1 | check_clean's after-fix mutation run finishes in under 20 minutes, on the first try |
| L199 | `Refine.finer_sees`: if obs₁ = f ∘ obs₂ and some test of obs₁ separates p and q at x, some test of obs₂ does too; no axioms |
| L200 | control: the reverse fails. The full output separates progA and progB at 3, and no test of the verdict does |
| L201 | KnownBad60, "a coarser observation catches something the finer one misses": 2 claims, both rejected by decide |
