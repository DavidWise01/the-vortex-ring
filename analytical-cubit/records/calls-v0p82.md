# v0+82 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 244 jobs · EPYC 9V74 63 · Xeon 6975P-C 56 · EPYC 7763 53 · Xeon 8573C 30 · EPYC 9V45 28 · Xeon 6973P-C 10 · Xeon 8370C 4. No call below names a machine. This sandbox: "Intel(R) Xeon(R) Processor @ 2.60GHz", with its own `MALLOC_*` pair set for every process; the gate runs with both removed, as v0+81's.
- **The recommendation's "here, under 100 in total" is not what I call.** strace counts every `mmap` from the start of the process, and starting Python and loading numpy and scipy maps their libraries: hundreds of calls before the first trapezoid. The property the recommendation meant is "not one per call", so the call is a tenth of one per call: under 3,603.
- **How the syscalls are counted** (new gate line **4dk**, tests/strace_v0p82.py): 4d's own script behind v0+81's wrapper (one array of S bytes freed first), on glibc's defaults, under `strace -f -c -e trace=brk,mmap,munmap,madvise`; the counts are read from strace's summary table. S = 1.75 MB (the call) and S = 1.55 MB (the known-bad), run at once. If strace is missing the line fails, it does not skip. The workflow installs strace before the gate (`sudo apt-get install -y strace`).
- **The runners' own edge** (new gate line **4dl**, tests/heap_v0p82.py, reusing v0+81's runner): S = 3.0 MB, 3.5 MB and 40 MB (the known-bad), faults per trapezoid call from the exit hook. If 4 temporaries are live on the runners, their heap top is about 4 × 1,600,016 + 131,072 = 6,531,136 bytes and the edge about 3,265,568 bytes: 3.5 MB (a 3,502,080-byte mapping) is over it, 3.0 MB (3,002,368) under it. Here, both are over this sandbox's 1,665,552-byte edge.
- **The axiom-free ceiling.** `Ceil.search L B fuel c` returns c if L ≤ c·B (tested with `Nat.ble`, through `cond`), else searches from c + 1 with one less fuel; `Ceil.ceil L B = Ceil.search L B L 0`. With B ≥ 1 the answer is at most L, so L fuel is enough. Python: the same search against (L + B − 1) / B, L < 60 and 1 ≤ B < 12: 0 mismatches.

## Calls
| # | call |
|---|---|
| H1 | here: with S = 1.75 MB freed first, strace counts under 3,603 `mmap` and under 3,603 `munmap` for 4d's own script |
| H2 | on every job: with S = 1.75 MB freed first, strace counts at least 36,029 `mmap` and at least 36,029 `munmap` |
| H3 | known-bad, here and on every job: with S = 1.55 MB freed first, strace counts at least 72,058 `brk` |
| H4 | on every job: S = 3.5 MB gives under 1 fault per trapezoid call, and S = 3.0 MB gives at least 1.8 × the probe |
| H5 | here: S = 3.0 MB and S = 3.5 MB both give under 1 fault per trapezoid call |
| H6 | known-bad, here and on every job: S = 40 MB in 4dl gives at least 1.8 × the probe |
| H7 | known-bad, here, before the gate: 4dk run with no strace on its path fails |
| C1 | both jobs pass |
| L269 | `Ceil.ceil_iff`: for B > 0, `L ≤ e * B ↔ Ceil.ceil L B ≤ e`; no axioms |
| L270 | `Ceil.catches`: under q·D < k·R, `Near.rule e f k q R D = decide (Ceil.ceil (f * ((q - k) * D)) (k * R - q * D) ≤ e)`; no axioms |
| L271 | `Ceil.agree`: `Ceil.ceil L B = (L + B - 1) / B` for every L < 60 and 1 ≤ B < 12, by decide |
| L272 | KnownBad83: the floor version (`Ceil.ceil 3 2 = 3 / 2`) and the search with too little fuel (`Ceil.search 7 1 3 0 = 7`), both rejected by decide |

