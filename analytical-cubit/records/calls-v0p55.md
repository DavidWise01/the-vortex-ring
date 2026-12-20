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

# Scores · appended after the runs (the calls above were committed alone as 6e248c0 and pushed alone; GitHub's log: 2026-12-20T01:28:54Z)
| # | result | measured |
|---|---|---|
| P1 | **held** | `--markers` on real history: 8f0f63c and 6e248c0 carry the marker and are calls-only; ed9a65b carries it and isn't → flagged, acknowledged; no other commit carries one |
| P2 | **held** | `--unrun` on GitHub's log since v0+54's calls: 5 push heads; ed9a65b the only work head with no run, acknowledged; 4090930 and 5b5e285 have runs; the two calls heads exempt |
| P3 | **held** | self-test on made-up histories: only the work head with no run is flagged; markers caught in two spellings and as the skip-checks trailer; calls commits not flagged |
| K1 | **broke** | pooled first-run catch in code under test 79/169 = 47%, under the 50% I called |
| K2 | **held** | real gaps in all 4: blind_sweep, jump_sim, sign_modes print lines that changed while the gate passed (VISIBLE: unpinned); jump_sim's crossing, flip_c and ksim met only fixtures where 5 / 1 = 5 × 1; ldx_sweep's fixtures used a base gap of exactly 1, so dividing by it and multiplying by it agreed |
| K3 | **held** | fixes: gate line 4bq pins every printed line of the four scripts; jump_sim's self-test recomputes every flip point, crossing and k_sim from the committed record; ldx_sweep's adds a half-unit gap with exact values. After fixes 110/177 = 62%; 67 survivors, each backed by E14 or E22–E25; `--kinds5` fails on an uncovered survivor |
| L187 | **held** | `Substr.any_monotone_cons` (no axioms), `Substr.any_monotone_append` (propext) |
| L188 | **held** | `Substr.all_breaks` (no axioms) and the control `the_098_shape` (no axioms) |
| L189 | **held** | KnownBad56: errors 2, by-decide 2 (gate line 2bd) |

**Most survivors were true equivalences, measured.** blind_sweep's fit_p needs only one variable centred, so three centring mutants change the slope by at most 6.8e-11 relative over 1,500 random fits. An exact power law gives its exponent for any positive RS (11 of 11). ldx_sweep multiplies by ±1, which equals dividing by ±1 bit for bit (0 of 100,000 differ). jump_sim's crossing/ksim mutants all recompute the record: its need is 585.5, nowhere near any changed candidate.

**[nobody asked] One of my reasons was refuted by its own check (100).** E24's first draft claimed the JUMP line's stake indices held equal values; E24 printed DEAD. The measured reasons were simpler: an empty list, and the same top verdict.

**The picture's first crack crossed into neighbouring panes in 23 of 40 draws.** Its check measured that from the drawing. The crack now grows only inside its pane.

## GATE
GATE: PASS, 725 lines. Verdicts, as a multiset: +19 −2, each reviewed (MARKER ×2, MARKERS, UNRUN, PUSH RULES SELF-TEST, WITNESS v0p55, CALLS ORDER v0p55, KINDS5 ×6, the jump_sim and ldx_sweep self-tests under their new text, twice each since 4bq prints them too, and the blind_sweep and sign_modes self-test lines, newly tracked through 4bq). Record 368 → 385. Untracked: 3, all named, none new. On the real log: VERDICTS PASS; both flips caught (exit 1); FRAME, UNTRACKED and TABLE self-tests PASS. Whole-log diff against v0+54: every difference is this turn's; E21's line now reads 55 of 55 calls files, 3 under the rule, so its pin moves each turn, like 4bm's. 3b: 678 → 682, Substr's 4, none generated.

## v0+55b · CI
Run 50569328866 on dfa6345 (the work push; its message carries no skip marker, checked before committing): gate (A) on Intel Xeon Platinum 8573C, gate (B) on AMD EPYC 9V74, both success. In each job's log: GATE: PASS; VERDICTS: PASS (385); MARKERS: PASS; UNRUN: PASS; KINDS5: PASS; WITNESS v0p55: held. Harvests afterwards: unrun — 6 push heads since v0+54's calls, the work head dfa6345 has its run, only the acknowledged ed9a65b without one; witness — GitHub's log: calls 01:28:54Z, work 02:15:23Z, v0p55 held, the live compare matches; ci_watch PASS; machines (line below).
Harvest after CI: MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 73 of 73 runs since the pin)
