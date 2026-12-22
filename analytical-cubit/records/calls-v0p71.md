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

# Scores · appended after the runs and the harvest (the calls above were committed alone as c7c786c and pushed alone; GitHub's log: 2026-12-22T22:04:01Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | each of the six lines alone in its own copy, TMPDIR and HOME: 0 paths written under /tmp, /root or the real repo, here and on both CI runners |
| H2 | **held** | the planted line: /tmp/isolate_planted_v0p71 named (with /tmp itself, whose time a new entry changes); 4ay beside it: 0 |
| H3 | **held** | synthetic CI at scale 1.58, ±10% jitter: no line stands out without a sleep; a 30 s sleep stands out in 166 of 166 placements |
| H4 | **held** (the AMBER part broke) | run 51190611973: 2 lines stand out on each job, the same 2 on both: 4ai (known-bad steps at 1x and 16x: 502 s against 412 expected on A, 397 against 313 on B) and 4d (simulator calls v0+3: 58 against 35, 52 against 26) |
| C1 | **held** (AMBER) | neither runner was EPYC 7763: gate A on Xeon Platinum 8573C, scale 1.18; gate B on Xeon 6973P-C, scale 0.90 (both within 0.8–1.4) |
| C2 | **held** | scaled local times against each job's gate total: A predicted 1367 s, measured 1488 (+8.8%); B predicted 1040, measured 1192 (+14.6%, inside 15% by 0.4) |
| L235 | **held** | `Closed.factor`, `Closed.closed`: no axioms |
| L236 | **held** | `Closed.boundary`: 220 = 11·20 through the closed form, no axioms; z3: the rule equals the closed form, and the closed form equals K ≥ (1 + ε)/(1 + ε·rel); K* = 11/10 at ε = 2/9, 12/11 at ε = 1/5 and rel = 1/2, 6/5 at rel = 0 |
| L237 | **held** | KnownBad72: errors 2, by-decide 2 (gate line 2bt) |

**What H4 shows: one workload can't scale every line.** The two lines that stand out are the same on both runners, and both are numeric simulators (numpy and scipy). 4cm's workload is Python starts and a pure-Python loop. Against their scaled times, 4ai ran 1.22× on A and 1.27× on B, and 4d 1.66× and 2.0×: a different kind of work, not a planted sleep. **The workload is also too small:** 4cm takes 0.25 s here, so the scale rests on a quarter-second gap between two log lines. **[nobody asked]** The search first reported /root/.ccr-cache-drop, which the workspace's network proxy writes on its own; /root/.ccr* is now left out with the harness's folders. **[nobody asked]** A gate line whose header prints after its work (the Lean known-bad lines print "2 known-bad … errors=2" once Lean has run) gets the next gap, not its own. The same shift happens here and in CI, so the comparison holds, but those lines' times sit one line late.

# v0+71b · CI
Run 51190611973 on 5c107db: both jobs passed (gate A on Xeon Platinum 8573C, 25 min; gate B on Xeon 6973P-C, 21 min) · ISOLATE v0+71 PASS on each (0 paths outside on both runners) · the harvest (records/ci-time-v0p71.json): scale A 1.18, B 0.90; predicted against measured +8.8% and +14.6%; 4ai and 4d stand out on both · harvests: unrun PASS, witness v0p71 held (live 206 pushes), CI watch PASS, machines 107 of 107, 0 disagreements · the ocho, the index row and WORKFLOW T616–T622 ride in this commit, after the harvest they report
