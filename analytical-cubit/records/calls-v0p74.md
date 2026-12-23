# v0+74 calls · committed alone and pushed alone, before any run

## Flags first
- **The CPU models CI has assigned, listed before these calls were written** (records/machines.json, every job since the pin, read by `tests/call_cpu_v0p74.py --list`): 7 models in 214 jobs · EPYC 9V74 56 · EPYC 7763 49 · Xeon 6975P-C 49 · EPYC 9V45 24 · Xeon 8573C 24 · Xeon 6973P-C 8 · Xeon 8370C 4. A call below that names a machine says "on any job where", and is scored **not drawn** if no job this turn is that machine. The check refused v0+73's own C1 ("on runner A's kind of machine (EPYC 7763, if drawn)"): it named a machine without that phrase.
- **What 4ai and 4d run.** 4d is one process, `tests/run_calls_v3.py`, single-threaded numpy (OPENBLAS_NUM_THREADS=1 everywhere). 4ai is `scripts/known_bad_steps.py`: it copies the tree 38 times and runs 38 scorer processes two at a time (a pool of 2). So 4ai is the gate's one line that runs two heavy processes at once, and it copies files; 4d is neither.
- **This machine:** 2 cores, 1 thread per core. GitHub's ubuntu-24.04 runner is 4 vCPUs; if those are 2 cores × 2 threads, 4ai's two workers can share one core. That is a guess, AMBER, and C3 tests its premise.
- **The probe.** The exit hook (scripts/kindhook) gets more fields: when the process was exec'd (from /proc), its own CPU (user + system), and the bytes it read and wrote. 4ai and 4d run with the hook and print one unpinned PROCTIME line: the line's own wall, how much of it Python processes were alive for, their CPU, bytes moved, and nproc / threads per core. In CI the log gap comes from GitHub's timestamps, so the gap, the line's own wall and the process time can be set side by side.
- **Reading it.** Gap ≈ process time ⇒ the time is inside the processes; process CPU ≈ process wall ⇒ it's work, not waiting. A gap well past process time ⇒ start-up or disk outside them.
- **The known-bad's cost, said up front.** The planted 30 s sleep goes at the top of a copy of 4d's script, which then stops, so the gate pays 30 s, not 30 + 36. The full version (sleep, then the whole script) runs once here, as a record.
- **The check ran on this file's first draft and refused it:** H5 named its own known-bad's unseen model. The call now describes it without naming it.
- **The Lean hypotheses are 0 < f, R < D, 0 < q** (Mono needs R < D; with rel above 1 a smaller ε can lose the catch, KnownBad75).

