# v0+80 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 236 jobs · EPYC 9V74 60 · Xeon 6975P-C 54 · EPYC 7763 53 · Xeon 8573C 29 · EPYC 9V45 27 · Xeon 6973P-C 9 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **The local gate on glibc's defaults.** This sandbox sets `MALLOC_TRIM_THRESHOLD_=268435456` and `MALLOC_MMAP_THRESHOLD_=67108864` for every process (v0+79, tombstone 144). This turn's gate runs with both removed (`env -u` on the gate command), so here matches the runners as they come. v0+79's gate, with the pair, gave 4d 32.2 s and 4cv 65.7 s here.
- **The forecast for 4d here**: 34.7 s (the three-sitting base, records/gate-times-v0p75.json) + 36,029 trapezoid calls × (1.162 − 0.566) ms = 34.7 + 21.5 ≈ 56 s.
- **The quiet lines**: the 23 lines of at least 10 s in v0+79's local gate that are not in v0+79's job-A faulting list (4ai, 4bg, 4c, 4cp, 4cv, 4d, 4da) and are not 4dc to 4df (whose copies set their own memory settings). Local sittings vary per line by up to 1.4× (records/gate-times-v0p75.json), so their call is on the median.
- **Both CI jobs on the pair.** The workflow exports the pair for both jobs' gates. The step on glibc's defaults that stays is 4df's own "default" copy (every copy starts from an environment with `MALLOC_*` removed). A new gate line, **4dg**, reads 4df's output and turns that copy into a verdict, at no extra run: at least 1.8 × the probe's faults per call. Its own known-bad: the same reading with the defaults copy at 0.01 faults per call (as if the strip had failed) must report FAIL.
- **The machine-free call for 4d** uses the simulator yardstick 4cr on the same job: 4d ÷ 4cr was 18.1 on v0+79's job A (defaults) and 5.8 on job B (the pair).
- **The Lean threshold.** With q·D ≤ k·R, write k·R = q·D + B. If k ≤ q, q = k + d and the rule reduces to f·(d·D) ≤ e·B. If q < k, the threshold's left side is 0 and the rule holds outright. Python: 65,072 cases in 0..6, 0 mismatches; without the condition, 1,891 mismatches in 0..4.

