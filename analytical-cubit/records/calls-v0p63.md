# v0+63 calls · committed alone and pushed alone, before any run

## Flags first
- **Where the stricter rule bites.** v0+62's rule was "a slot lands on nothing if NO mode notices it". The stricter rule judges every (mode, slot) pair on its own, for every run that mode has: a pair passes only if that mode notices that slot on that run. Pairs for runs a mode doesn't have (k beyond its run count) aren't pairs, so they're not counted. v0+62 had 112 such pairs, and 12 failed this rule.
- **What "no verdict rows moved" reads.** For untracked runs 1–4 the check is that the rows that left and the rows that arrived are both empty: the plant touches only untracked lines. For the table's run 5 (the last row flipped), the check is the same pairing the other table runs use: the rows that arrived are exactly the rows that left with PASS made FAIL, and no untracked line moved. Neither reads the variable that made the plant (graveyard 116).
- **The known-bad for the rule is v0+62's own source.** "Last turn's 12 pairs must fail the stricter rule" is checked by running the strict matrix on check_clean as committed in 0fca805, from git. It must report exactly those 12.
- **The Lean model of a family.** A fault family is a list of the (part a, part b) values each fault produces. "Changes two parts together" means every fault gives a = b. By AndOr.agree_iff, `a && b` and `a || b` then agree on every member, so nothing in the family tells them apart.

## Calls
| # | call |
|---|---|
| B1 | after the fix, the strict matrix has every (mode, slot) pair noticed in its own mode: 0 unseen of 112 |
| B2 | known-bad: an untracked self-test whose run 2 ignores the verdict rows leaves `left@2` unseen in untracked |
| B3 | the 12 pairs v0+62 named are all noticed now, each in its own mode |
| S1 | known-bad: the strict rule, run on check_clean as committed in 0fca805, reports exactly 12 unseen pairs and fails |
| S2 | the strict rule is the one the gate enforces: `conjuncts_v0p63.py --print` exits 1 on any unseen pair, and KINDS13 reads it |
| S3 | KINDS13 open 0; no logic survivor without a killing fault or a claim that holds |
| K1 | check_clean's mutation run finishes in under 35 minutes, on the first try |
| L211 | `Family.blind`: if every fault in a family gives equal parts, `a && b = a ‖ b` on every member; no axioms beyond those AndOr uses (none) |
| L212 | control: `Family.one_part_sees`: a family holding one fault with unequal parts has a member where they differ (by decide) |
| L213 | KnownBad64, "a fault that breaks both parts tells and from or": 2 claims, both rejected by decide |
