# v0+83 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 244 jobs · EPYC 9V74 63 · Xeon 6975P-C 56 · EPYC 7763 53 · Xeon 8573C 30 · EPYC 9V45 28 · Xeon 6973P-C 10 · Xeon 8370C 4. No call below names a machine. This sandbox: "Intel(R) Xeon(R) Processor @ 2.60GHz", 16 KB huge pages "always" (a fresh 1.6 MB array: 106 faults here, 391 on the runners). The gate runs with this sandbox's own `MALLOC_*` pair removed.
- **4dk is frozen at v0+82, so the S = 0 copy is a new line**, **4dm** (tests/strace_v0p83.py): 4d's own script behind v0+81's wrapper with S = 0 (nothing freed first), on glibc's defaults, under `strace -f -c`, with the exit hook counting its faults in the same run.
- **The recommendation's known-bad, "here, under 3,603 mmap", is not a known-bad**: it is good news that arrives as silence. It stays as a call (H3). The known-bad is an input that must make noise: the same copy with `MALLOC_MMAP_THRESHOLD_=4096`, which maps every temporary fresh, must show at least 72,058 `mmap` (two a call), here and on every job.
- **Retiring 4dc and 4df deletes two lines from the gate**, the one kind of edit the freeze rule forbids. I do it because it was asked for and because 4dg, 4di and 4dk test the same mechanism on 4d itself. Their scripts (tests/faults_v0p78.py, tests/trim_v0p79.py) and records stay in the tree, unchanged and runnable; tests/faults_v0p78.py's probe is still used by 4dg, 4di, 4dk and 4dl. Their two verdict lines leave records/verdicts.txt. **records/retired-lines.json** lists every retired gate line with its tombstone and the verdict prefix it pinned. A new gate line, **4dn** (tests/retired_v0p83.py), checks that each listed line is gone from scripts/check.sh, its verdict gone from records/verdicts.txt and its tombstone present.
- **The Lean order.** From `Ceil.ceil_iff`: if L ≤ L′ then L ≤ L′ ≤ ceil L′ B · B, so ceil L B ≤ ceil L′ B. If B ≤ B′ then L ≤ ceil L B · B ≤ ceil L B · B′, so ceil L B′ ≤ ceil L B. Python: both hold for L < 40 and 1 ≤ B < 9.

## Calls
| # | call |
|---|---|
| H1 | on every job: with nothing freed first, strace counts at least 36,029 `mmap` for 4d's own script |
| H2 | on every job: in the same run, faults per trapezoid call lie within 10% of 749.15 (674 to 824) |
| H3 | here: with nothing freed first, under 3,603 `mmap` |
| H4 | known-bad, here and on every job: with `MALLOC_MMAP_THRESHOLD_=4096` and nothing freed first, at least 72,058 `mmap` |
| H5 | here and on every job: the gate log has no 4dc and no 4df line, and 4dn passes |
| H6 | known-bad, here: `check_clean.py --verdicts` on this turn's gate log, judged against v0+82's records/verdicts.txt, fails and names both retired verdicts (FAULTS78 and TRIM79) |
| H7 | known-bad, here and on every job: 4dn's self-test, with 4dg planted in the retired list while still in the gate, fails |
| C1 | both jobs pass |
| L273 | `Ceil.mono_L`: for B > 0 and L ≤ L′, `ceil L B ≤ ceil L′ B`; no axioms |
| L274 | `Ceil.anti_B`: for 0 < B ≤ B′, `ceil L B′ ≤ ceil L B`; no axioms |
| L275 | KnownBad84: the ceiling rising with B (`ceil 3 1 ≤ ceil 3 2`) and the ceiling adding (`ceil 1 2 + ceil 1 2 = ceil 2 2`), both rejected by decide |

# Before the gate · appended (the calls above are unchanged)
- **4dm here, `--local`, before the gate** (records/strace-local-v0p83.json; 85 s for both traced copies at once): nothing freed: brk 108,196 · mmap 109 · munmap 21 · madvise 0 · 200.08 faults per call · with `MALLOC_MMAP_THRESHOLD_=4096`: brk 41 · mmap 72,424 · munmap 72,334 · 206.16 faults per call · probe 103.
- **The retirement is done before the gate**, because 4dn checks it in the gate: the two lines deleted from scripts/check.sh, their two verdicts (FAULTS78, TRIM79) deleted from records/verdicts.txt (627 → 625 lines), tombstones 150 and 151 written, records/retired-lines.json written. 4dn alone: PASS; its self-test: PASS (caught).
- **records/results-v0p3.json was rewritten again** by running 4bg/4bm/4bn/4bo alone after the calls push, the same 2.22e-15 as tombstone 149. Restored from git before anything else ran.
- **`Ceil.mono_L` and `Ceil.anti_B`** are in a new block that reopens `namespace Ceil`; v0+82's block is untouched.

# GATE · appended
The witness for the calls push was harvested straight after it (WITNESS: 243 pushes read, v0p83 held) and 4bg/4bm/4bn repinned and run alone, before any run · GATE: PASS, run with `env -u MALLOC_TRIM_THRESHOLD_ -u MALLOC_MMAP_THRESHOLD_` · 1329 lines, no 4dc and no 4df line · 3163 s through scripts/ts_tee.py (v0+82's: 4100 s, on a different sitting) · 4dm (95.1 s): nothing freed: brk 144 · mmap 109 · munmap 21 · **0.14 faults per call**; threshold 4096: brk 41 · mmap 72,420 · munmap 72,330 · 209.15 per call; PASS · 4dn: PASS, self-test PASS (caught) · 4dg in the same gate: 197.07 per call (1.86 arrays) · 2cf: KnownBad84 2 and 2 · verdicts 625 → 631 (added 6, removed 0; the two retired verdicts were removed before the gate) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 631 lines, REPORT no number moved · VERDICT NAMES PASS after one cut name was listed · CI EXPECT PASS in a clean worktree · **H6 measured:** `check_clean.py --verdicts` on this log against v0+82's records/verdicts.txt: FAIL, exit 1, but its printed diff stops after two hunks and both are v0+83 additions, so it names neither retired verdict. Against v0+83's verdicts with only FAULTS78 and TRIM79 put back: FAIL, it names FAULTS78 and shows TRIM79's hunk header, cut before the line
