# 082 · `ok = ok and X` chains in the superseded and variant_verdict self-tests (v0+32 / v0+37 to v0+48)
WHAT IT WAS: each self-test ANDed its checks into one flag and printed PASS or FAIL.
KILLED BY: the v0+48 logic mutants. Flipping one `and` to `or` short-circuited on the True flag, so check X was never run, and the self-test still printed PASS (5 survivors in superseded, 1 in variant_verdict). Worse: superseded's "bogus tag" case had no `kind`, so it was also flagged by the no-kind rule. The bogus-tag check was masked even unmutated, and flipping the tag lookup's `and` (line 11) went unnoticed.
CAUSE: A flag that only says "all passed" can't tell 5 passing checks from 4. And a known-bad that trips two rules can't tell you which one fired.
REPLACED BY: counted check lists with "k of k checks" pinned by the gate (superseded 7, variant_verdict 15). Each case asserts its own message; the bogus-tag case carries a valid kind.
WHY IT'S KEPT: A self-test is code too, and it needs its own known-bad. Here the known-bad is the count.
