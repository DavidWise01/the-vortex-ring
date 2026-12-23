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
