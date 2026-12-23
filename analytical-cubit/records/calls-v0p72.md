# v0+72 calls · committed alone and pushed alone, before any run

## Flags first
- **The two yardsticks are new gate lines, not an edit to 4cm.** 4co runs a pure-Python workload and 4cp a numpy workload (matrix products and FFTs), each about 3 s here and each its whole line's job, so each has its own gap in the log. 4cm stays as it was.
- **"Loads numpy or scipy" is measured, not read from the source.** The first full gate of this turn runs with a small sitecustomize on PYTHONPATH. As each Python process exits, it writes its exit time and whether numpy or scipy is in its sys.modules. A gate line is numeric if any process that exited during its gap loaded either. Processes started with their own PYTHONPATH (the mutation tracer's) aren't seen. If nearly every line turns out numeric, the label is useless, and I'll say so.
- **The real known-bad needs this turn's CI.** "With the kinds swapped, 4ai and 4d stand out again" is run on this turn's harvest, after CI, and committed in v0+72b. The gate can't read its own CI log, so its known-bad is synthetic: local times, python lines at scale 1.0, numeric lines at 1.4, ±10% jitter.
- **The stamp's tick.** After touching the stamp, a probe file is written, and rewritten every millisecond until its time is past the stamp's. Only then does the line start. The hardest known-bad skips bash and runs `touch` on a fixed /tmp path straight after that wait. The same 20 runs are also done the old way, without the wait, to see whether the old way could miss.
- **The Lean hypotheses.** The proof needs 0 < D (with D = 0 the rule holds for every K, so nothing follows from it). It does not need R′ < D′. I'll prove it with 0 < D and keep R′ < D′ out.

## Calls
| # | call |
|---|---|
| H1 | the measured kinds: fewer than half of the gate lines are numeric, and 4ai and 4d both are |
| H2 | this turn's CI, scaled by kind: 0 gate lines stand out on either job |
| H3 | known-bad on this turn's CI: with the kinds swapped, 4ai and 4d both stand out again, on both jobs |
| H4 | known-bad in the gate (synthetic, python 1.0, numeric 1.4, ±10%): kinds right, 0 lines stand out; kinds swapped, 4ai stands out |
| H5 | the waited stamp: a fixed /tmp touch straight after it is named in 20 of 20 runs; the six gate lines still write 0 outside (AMBER: without the wait, at least 1 of 20 is missed) |
| C1 | the two yardsticks disagree: on at least one CI job the numeric scale is over 1.15× the python scale |
| C2 | scaled by kind, each job's gate total is predicted within 10% |
| L238 | `RelMono.larger_rel`: for 0 < D and R·D′ ≤ R′·D, `rule e f k q R D = true → rule e f k q R′ D′ = true`; no axioms |
| L239 | controls: ε = 1/5 misses a tenth at rel 0 and catches it at rel 1/2 (decide); caught at rel 3/4 follows from rel 1/2 through the theorem |
| L240 | KnownBad73: "a larger rel catches less" (rel 3/4 misses the tenth) and "D = 0 is fine" (D = 0 to rel 0), both rejected by decide |

# GATE · appended
GATE: PASS · 1164 lines · 1145 s, through scripts/ts_tee.py · verdicts 566 → 573 (added 7, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 573 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES 311, collisions 0, cut names 5 (one new, listed) · the first full gate (1221 s, with scripts/kindhook on PYTHONPATH) failed on purpose-free grounds: its isolation lines named the hook's own log, /tmp/kind72.txt, as a write outside each copy; it gave records/gate-kinds-v0p72.json and no verdicts

# CI run 1 · appended
Run 51205884640 on e72e4e5: gate B (Xeon Platinum 8370C) passed; **gate A (AMD EPYC 9V45) failed**. Two lines on A: 4cp's numeric workload (112 products of 900×900 matrices and 112 FFTs) exited with signal 11 after 0.45 s; and 4cq's isolation counted 1 path written outside 4bi's copy, which the test didn't name. Rethought rather than retried: a yardstick must not call code the measured lines don't call at that size, so 4cp now runs elementwise maths, cumulative sums and sorts with no BLAS and no FFT (tombstone 136); the isolation test now names any path it counts. Job B's numbers on the old yardstick also showed it was the wrong kind: its numeric scale was 0.58× the python scale, because BLAS on that Xeon is fast while the gate's numeric lines are elementwise, and 9 numeric lines stood out. The failure is acknowledged in records/ci_seen.json.
GATE (second): PASS · 1164 lines · 1286 s, through scripts/ts_tee.py · verdicts unchanged at 573 · every line's local seconds in records/gate-kinds-v0p72.json now come from this one run (the first run's 4co took 3.2 s, this one's 4.5 s: mixing the two runs' times would have skewed the numeric scale)

# CI run 2 · appended
Run 51216041053 on 2767bf6: **gate B (AMD EPYC 9V45) failed**: one pinned line differed. isolate_v0p72's self-test printed whether the old way (no wait) named all 20 instant writes, and on that runner it did: "named all 20", against "fewer than 20" here. The new numeric yardstick ran clean on the same CPU family that crashed the old one. Rethought: how many instant writes slip past the old way depends on a machine's file clock (3 and 9 of 20 named in two runs here, 20 of 20 there), so it is a reading about the machine, not a property of the test, and it is no longer printed. Only the waited count, 20 of 20, is. The failure is acknowledged in records/ci_seen.json. H5's AMBER part (without the wait, at least 1 of 20 missed) held here and failed on the EPYC 9V45.

# Scores · appended after the third CI run and its harvest (the calls above were committed alone as 4a75dac and pushed alone; GitHub's log: 2026-12-22T23:28:08Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | 36 of 171 gate lines numeric (a Python process in the line loaded numpy or scipy); 4ai and 4d both numeric; 4co python, 4cp numeric |
| H2 | **broke** | run 51222323346: gate B (Xeon 6973P-C): 0 lines stand out. Gate A (AMD EPYC 7763): 9 stand out, all numeric (4ad, 4ai, 4c, 4d, 4i, 4j, 4l, 4n, 4o), each 2.2× to 2.6× its local time while the numeric yardstick said 1.41× |
| H3 | **held** | kinds swapped: 4ai and 4d stand out on both jobs (B: exactly those two; A: the same nine as with the kinds right, so on A the known-bad doesn't tell right from swapped) |
| H4 | **broke**, then amended | the synthetic known-bad: on the fixed 20 s rule, 4ai stood out with the kinds right (its ±10% jitter on 336 s is 34 s). From v0+72 a line stands out when it runs over by 20 s and by 10%; on that rule, kinds right 0, swapped 4ai and 4l |
| H5 | **held** (AMBER: held here, failed on CI) | after the wait, 20 of 20 named, here and on every runner; the six lines write 0 outside. Without the wait, here 3 and 9 of 20 were named in two sets of runs; on an EPYC 9V45 runner, all 20 (CI run 2) |
| C1 | **held** | numeric over python: A 1.41/1.36 = 1.04×; B 1.09/0.80 = 1.37× (over 1.15 on B) |
| C2 | **broke** | scaled by kind: B predicted 1252 s, measured 1174 (−6.2%); A predicted 1776, measured 2389 (+34.5%) |
| L238 | **held** | `RelMono.core`, `RelMono.larger_rel`: no axioms. 0 < D used; R′ < D′ not needed |
| L239 | **held** | `miss_zero`, `catch_half` by decide; `catch_three_quarters` through the theorem from rel 1/2; no axioms |
| L240 | **held** | KnownBad73: errors 2, by-decide 2 (gate line 2bu) |

**Two CI runs failed before this one passed, and both are mine.** Run 1: the numpy yardstick (900×900 products, FFTs) died with signal 11 on an EPYC 9V45 (tombstone 136); its replacement has no BLAS and no FFT. Run 2: I had pinned the old way's instant-write count, which is the machine's file clock, not the test's. **What A's nine lines say:** they are one family, all numeric, all about 2.4× their local time on the EPYC 7763, while both yardsticks said under 1.45×. Big-array elementwise numpy is still the wrong kind for them. **[nobody asked]** The first full gate, run with the exit hook, failed its isolation lines: the hook's own log, /tmp/kind72.txt, was named as a write outside every copy. The instrument caught a real write nobody planted.

# v0+72b · CI
Run 51222323346 on 3eebd8b: both jobs passed (gate A on AMD EPYC 7763, 41 min; gate B on Xeon 6973P-C, 20 min), after runs 51205884640 and 51216041053 failed and were acknowledged · the harvest (records/ci-kind-v0p72.json): B python 0.80, numeric 1.09, 0 standing out, −6.2%; A python 1.36, numeric 1.41, 9 numeric lines standing out, +34.5% · harvests: unrun PASS, witness v0p72 held (live 211 pushes), CI watch PASS (6 acknowledged failures), machines 111 of 111, 0 disagreements · the ocho, the index row and WORKFLOW T623–T631 ride in this commit, after the harvest they report