## Calls
| # | call |
|---|---|
| H1 | control, here: 4df's environment line in this turn's gate reads "no GLIBC_TUNABLES, no MALLOC_* variable" |
| H2 | here: 4d's time in this turn's gate lies within 25% of the forecast 56 s (42.0 to 70.0 s) |
| H3 | known-bad, here: 4d run alone after the gate with the sandbox's pair kept lands below 42.0 s, so the forecast misses it |
| H4 | here: 4cv (the profiled copy of 4d) takes at least 15 s longer than in v0+79's gate (65.7 s) |
| H5 | here: the 23 quiet lines' median time ratio (this gate / v0+79's) lies within 0.9 to 1.1, and none of them rises by more than 15 s |
| H6 | CI: job A's 4d takes under 26.2 s (0.4 × its v0+79 time of 65.4 s) |
| H7 | CI, on every job: 4d ÷ 4cr is under 9 |
| H8 | control, CI, on every job: 4df's environment line shows `MALLOC_MMAP_THRESHOLD_=67108864 · MALLOC_TRIM_THRESHOLD_=268435456` |
| H9 | known-bad, here and on every job: 4dg passes (glibc's defaults inside 4d's copy give at least 1.8 × the probe's faults per call), and its self-test with the defaults copy at 0.01 per call reports FAIL |
| C1 | both jobs pass |
| L262 | `Threshold.threshold`: under q·D ≤ k·R, `Near.rule e f k q R D = decide (f * ((q - k) * D) ≤ e * (k * R - q * D))`; no axioms |
| L263 | controls through the theorem, at R = 4, D = 3, K = 4/5: `rule 3 1 4 5 4 3 = true` (equality: 60 = 60) and `rule 2 1 4 5 4 3 = false` |
| L264 | KnownBad81: the threshold without its condition (`rule 1 1 1 1 1 2` against the threshold form's true) and the threshold with e and f swapped (at 3 1 4 5 4 3), both rejected by decide |

# Before the passing gate · appended (the calls above are unchanged)
- **The first try didn't run.** The gate was started without Lean on the path and stopped at line 0 (GATE: FAIL, "NO LEAN ON PATH"). Nothing else ran.
- **The second was stopped by the session, not by the gate.** Started as a background command with the default 30-minute limit, it was stopped at 4df. The work session had also been restarted during it. Its 4d took 59.8 s on glibc's defaults. Nothing it wrote is kept.
- **The sandbox moved.** After that restart this sandbox runs on a slower machine: the three yardsticks took 1.21 (4co), 1.36 (4cp) and 1.32 (4cr) times their v0+79 time in the failed gate, and 1.10, 1.21 and 1.05 in the passing one. Calls H2, H3 and H5 were written against v0+79's machine and are scored as written; the yardstick-scaled reading is given beside them.
- **The third gate failed on 4dg** (its log is not kept). 4df's "default" copy, the stand-in 4dg read, gave 0.06 faults per call on glibc's defaults, while 4d's own run in the same gate took 69.5 s. Run alone on the defaults with the exit hook, 4d's own script counted 26,990,367 minor faults (749 per trapezoid call); with the pair, 6,897. Five more runs of the copy with environments padded by 0 to 16,000 bytes all gave about 0.06. So the copy no longer behaves like 4d on this machine (tombstone 145). **H9 as written broke here.**
- **Changed before the passing gate:** 4dg now runs 4d's own script once more, from an environment with every `MALLOC_*` removed, counts its faults through the exit hook, and requires at least 1.8 × the probe per trapezoid call (749.12 here, 1.92 arrays). Its self-test reading (0.01 per call) fails as it must. Run once with the pair leaked in on purpose, it fails: 0.19 per call. It costs one more 4d run per gate.
- **H3's known-bad, measured:** 4d's own script alone with the sandbox's pair kept took 41.1 s wall, against the forecast band 42.0 to 70.0 s.

# GATE · appended
The witness for the calls push was harvested straight after it (234 pushes read, v0p80 held) and 4bg/4bm/4bn repinned and run alone, before any run · GATE: PASS, run with `env -u MALLOC_TRIM_THRESHOLD_ -u MALLOC_MMAP_THRESHOLD_` (glibc's defaults) · 1305 lines · 2339 s through scripts/ts_tee.py (v0+79's, with the pair: 1853 s) · 4df's environment line: "no GLIBC_TUNABLES, no MALLOC_* variable"; its default copy 0.06 faults per call, as in the failed gate · 4dg: 4d's own script 26,990,213 faults, 749.12 per trapezoid call, PASS · 4d 64.9 s, 4cv 86.8 s · verdicts 613 → 617 (added 4, removed 0); 4dg's verdict reads as "PASS FAIL" in records/verdicts.txt because its self-test clause says "FAIL, as it must" · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 617 lines · VERDICT NAMES PASS · CI EXPECT PASS in a clean worktree, workflow included · **[nobody asked] caught by a control:** REPORT first said results-v0p8.json's B3 had moved 7.72e-14 (7.7 × its tolerance). The move came from my own two runs of 4l after the gate (see Scores), which rewrite that file; restored from git, REPORT: no number moved

# Scores · appended after CI and the harvests (the calls above were committed alone as 377a493 and pushed alone; GitHub's log: 2026-12-24T03:18:57Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | 4df's environment line here: "no GLIBC_TUNABLES, no MALLOC_* variable" |
| H2 | **held** | 4d on glibc's defaults 64.9 s, inside 42.0 to 70.0 s (v0+79's gate with the pair: 32.2 s). The machine changed under the call: this gate's yardsticks ran 1.05 to 1.21 × v0+79's |
| H3 | **held** | 4d's own script alone with the pair kept: 41.1 s, under 42.0 by 0.9 s, measured on the slower sitting |
| H4 | **held** | 4cv 65.7 → 86.8 s (+21.1) |
| H5 | **broke** | median ratio 1.229 (4cf); scaled by each line's yardstick, 1.154. Largest rise 4l, +53.4 s (71.9 → 125.3). 4l is not the allocator: run alone, it counted 4,843 faults on the defaults and 4,572 with the pair, and took 76.9 and 88.0 s. The quiet lines slowed with the sitting, not the setting |
| H6 | **broke** | job A landed on an Intel Xeon Platinum 8573C, not v0+79's EPYC 9V74: 4d 34.3 s, against 26.2. On the last 8573C job, on the defaults (run 51377986838, v0+75), 4d took 62.7 s |
| H7 | **broke** | 4d ÷ 4cr: 9.88 on A (8573C), 5.31 on B (EPYC 9V74) |
| H8 | **held** | both jobs' 4df environment line: `MALLOC_MMAP_THRESHOLD_=67108864 · MALLOC_TRIM_THRESHOLD_=268435456` |
| H9 | **broke** as written | here, 4df's copy gave 0.06 faults per call on the defaults and the first 4dg failed (tombstone 145). Its replacement, 4d's own script on the defaults, passed here (749.12 per call) and on both jobs (749.15, 26,991,272 faults on each); its self-test reading failed as it must. On both runners 4df's copy still gave 748.86 |
| C1 | **held** | both jobs passed, first time |
| L262 | **held** | `Threshold.threshold`, `Threshold.key`: no axioms (the core subtraction lemmas carry propext, so two of them are reproved by induction) |
| L263 | **held** | `control_edge`, `control_below`: no axioms |
| L264 | **held** | KnownBad81: errors 2, by-decide 2 (gate line 2cc) |

**[nobody asked] The pair on a Xeon.** On job A, the 8573C, the pair took 4d's trapezoid in context from 2.93 × here's (v0+75, defaults) to 1.11 ×; 4d's forecast from its own profile missed by −6.5%. On B the in-context ratio fell to 0.44.
**[nobody asked] Where the copy and the line part.** On the runners 4df's copy and 4d's own script agree (748.86 and 749.15 per call). Here, on this sandbox's new machine, they don't (0.06 and 749.12). Which part of the heap decides it is not measured.

# v0+80b · CI
Run 51517982816 on 16ca50a: both jobs passed, first time (gate A on Intel Xeon Platinum 8573C, gate B on AMD EPYC 9V74, both with the pair for the whole gate) · the harvests: records/here-v0p80.json (CI times), records/ci-ctx-v0p77.json · 4db repinned and run alone, with 4bg, 4bm, 4bn, 4bo · UNRUN PASS, WITNESS LIVE 235 pushes, CI WATCH PASS, MACHINES CHECK 7 models, 127 of 127 runs
