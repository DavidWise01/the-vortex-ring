# 069 · check_clean --self-test-shorter, first version (v0+44)
WHAT IT WAS: drop the last entry of a list in records/results-v0.json, call check(), pass if it returns 1.
KILLED BY: the mutation harness. With the comparison flipped in place, the test still printed "PASS (caught)", and so did the baseline.
CAUSE: check() returns 1 whenever ANY tracked file differs from HEAD, and the tree was dirty with this turn's own edits. The test was satisfied by noise. My scratch-copy check that seemed to show it failing under the mutant had no git at all, so it was confounded the other way.
REPLACED BY: diffs() called directly on the record against itself minus one entry: no messages for self-compare, a "length" message for the shortened one.
WHY IT'S KEPT: A known-bad that passes for the wrong reason is worse than none, because it looks like coverage. The same caution applies to check_clean's older self-tests, which are sound only on a clean tree; that's how they've been run (after each commit).
