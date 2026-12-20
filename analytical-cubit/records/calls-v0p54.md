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
