# v0+79 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 232 jobs · EPYC 9V74 59 · EPYC 7763 53 · Xeon 6975P-C 53 · Xeon 8573C 29 · EPYC 9V45 25 · Xeon 6973P-C 9 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **v0+78b's CI was still running** when these calls were written; it is read with this turn's harvest.
- **The trim switch** (`tests/trim_v0p79.py`, gate line 4df): v0+77's fault counter on 4d's copy with `MALLOC_TRIM_THRESHOLD_=268435456` (glibc keeps the freed top of its heap), and the known-bad with `MALLOC_TRIM_THRESHOLD_=0` (glibc gives the freed top back on every free). Each runs in a fresh process, with the bare loop as the reference and v0+78's probe (one fresh 1.6 MB array, the machine's own count). Printed unpinned: `GLIBC_TUNABLES` and every `MALLOC_*` variable in the environment. Here, after v0+78's CI: trim 256 MB 0.00 faults per call, trim 0 197.96.
- **The A/B run.** The workflow sets `MALLOC_TRIM_THRESHOLD_=268435456` for job B's whole gate (exported in the step's script for B only; an empty value would read as 0, so A gets nothing at all), and job A keeps the default. Both keep v0+78's per-line counter. The jobs are on two machines CI picks, so each line's B/A time ratio is compared with its kind's yardstick B/A ratio (python 4co, numeric 4cp, simulator 4cr): **relative** = (B/A of the line) / (B/A of its yardstick). Below 1 means the line sped up on B more than the machine explains. Only lines of at least 10 s on A are judged.
- **Which lines are "never faulted"**: those not in v0+78's list of lines faulting more than 10× their rate here, on this run's job A.
- **4d on B against the bare forecast**: 34.7 s × ((1 − 0.363) × B's simulator scale + 0.363 × B's bare scale (4cx)).
- **The Lean contrapositive** needs nothing new: if the far point were caught, Triple2 would carry it to the near point.

## Calls
| # | call |
|---|---|
| H1 | the env line: no `GLIBC_TUNABLES` and no `MALLOC_*` variable set on job A; on job B only `MALLOC_TRIM_THRESHOLD_` (and here, none) |
| H2 | on every job, with `MALLOC_TRIM_THRESHOLD_=268435456`, trapezoid inside 4d counts under 1 minor fault per call and takes within 25% of the bare loop's time per call |
| H3 | known-bad, here and on every job: with `MALLOC_TRIM_THRESHOLD_=0`, trapezoid inside 4d counts at least 1.8 × the probe's faults per call |
| H4 | A/B: 4d, 4c and 4cv each have relative below 0.8 (they speed up on B beyond their yardstick) |
| H5 | A/B: no judged line outside A's >10× fault list has relative below 0.75 |
| H6 | 4d on job B lands within 25% of the bare-scale forecast |
| H7 | job B's per-line faults: 4d's and 4c's faults per CPU-second on B are under 2× their rate here (trim off took their faults away) |
| H8 | known-bad: 4dd is credited with its 1,048,576 planted faults, within 1%, on both jobs (the trim setting leaves direct mmaps alone) |
| C1 | both jobs pass (the trim setting changes no pinned line) |
| L259 | `Triple2.missed`: under Triple2's conditions, `rule e′ f′ k′ q′ R′ D′ = false → rule e f k q R D = false`; no axioms |
| L260 | control at R = D = 3: K = 4/5 missed at ε = 1/5 (`Hinge.missed_fifth`) carries to missed at ε = 1 through the theorem |
| L261 | KnownBad80: "missed at ε′ ⇒ missed at a smaller ε" (`rule 1 1 5 4 1 2 = false → rule 1 5 5 4 1 2 = false`) and "missed at K ⇒ missed at a larger K" (`rule 1 5 4 5 3 3 = false → rule 1 5 5 4 3 3 = false`), both rejected by decide |

# Before the gate · appended (found here after the calls, before any gate or CI run)
**This sandbox sets two glibc variables for every process**: `MALLOC_TRIM_THRESHOLD_=268435456` and `MALLOC_MMAP_THRESHOLD_=67108864`. They are in the session's environment, not in the machine's startup environment or any profile file, so the harness sets them. The env line of 4df showed them on its first run. With both removed, 4d's copy here behaves exactly like the runners: **749.81 faults per call, 1.153 ms per call** (with them: 0.01 and 0.583). So the runners have been running glibc's defaults all along, and **"here" was the odd one out** in every comparison since v0+71 (to the extent the harness set the same variables then; I can't check earlier sessions).
**Either variable alone is not the fix.** Setting either one stops glibc adjusting the other's threshold by itself: trim alone (H2's switch) gave 781.83 faults per call here (every 1.6 MB array a fresh `mmap`); the mmap threshold alone gave 748.83 (trimmed back each call). The pair gives 0.01.
**What I changed, before any gate or CI run, because of it:** (1) every variant of 4df starts from an environment with all `MALLOC_*` variables removed, then sets its own; a "default" variant (none) and a "pair" variant (both) are added beside trim alone (H2, scored as called) and the trim-0 known-bad. (2) Job B's whole gate gets **the pair**, not the trim variable alone: the A/B test then compares glibc's defaults (A) with this sandbox's settings (B). H4 to H7 are scored against that B. (3) The trim-0 known-bad, run with the sandbox's mmap variable still set, made only 0.92 fresh arrays per call here (358.95); from glibc's defaults plus trim 0 it makes 2.00 (781.83).
**Mid-session the sandbox also changed under me**: after the last restart, its 16 KB small anonymous folios are `never` (they were `always` in v0+78), so the probe reads 391 faults (one fault a page), not 103 to 106.

