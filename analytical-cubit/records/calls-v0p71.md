# v0+71 calls · committed alone and pushed alone, before any run

## Flags first
- **What "writes outside its copy" can be measured as.** Before each line runs, its copy, its own TMPDIR and its own HOME are made, and a stamp file is touched. After it runs, `find` lists every file and directory newer than the stamp under /tmp, /root and the real repo. The line's own copy, TMPDIR and HOME are allowed and only counted. The harness's own folders (/tmp/claude-*, /root/.claude*) are left out, because the harness writes there while anything runs. A deletion is not a write and isn't seen.
- **Base source only.** Each of the six lines runs once on check_clean as it is, not on its mutants. The mutation kinds change numbers, operators and logic, never a string, so no mutant can change a path. That is a reading of the kinds, stamped AMBER.
- **CI's time per gate line comes from GitHub's own timestamps.** Every log line in a CI run carries one, so a gate line's time is the gap between its header and the next. This turn's full gate runs through a timestamping tee, giving the same gaps on this machine. A new gate line 4cm runs a fixed workload (ten Python starts and a pure-Python loop) as its whole job. Its time on each machine is the scale: expected CI time for a line = local time × CI(4cm) / local(4cm).
- **The rule for "stands out", fixed now:** a line stands out when its CI time exceeds the scaled local time by more than 20 s. The gate can't read its own CI log, so the gate's known-bad uses this turn's local times as both sides (a synthetic CI log at the measured scale). The real CI comparison is a harvest after CI, committed in v0+71b and pinned by the gate from v0+72.
- **The closed form.** f·k·D + e·k·R = k·(f·D + e·R), so the rule is (f + e)·q·D ≤ k·(f·D + e·R), that is K ≥ (1 + ε)/(1 + ε·rel). The proof reuses Mono.massoc, with no Nat.mul_assoc.

## Calls
| # | call |
|---|---|
| H1 | each of the six gate lines, run alone in its own copy with its own TMPDIR and HOME, writes nothing outside them: 0 paths under /tmp, /root or the real repo |
| H2 | known-bad: a planted seventh line that touches a fixed /tmp path is named, with the path; the six real lines stay clean in the same run |
| H3 | known-bad: a 30 s sleep planted in each gate line in turn, on the synthetic CI log at the measured scale, stands out in at least 95% of placements; with no plant, no line stands out |
| H4 | the real harvest after this turn's CI: at most 3 gate lines stand out on either job (AMBER: none) |
| C1 | CI's scale from the 4cm workload is between 1.2 and 2.0 for EPYC 7763 runners, or between 0.8 and 1.4 for others (AMBER) |
| C2 | the scaled local times predict each CI job's total gate time within 15% |
| L235 | `Closed.closed`: `Near.rule e f k q R D = decide ((f + e) * q * D ≤ k * (f * D + e * R))`; no axioms |
| L236 | control: `Closed.boundary`: ε = 2/9 catches a tenth at rel = 1/2 with equality, 220 = 11·20, through the closed form; z3: the rule equals K ≥ (1 + ε)/(1 + ε·rel) |
| L237 | KnownBad72: "the threshold is 1 + ε at every rel" (ε = 1/5, a tenth, rel = 1/2) and "rel doesn't matter" (rel = 0 against rel = 1/2), both rejected by decide |

# GATE · appended
GATE: PASS · 1151 lines · 1216 s, through scripts/ts_tee.py (a first full run, 1168 s, gave records/gate-times-v0p71.json, before the CI-time known-bad was added to 4cn) · verdicts 559 → 566 (added 7, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 566 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES 304, collisions 0