# Before the gate · appended (the calls above are unchanged)
- **H7 measured before the gate:** 4dk run with `PATH=/nonexistent`: "STRACE82: FAIL · strace is not on the path; the line does not skip", exit 1.
- **4dk here, before the gate** (records/strace-local-v0p82.json; 113 s for both traced copies at once): S = 1.75 MB brk 56 · mmap 104 · munmap 16 · madvise 0 · S = 1.55 MB brk 108,112 · mmap 106 · munmap 18 · madvise 0. The recommendation's "under 100 in total" would have broken on startup alone (104 mmap). The trim-and-grow cycle takes three brk per call here (108,112 / 36,029 = 3.0: two grows, one trim), not two.
- **4dl here, before the gate** (records/heap-local-v0p82.json; 146 s): 3.0 MB 0.09 faults per call · 3.5 MB 0.09 · 40 MB 200.08 · probe **106**.
- **This sandbox's huge-page setting changed again.** The 16 KB transparent huge pages now read "always" (they read "never" in v0+80 and v0+81, when the probe was 391). A fresh 1.6 MB array now costs 106 faults, so every fault count here is about a quarter of v0+81's. Every call above is written against the probe or against syscall counts, so none changes; the v0+81 lines judged against 749 (4di's unpinned "within 10% of 749") will read differently.
- **The workflow** installs strace before the gate.

# GATE · appended
The witness for the calls push was harvested straight after it (239 pushes read, v0p82 held) and 4bg/4bm/4bn repinned and run alone, before any run · GATE: PASS, run with `env -u MALLOC_TRIM_THRESHOLD_ -u MALLOC_MMAP_THRESHOLD_` (4dj: declared defaults, found none) · 1335 lines · 4100 s through scripts/ts_tee.py · 4dk (72.4 s): S = 1.75 MB brk 56 · mmap 104 · munmap 16 · madvise 0; S = 1.55 MB brk 108,110 · mmap 106 · munmap 18 · madvise 0; PASS · 4dl (133.5 s): 3.0 MB 0.09, 3.5 MB 0.09, 40 MB 195.07 faults per call (the floor 190.8, a margin of 2.2%), probe 106; PASS · 2ce: KnownBad83 2 and 2 · verdicts 622 → 627 (added 5, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 627 lines · REPORT first said records/results-v0p3.json moved by 2.22e-15 (0.22 × its tolerance): the gate's own run rewrites that file, and on this machine it came out different in the last place. Restored from git, not committed; REPORT: no number moved · VERDICT NAMES PASS after one cut name was listed · CI EXPECT PASS in a clean worktree, workflow included

# Scores · appended after CI and the harvests (the calls above were committed alone as 648cb83 and pushed alone; GitHub's log: 2026-12-24T16:23:41Z)
**A correction first:** the GATE section says the witness harvest read "239 pushes". I wrote that number from memory; the harvest's own output was not kept, only "v0p82 held". After the work push it reads 241.

| # | result | measured |
|---|---|---|
| H1 | **held** | here, 1.75 MB: mmap 104, munmap 16 (under 3,603) |
| H2 | **broke** | both jobs (EPYC 9V74, EPYC 7763), 1.75 MB: mmap 111, munmap 12, but brk **144,126**, four per call. The extra array comes from the heap, not a mapping (tombstone 148) |
| H3 | **held** | 1.55 MB brk: 108,110 here, 108,114 on both jobs (three per call; the floor 72,058) |
| H4 | **broke** | 3.5 MB 0.22 (held), but 3.0 MB **0.25** on both jobs, not a refault |
| H5 | **held** | here: 3.0 MB 0.09, 3.5 MB 0.09 |
| H6 | **held** | 40 MB: 195.07 here (floor 190.8, a 2.2% margin), 749.16 on both jobs (floor 703.8) |
| H7 | **held** | before the gate, with no strace on the path: FAIL, exit 1 |
| C1 | **broke** | both jobs failed. The gate passed on both; then CLEAN found it had rewritten records/strace-local-v0p82.json and records/heap-local-v0p82.json, which 4dk and 4dl wrote on every run (tombstone 149) |
| L269 | **held** | `Ceil.ceil_iff`: no axioms |
| L270 | **held** | `Ceil.catches`: no axioms |
| L271 | **held** | `Ceil.agree`, by decide: no axioms either; evaluating `/` by decide never unfolds `Nat.div_eq` |
| L272 | **held** | KnownBad83: errors 2, by-decide 2 (gate line 2ce) |

**[nobody asked] Three live, not four.** Every runner count fits three of trapezoid's temporaries live at once when 1.75 MB is freed first: (3 × 1,600,016 − 131,072) / 4,096 = 1,139.89 pages a call (v0+81 measured 1,139.85), three grows and one trim (4 brk a call; measured 4.0003), and an edge at 2,465,560 bytes, between 1.75 MB and 3.0 MB. With 1.55 MB freed, two live (3 brk a call), as here.
**[nobody asked] The v0+81b run was red.** Run 51623099403 failed CI EXPECT on both jobs: the v0+81b commit carried this sandbox's rewrite of records/results-v0p3.json (2.22e-15 in R4), and the runners reproduce the v0+24b value. I did not watch that run. The file is restored to its v0+24b value in v0+82b, and both failed runs are acknowledged in records/ci_seen.json (tombstone 149).
**[nobody asked] The runners agree with each other again**, to the count, across an EPYC 9V74 and an EPYC 7763: 144,126 / 111 / 12 and 108,114 / 113 / 14.

# v0+82b · CI
Run 51636679326 on 1a7876b: **both jobs failed**, on CLEAN only (GATE: PASS on gate A, EPYC 9V74, and gate B, EPYC 7763; strace 6.8 installed on both) · the harvests: records/strace-ci-v0p82.json, records/heap-ci-v0p82.json · the fix rides in this b-commit: 4dk and 4dl write their local records only with `--local` (run alone here after the fix: both pass, no tracked record touched), results-v0p3.json back to its v0+24b value · runs 51623099403 and 51636679326 acknowledged with reasons · this commit's own CI run is the check of the fix