# GATE · appended
The witness for the calls push was harvested straight after it (231 pushes read, v0p79 held) and 4bg/4bm/4bn repinned and run alone, before any run · the changes in "Before the gate" above were made before this gate · GATE: PASS · 1296 lines · 1853 s through scripts/ts_tee.py, with the sandbox's own MALLOC pair in the gate's environment (4df strips it inside each of its copies) · 4df here: default 748.81 faults per call at 1.131 ms, trim alone 781.83 at 1.166, the pair 0.01 at 0.570, trim 0 781.83 at 1.136 (2.00 arrays), bare 0.554 ms · verdicts 609 → 613 (added 4, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 613 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES PASS after one cut name was listed · CI EXPECT PASS in a clean worktree, workflow included

# Scores · appended after CI and the harvests (the calls above were committed alone as 8760e50 and pushed alone; GitHub's log: 2026-12-24T01:39:33Z)
| # | result | measured |
|---|---|---|
| H1 | **broke** | job A: no `GLIBC_TUNABLES`, no `MALLOC_*` (that part held). Job B ran with the pair, not trim alone, and here had the pair, not none: both are the change and the finding in "Before the gate" (tombstone 144) |
| H2 | **broke** | trim alone, on both jobs: 1563.65 faults per call (4.00 fresh arrays at 391), 2.606 ms (A) and 2.483 ms (B) against a bare 0.243 and 0.202. Setting the trim threshold alone switches off glibc's tuning of its mmap threshold |
| H3 | **held** | trim 0: 1563.65 per call on both jobs, 781.83 here; the floor is 1.8 × 391 = 703.8 |
| H4 | **held** | relative 0.32 (4d) and 0.72 (4c). 4cv has no measured kind, so the script left it out; its raw B/A is 0.49, below 0.8 × the lowest yardstick (0.8 × 0.67 = 0.54), so it holds whichever kind it is |
| H5 | **held** | 22 judged lines that weren't faulting: relative from 0.94 (4r) to 1.30 (4ck); none below 0.75 |
| H6 | **held** | 4d on B 15.6 s against the bare-scale forecast 20.5 s (−24.1%, inside 25% by 0.9 points) |
| H7 | **broke** | on B 4d made 587.2 faults per CPU-second, against 121.3 here (4.84×); 4c 244.1 against 87.2 (2.80×). Both are three orders below job A (413,613 and 159,085) |
| H8 | **held** | 4dd credited 1,050,231 (A) and 1,050,275 (B) of 1,048,576 (+0.16%, +0.16%) |
| C1 | **held** | both jobs passed, first time |
| L259 | **held** | `Triple2.missed`: no axioms |
| L260 | **held** | `Triple2.missed_control`: no axioms |
| L261 | **held** | KnownBad80: errors 2, by-decide 2 (gate line 2cb) |

**[nobody asked] The pair fixes it on the runners.** With trim 256 MB and mmap 64 MB inside 4d's copy, from glibc's defaults: 0.01 faults per call on both jobs, 0.241 ms (A) against bare 0.243, 0.199 ms (B) against bare 0.202. That is the call H2 meant to make, with the second variable it needed.
**[nobody asked] The whole of job B.** 4d took 15.6 s on B against 65.4 s on A (B/A 0.24, the machine's yardsticks 0.67 to 0.75); 4da 0.26, 4dc 0.50, 4cv 0.49. Job B's whole job took 1659 s, job A's 2387 s.
**[nobody asked] The runners' trim-alone count is twice ours.** Trim alone or trim 0 gives 4 fresh arrays per call there and 2 here. numpy is 2.5.5 there and 2.5.3 here; which of the two (or the kernel) makes the extra pair is not measured.
**[nobody asked] The known-bad of 4db kept quiet where it should.** Job B's in-context trapezoid ratio fell to 0.35, next to 4cx's 0.32, so it no longer counts as a job where the bare scale must miss; the forecast for 4d on B missed by −29.3%, the only miss past 25% in the stored runs, because B's trapezoid in context is now bare.

# v0+79b · CI
Run 51490891036 on 1655945: both jobs passed, first time (gate A on AMD EPYC 9V74, glibc defaults; gate B on AMD EPYC 9V45, the pair for the whole gate) · the harvests: records/trim-ci-v0p79.json, records/ab-v0p79.json, records/linefaults-ci-v0p78.json (now this run), records/ci-ctx-v0p77.json · 4db and 4de repinned and run alone, with 4bg, 4bm, 4bn, 4bo · UNRUN PASS, WITNESS LIVE 232 pushes, CI WATCH PASS, MACHINES CHECK 7 models, 125 of 125 runs · the v0+78b run (51483133483) passed