## Calls
| # | call |
|---|---|
| H1 | here, 3 runs each: Python processes are alive for at least 97% of 4ai's and of 4d's own wall; 4d's CPU is at least 90% of its process wall; 4ai's summed process CPU is at least 1.6× its line wall (two workers busy); the 3 line walls of each are within 5% of each other |
| H2 | on every job: Python processes are alive for at least 95% of 4ai's and of 4d's log gap, so the offset is inside the processes, not start-up or disk outside them |
| H3 | on every job: 4d's process CPU is at least 90% of its process wall, so its offset is CPU work, not waiting |
| H4 | known-bad, here and on every job: with 30 s of sleep planted in a copy of 4d's script, the process is alive at least 30 s, its CPU stays under 2 s, and under 1 s of the line falls outside it; the unplanted copy is alive under 2 s |
| H5 | `tests/call_cpu_v0p74.py`: this file passes (each machine named is a seen model, each phrased "on any job where"); its self-test refuses a call naming a model never seen and a call naming a seen model without that phrase, by line; v0+73's calls file is refused on C1, by line |
| C1 | on any job where the CPU is an EPYC 7763, 4d's process CPU in CI is at least 1.5× its CPU here |
| C2 | on every job, 4ai and 4d still stand out under v0+73's three-kind forecast, and each job's gate total is predicted within 10% |
| C3 | on every job, the runner shows 4 CPUs with 2 threads per core (AMBER: GitHub's standard runner) |
| L244 | `Triple.caught`: for 0 < f, R < D, 0 < q, ε′ ≤ ε (e′·f ≤ e·f′), rel′ ≥ rel (R·D′ ≤ R′·D) and k·q′ ≤ k′·q, `rule e f k q R D = true → rule e′ f′ k′ q′ R′ D′ = true`, composed from Mono, RelMono and KMono; no axioms |
| L245 | control: a quarter too loose (k = 5, q = 4) is caught at ε = 1/10, rel = 3/4, through the theorem from the tenth at ε = 1/5, rel = 1/2 |
| L246 | KnownBad75: "a larger ε keeps the catch" (`rule 1 1 5 4 1 2 = true`) and "rel above 1 changes nothing" (`rule 1 1 3 4 2 1 = true → rule 0 1 3 4 2 1 = true`), both rejected by decide |

# GATE · appended
First sitting: GATE: FAIL on gate line 4bn alone (WITNESS v0p74: not in the record). I had pushed the calls and not run the witness harvest (`calls_order.py --witness`) before the gate; the gate caught my missed step. Harvested (216 pushes read, v0p74 held), 4bg/4bm/4bn repinned and run alone, then the whole gate again · second sitting: GATE: PASS · 1196 lines · 1426 s, through scripts/ts_tee.py · verdicts 580 → 589 (added 9, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 589 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES PASS · CI EXPECT PASS in a clean worktree (it fails in the working tree, as it should: the undeclared-change self-test sees the uncommitted files) · the two sittings are two more local samples of 4ai and 4d: 436.9 and 402.0 s; 35.9 and 35.3 s

# Scores · appended after CI and the harvests (the calls above were committed alone as ba95fed and pushed alone; GitHub's log: 2026-12-23T13:00:31Z)
| # | result | measured |
|---|---|---|
| H1 | **broke** | the parts about the processes held: alive ≥ 99.9% of each line, 4d's CPU ≥ 0.99 of its alive time, 4ai's CPU ≥ 1.95× its line (two workers). The part about this machine broke: 4ai's three walls 481.5, 434.2, 504.3 s (spread 16.1%), 4d's 37.1, 36.9, 39.5 s (7.0%). The two gate sittings add 436.9 / 402.0 s and 35.9 / 35.3 s |
| H2 | **held** | run 51357030768: Python processes alive for 100.0% of 4ai's gap and 99.9% of 4d's, on both jobs (A EPYC 9V74: 513.8 s and 62.4 s gaps; B EPYC 7763: 865.7 s and 83.3 s) |
| H3 | **held** | 4d's CPU / alive: 1.00 on A and on B. The offset is CPU work inside the process |
| H4 | **held** | here and on both jobs: the planted copy alive 30.07 to 30.09 s, CPU 0.07 s; the unplanted copy alive 0.07 to 0.08 s. Once here, the sleep followed by the whole script: alive 72.6 s, CPU 42.3 s, exit 0 |
| H5 | **held** | this file: 1 machine named, phrased, seen · self-test: both refusals by line · v0+73's calls: refused on C1 by line. **[nobody asked]** It also refused this file's first draft (H5 named its own known-bad's unseen model) |
| C1 | **held** (drawn) | job B was an EPYC 7763: 4d's CPU 37.6 s here (mean of three) → 83.2 s there, 2.21× |
| C2 | **broke** | totals held (A −9.5%, B +1.1%); 4ai stood out on both, but 4d stood out only on A. On B the simulator yardstick ran 1.87× (1.64× the numeric one), enough to cover 4d (83.3 s against 66.6 expected, over by 16.7 s, under the 20 s floor); 4l stood out instead (151.9 against 123.7) |
| C3 | **held** | both jobs: 4 CPUs, 2 threads per core |
| L244 | **held** | `Triple.caught`: no axioms |
| L245 | **held** | `Triple.quarter_tenth_three_quarters` through the theorem from `RelMono.catch_half`: no axioms |
| L246 | **held** | KnownBad75: errors 2, by-decide 2 (gate line 2bw) |

**What the probe says, line by line.** **4ai** on A: CPU 1017.9 s against 928.2 here, **1.10×**, the same as the simulator yardstick's 1.09×. Its work scales like everything else. What stands out is the base: the forecast divides by v0+73's local 395 s, and this machine has since run 4ai in 402 to 504 s. So 4ai's offset is this machine's own drift, not CI. **4d** is the opposite: its CPU is 1.65× here on A and 2.21× on B, while the yardstick that runs the same stepper says 1.09× and 1.87×. Something in run_calls_v3 itself costs more CPU on those AMD parts than the stepper does. **The draw:** C1's EPYC 7763 came up this time (49 past jobs of 214), and on it the simulator yardstick ran 1.64× the numeric one: v0+73's C1 premise would have held there.

# v0+74b · CI
Run 51357030768 on d88ef32: both jobs passed, first time (gate A on AMD EPYC 9V74, gate B on AMD EPYC 7763) · the harvests: records/proctime-ci-v0p74.json (every PROCTIME field, with the log gap), records/ci-kind-v0p74.json (v0+73's three-kind forecast on this run; v0+73's own record left as it was), and records/pin-audit-v0p73.json, now six runs (this one differs between its machines on 4d, 4s, 4ai, 4ap and 4ct, none pinned) · gate lines 4cs and 4cu repinned for the sixth run and the CI record, 4bg/4bm/4bn for the witness, each run alone · harvests: unrun PASS, witness v0p74 held (live 217 pushes), CI watch PASS, machines 115 of 115, 0 disagreements · the ocho, the index row and WORKFLOW T640–T648 ride in this commit
