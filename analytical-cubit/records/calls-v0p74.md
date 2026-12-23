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
