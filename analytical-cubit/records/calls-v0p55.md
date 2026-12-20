# v0+55 calls · committed alone and pushed alone, before any run

## Flags first
- **What "every pushed work commit gets a CI run" will mean.** A push *head* (the commit a push moves a ref to) is a *work head* unless it is calls-only (touches exactly one `records/calls-v0pNN.md`). A work head whose push touched `analytical-cubit/**` or the workflow (the workflow's own path filter) must have a dot-gate run. Calls-only heads are exempt: they skip CI on purpose.
- **Two checks, split by what they need.** `push_rules.py --markers` reads git alone (offline, a gate line): from v0+54's calls commit on, a commit whose message holds the skip marker must be calls-only. `push_rules.py --unrun` reads GitHub's push log and its run list (network, run here each turn like the witness), writes `records/unrun.json`, and the gate checks that record offline.
- **ed9a65b is the known-bad from real history, and it stays flagged.** It is listed by name as acknowledged (099), so every run prints it as caught. A new unacknowledged one fails.
- **A new script, not an edit to calls_order.py or ci_watch.py,** so their mutation records still describe their source.
- **The marker itself appears in this file only inside backticks in prose that describes it**; the calls commit's message carries it on purpose. The work commit's message must not (099).

## Calls
| # | call |
|---|---|
| P1 | `--markers` on real history from v0+54's calls on: 8f0f63c and this turn's calls commit carry the marker and are calls-only; ed9a65b carries it and isn't → flagged, acknowledged; no other commit carries it |
| P2 | `--unrun` on GitHub's log since v0+54's calls push: one work head without a run (ed9a65b), acknowledged; 0 unacknowledged; the calls heads exempt |
| P3 | self-tests on made-up histories: a work head with no run is flagged; a calls-only head with no run is not; a work head whose push touched only paths outside the filter is not |
| K1 | blind_sweep, jump_sim, sign_modes, ldx_sweep by kind, instruction marks: pooled first-run catch rate in code under test between 50% and 85% |
| K2 | at least 2 of the 4 scripts have a real gap of v0+51's kind (a verdict tested, the numbers behind it not) |
| K3 | after fixes every survivor is backed by a measured reason |
| L187 | `Substr.any_monotone`: if any line of a log satisfies a check, it still does after a line is added, at either end |
| L188 | `Substr.all_breaks`: an every-line check can be turned from true to false by adding one line; the general statement, plus a concrete control |
| L189 | KnownBad56, "adding a line can make an any-line check fail": 2 concrete claims, both rejected by decide |
