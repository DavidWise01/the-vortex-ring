# v0+62 calls · committed alone and pushed alone, before any run

## Flags first
- **v0+61's "7 slots land on nothing" was partly an artifact of how it was counted.** The fault measurement stopped at a survivor's first kill and tried faults only in the modes where survivors sat, so "noticed" was filled in patchily. I'll measure the full matrix instead: every fault, alone, in every self-test mode. A slot lands on nothing only if no mode notices it. Two causes stay real. No mode has 8 child runs, so k = 8 can't land anywhere. And several runs check counts but not rows: table runs 1–4; untracked runs 5–7; the verdict and verdict-flip runs.
- **Rows checked without the 116 mistake.** Each new rows check reads its expectation from somewhere other than the variable that made the plant:
  - table, one row and six rows: the expected rows are the first PASS table verdicts in `table_verdicts(base)`, with PASS made FAIL;
  - untracked, seven long lines: the new lines are exactly `set(body) − set(base)` (the planted body against the base, not `longs`);
  - untracked, six missing: the missing lines are what the .named file holds and the record doesn't, read back from the file;
  - untracked, outside the temp dir: nothing moved;
  - verdict and verdict-flip: every row that left says LIT (or cleared), every row that arrived says DEAD (or NOT cleared), and they pair up one for one.
- **A reason becomes a claim about parts.** Each named reason is turned into an assertion that runs: a copy of check_clean that prints the reason's parts at its line, run under every fault in the family. "Falls together" means the parts are equal (both True or both False) under every fault. "Equivalent" (± under an absolute value, an outside move only made bigger) is checked directly on `within`, read from check_clean's own source, over every precision class and a grid of moves. If a claim ever fails, its survivors lose "named" and KINDS12 fails.
- **The shorter self-test needs one more fault in its family.** 83's reason speaks of "a diff that lies on equal records", which no fault in v0+61's family makes. I'll add it (`lies`).

## Calls
| # | call |
|---|---|
| R1 | all 13 named reasons become claims that run, and all 13 hold under the shorter's fault family (length, zero, lies) and the value grid |
| R2 | known-bad: an extra fault that makes only line 83's second part False (a length change reported as 'len' on the first such diff only) breaks 83's claim, and KINDS12 marks 83's two survivors unbacked |
| R3 | the claims run in the gate (a gate line), not only once into a record |
| S1 | with the new rows checks and k capped at each mode's run count, the full matrix has 0 slots that land on nothing |
| S2 | known-bad: a copy whose untracked self-test ignores run 6's rows shows which@6 landing on nothing in untracked |
| S3 | the new rows checks kill at least 3 of check_clean's current survivors; KINDS12 open 0 |
| K1 | check_clean's mutation run finishes in under 35 minutes, on the first try |
| L208 | `AndOr.agree_both_true` and `AndOr.differ_one_false`: for Bools, a && b = a ‖ b when both are true, and differs when exactly one is; no axioms |
| L209 | control: `AndOr.agree_both_false`: with both false they agree again |
| L210 | KnownBad63, "and and or agree whenever one part is false": 2 claims, both rejected by decide |
