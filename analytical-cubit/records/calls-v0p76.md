# v0+76 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 220 jobs · EPYC 9V74 58 · Xeon 6975P-C 50 · EPYC 7763 50 · Xeon 8573C 26 · EPYC 9V45 24 · Xeon 6973P-C 8 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **The environment restarted during the pause.** /proc/stat shows a machine up for about a minute. The repo, the records and my helper files are intact; v0+75b's CI (51386680397) passed.
- **The fourth yardstick, 4cx** (`tests/calib_v0p76.py`): `np.trapezoid` over 200,001 points, the same call 4d's `F` makes, repeated for about 3 s, then checked against its closed form. Its scale on a job is CI time over local time.
- **The two-part forecast for 4d** (`tests/ci_two_v0p76.py`): 4d's base × ((1 − s) × the simulator scale + s × the long-list scale), with s = 0.362, the mean long-list share of v0+75's three profiles (trapezoid, diff, ufunc reduce and F's own time, over the total: 0.361, 0.366, 0.360). **AMBER:** that share is measured under the profiler, which inflates the stepper's 716,218 small calls more than the long list's 36,029, so 4d's plain long-list share is probably higher than 0.362. The base for every line is v0+75's three-sitting mean; 4cx's base is this turn's gate (one sitting, spread 0). Stand-out rule unchanged: past 20 s, past 10%, past the line's spread × its scale. Known-bad: s = 0.
- **Other load** (`tests/otherload_v0p76.py`): 4ai's gate line reads the first line of /proc/stat at its start and end (bash `head`, no Python). Busy CPU on all cores = user + nice + system + irq + softirq ticks. Other load = busy − the CPU of 4ai's own processes (from the exit hook). Steal (the hypervisor's) is printed beside it, not inside it. Unpinned. **What this machine can show:** its /proc/stat is this sandbox's own view, so "other" here means other processes in this sandbox; on a CI runner it is the runner's VM.
- **Known-bad for other load:** in the gate, a 3 s spinning process that is not the line's, run beside a 3 s line, must count as about 3 s of other load. Here, once, a full 4ai run with a busy loop pinned beside it for the whole run: the other load must come near the loop's own CPU, and the line must run longer than the plain runs.
- **The local runs** for the call below: 4ai three times plain with other load measured, plus the gate's own 4ai. I will keep the sandbox idle while they run.
- **The Lean statement** is proved for 0 < f + e (wider than 0 < f; with f = 0 and e > 0 it still holds). The known-bad uses f = e = 0, where the rule reads 0 ≤ 0.

## Calls
| # | call |
|---|---|
| H1 | the long-list yardstick 4cx runs here in 2 to 5 s, and its closed-form check passes here and on every job |
| H2 | on every job, with the two-part forecast, 4d does not stand out, and its forecast is within 10% of its measured time |
| H3 | known-bad: with s = 0, 4d stands out on v0+75's job A (EPYC 9V74), using the profile's trapezoid ratio as the stand-in long-list scale before this turn's CI; and on this turn's CI, on any job where the long-list scale is at least 2× the simulator scale |
| H4 | on every job, the long-list scale is at least 1.8× the simulator scale (the long list is the slow kind on runners) |
| H5 | here, of 4ai's plain runs (three alone, one in the gate), the slowest has the most other load |
| H6 | known-bad here: the planted busy loop shows as other load within 15% of its own CPU, and that 4ai run is longer than every plain one |
| H7 | the gate's other-load self-test: a 3 s spinner beside a 3 s line counts as 2.5 to 3.5 s of other load, here and on every job |
| C1 | on every job, other load during 4ai is under 10% of 4ai's own CPU (the runner is otherwise idle) |
| C2 | on every job, the gate total under the forecast (with 4d in two parts) is within 10% |
| L250 | `RelOne.eq`: for 0 < f + e and 0 < R, `rule e f k q R R = decide (q ≤ k)`; and `RelOne.eq_f` for 0 < f; no axioms |
| L251 | controls through the theorem: `rule 1 5 5 4 3 3 = true`, `rule 1 5 4 5 3 3 = false` |
| L252 | KnownBad77: "R = 0 is fine" (`rule 1 1 1 2 0 0 = decide (2 ≤ 1)`) and "f + e = 0 is fine" (`rule 0 0 1 2 3 3 = decide (2 ≤ 1)`), both rejected by decide |

# GATE · appended
The witness for the calls push was harvested straight after it (222 pushes read, v0p76 held) and 4bg/4bm/4bn repinned and run alone, before any run · four local runs of 4ai first (three plain, one with a busy loop beside it), the sandbox otherwise idle · GATE: PASS · 1242 lines · 1575 s, through scripts/ts_tee.py · verdicts 594 → 599 (added 5, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 599 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES PASS · CI EXPECT PASS in a clean worktree · 4cx ran 3.31 s in the gate (records/gate-times-v0p76.json, written after it); gate line 4cy, which had read no 4cx base during the gate, repinned and run alone

# Scores · appended after CI and the harvests (the calls above were committed alone as 3e8d279 and pushed alone; GitHub's log: 2026-12-23T19:07:32Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | 4cx: 3.0 s alone, 3.31 s in the gate; closed-form check True here and on both jobs |
| H2 | **broke** | run 51429778215, two Intel Xeons (A 6973P-C, B 6975P-C): the long-list scale was 0.93 and 0.89, so the two-part forecast for 4d was 33.3 s and 31.0 s; 4d measured 57.9 and 53.7 s (+74%, +73%). 4d stands out on both (tombstone 140) |
| H3 | **held**; the CI part **not drawn** | with s = 0, 4d stands out on v0+75's job A (stand-in scale 3.36). No job this turn had a long-list scale at least 2× its simulator scale |
| H4 | **broke** | long-list scale / simulator scale: 0.95 on A, 1.00 on B |
| H5 | **held**, for an empty reason | lines 499, 497, 443, 438 s; other load 6.2, 5.8, 5.5, 5.3 s. The order matches, but other load runs at 0.012 s per second in every run: it tracks the run's length, not its cause. The slow runs are slow in their own CPU (971 and 980 s against 872 and 864 s) |
| H6 | **held** | the planted loop: other load 475.1 s against its own 468.6 s (1.4% apart); that run took 716 s |
| H7 | **held** | 3.03 s of other load here (gate), 3.05 s on A, 3.04 s on B; alone 0.02 to 0.03 s |
| C1 | **held** | other load during 4ai: 9.6 s (1.0% of its own CPU) on A, 5.7 s (0.7%) on B; steal 0.0 s on both |
| C2 | **held** | gate totals −0.2% (A), −1.4% (B), 4d's miss included |
| L250 | **held** | `RelOne.eq`, `RelOne.eq_f`: no axioms |
| L251 | **held** | `RelOne.caught`, `RelOne.missed` through the theorem: no axioms |
| L252 | **held** | KnownBad77: errors 2, by-decide 2 (gate line 2by) |

**What the Intel jobs showed.** The profile ran in the same jobs (gate line 4cv). Inside 4d, `np.trapezoid` took 2.68× (A) and 2.36× (B) its time here; every stepper function took 0.82× to 1.12×. Per call: 1.09 ms and 0.96 ms inside 4d on A and B, against 0.58 and 0.56 ms for the same call alone in 4cx; here, 0.41 ms inside 4d against 0.62 ms alone. Same function, same arrays, same sizes: the cost depends on what runs around the call. On v0+75's AMD jobs the profile's own in-context ratio did forecast 4d within 5%; an isolated yardstick does not. Profiled system time was 37.6 s (A) and 32.2 s (B) against 10.8 s here, close to the size of trapezoid's extra (24.6 s and 19.9 s), so page faults from its temporary arrays are my next suspect (AMBER: the profiler's own clock calls are system time too). **[nobody asked]** 4ai stood out on both Intel jobs too, with other load at 1.0% and 0.7%: its offset is not other load on the runners either.

# v0+76b · CI
Run 51429778215 on 8243841: both jobs passed, first time (gate A on Intel Xeon 6973P-C, gate B on Intel Xeon 6975P-C) · the harvests: records/ci-two-v0p76.json, records/otherload-ci-v0p76.json, and records/profile4d-ci-v0p76.json (this run's 4cv profiles, kept apart from v0+75's record, which 4cy reads) · gate line 4cy repinned for the run, 4bg/4bm/4bn for the witness, each run alone · harvests: unrun PASS, witness v0p76 held (live 223 pushes), CI watch PASS, machines 119 of 119, 0 disagreements · the ocho, the index row and WORKFLOW T657–T664 ride in this commit
