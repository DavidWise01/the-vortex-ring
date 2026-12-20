# v0+54 calls · committed alone and pushed alone, before any run

## Flags first
- **The witness is GitHub's activity log**, not my commits. For each push it records the ref, the commit the ref moved to (`after`) and a timestamp. A calls commit is *witnessed alone* if some push's `after` is exactly that commit, and no push of a later commit of the turn (a strict descendant, on any ref) has an earlier timestamp.
- **The calls push carries `[skip ci]`.** The workflow runs on a push to any branch, and the gate pins calls_order.py's output exactly, so a calls-only push would run a gate that must fail. GitHub still records a push that skips CI.
- **The gate reads a record, not the network.** `calls_order.py --witness` (run here, after the pushes) copies the activity entries into `records/push-witness.json`. The gate checks that record offline, and `--witness --live` compares it with the API again, so anyone can redo it. The record can be wrong only if GitHub's log is.
- **At gate time the work hasn't been pushed yet**, so "no later commit pushed before the calls" can only be read as "none so far". After the work push, the v0+54b step refreshes the record, and the same rule must still hold.
- **mutate_gate runs a script's gate lines in a copied work folder.** calls_order.py reads git history, so if that copy has no `.git`, its base run fails and no mutant can be scored. I don't know yet which it is.

## Calls
| # | call |
|---|---|
| W1 | GitHub's log shows this calls commit as the `after` of a push to main, timestamped before any push of a later v0+54 commit |
| W2 | v0p53 fails the witness: 902f72f was never a push head (it went up inside 430dfff's push) |
| W3 | self-test on made-up logs: calls pushed alone then work → held; both in one push → broke; work pushed to another ref before the calls → broke |
| M1 | the four kinds on machines.py and calls_order.py, marked by instruction: at least one real gap in calls_order.py (it is new and its self-test checks only booleans) |
| M2 | after fixes, every survivor in code under test is backed by a measured reason, as in v0+51 |
| L184 | `Baseline.add_breaks`: if the untracked lines and the named list agree on every count, adding any line breaks that; via List.count, no Mathlib |
| L185 | `Baseline.drop_breaks`: dropping one copy of a named line breaks it too |
| L186 | KnownBad55, "adding one line keeps the counts equal": 2 concrete claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 8f0f63c and pushed alone, [skip ci], at 2026-12-20T00:04:42Z by GitHub's log)
| # | result | measured |
|---|---|---|
| W1 | **held so far** | GitHub's push log: a push to main with `after` = 8f0f63c at 2026-12-20T00:04:42Z, and no later v0+54 commit pushed yet. The work push follows; v0+54b refreshes the record and the rule must still hold |
| W2 | **held** | v0p53: never the head of a push (902f72f went up inside 430dfff's push) |
| W3 | **held** | self-test on made-up logs: alone then work → held; together → broke; work first elsewhere → broke (two more cases added after mutation, below) |
| M1 | **held** | first run: machines 61/77, calls_order 81/98. Three real gaps: calls_order L24 (no log with two pushes in a list, so `[0]` vs `[-1]` invisible); machines L25 (the window self-test read check()'s exit code but not its printed word); machines L37 VISIBLE (4af's loose "PASS (caught)" matched the window line and hid a FAIL, 098) |
| M2 | **held** | after fixes: machines 65/78, calls_order 93/109; 29 survivors, each backed by E15–E21; `--kinds4` fails on an uncovered survivor (its known-bad) |
| L184 | **held** | `Baseline.add_breaks`: propext, Quot.sound |
| L185 | **held** | `Baseline.drop_breaks`, but not as first written: it used core's `List.count_erase_self`, which rests on Classical.choice. Replaced by `Baseline.count_erase_mem`, my own induction (propext only); then propext, Quot.sound |
| L186 | **held** | KnownBad55: errors 2, by-decide 2 (gate line 2bc) |

**[nobody asked] The first harvest read 0 pushes and its live compare said "matches" (097).** `gh repo view` uses GraphQL, which this environment refuses; the slug came back empty. Fixed: slug from the git remote; an empty read exits 1.

## GATE
GATE: PASS, 676 lines. Verdicts, as a multiset: +11 −2, each reviewed (CALLS ORDER v0p54, WITNESS ×4, KINDS4 ×4, the equiv self-test with seven planted reasons and the window self-test under their new text; the two old texts gone). Record 359 → 368. Untracked: 3, all named, none new. On the real log: VERDICTS PASS; both flips caught (exit 1); FRAME, UNTRACKED and TABLE self-tests PASS. Whole-log diff against v0+53: every difference is this turn's. 3b: 672 → 678 = Baseline's 4 + 2 that Lean generated from `omega`.

**[nobody asked] CI never ran on the work commit (099).** ed9a65b's message quoted the skip marker while describing the calls push, and GitHub matches it anywhere in the message. A follow-up commit carries the refreshed witness record (GitHub's log after the work push: the calls at 00:04:42Z, the work at 00:32:43Z, nothing of this turn in between, **W1 held for good**) so CI runs on everything.

## v0+54b · CI
Run 50560816788 on 4090930 (the follow-up; ed9a65b itself got none, 099): gate (A) on AMD EPYC 7763, gate (B) on Intel Xeon 6975P-C, both success. In each job's log: GATE: PASS; VERDICTS: PASS (368); CALLS ORDER: PASS; **WITNESS v0p54: held**, WITNESS v0p53: broke, WITNESS: PASS; KINDS4: PASS. ci_watch: PASS. Harvests afterwards: machines (line below); the witness record read again from GitHub after both later pushes, and the live compare matches it.
Harvest after CI: MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 71 of 71 runs since the pin)
