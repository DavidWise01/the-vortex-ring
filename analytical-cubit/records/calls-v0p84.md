# v0+84 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 244 jobs · EPYC 9V74 63 · Xeon 6975P-C 56 · EPYC 7763 53 · Xeon 8573C 30 · EPYC 9V45 28 · Xeon 6973P-C 10 · Xeon 8370C 4. No call below names a machine. This sandbox: "Intel(R) Xeon(R) Processor @ 2.60GHz"; the gate runs with its own `MALLOC_*` pair removed.
- **The elision test** (new gate line **4do**, tests/elide_v0p84.py): a small program makes two 1.6 MB arrays a and b (200,001 float64 each) and evaluates an expression N times, under `strace -f -c -e trace=mmap` with `MALLOC_MMAP_THRESHOLD_=4096`, so every fresh array is one `mmap`. Mappings per expression = (count at N = 1,000 − count at N = 500) / 500, which cancels startup. The operator form `c = (a + b) * 2.0 / 2.0`: one fresh array if numpy reuses the first intermediate for the next two operations (temporary elision), three if it can't. The known-bad, `t = np.add(a, b); u = np.multiply(t, 2.0); c = np.divide(u, 2.0)`, holds a reference to each intermediate, so nothing can be reused: three everywhere.
- **The miscommit case is taught beside the classifier, not inside it.** scripts/machines.py and its v0+54 mutation record (which gate line 4bo reads, with lines 14, 33, 37, 40 and 47 tied to reasons E15 to E20) stay paired, so 4bo's pins don't move and there is nothing to re-measure. A new script, tests/miscommit_v0p84.py, runs after the harvest: a disagreeing job whose CLEAN line says "PASS (N tracked file(s) rewritten, all equal by value)" is moved to a `miscommits` list in records/machines.json when (a) its head commit changed at least N files under analytical-cubit/records/, (b) a later commit restores each of them to its blob at the head's parent, and (c) that later commit names the run, in its message or in a line it adds. New gate line **4dp** checks every listed miscommit against git, with a self-test.
- **The Lean bounds.** Upper: L ≤ ceil L·B and M ≤ ceil M·B, so L + M ≤ (ceil L + ceil M)·B. Lower: write ceil L = k + 1 (if it is 0 the bound follows from mono_L). Then k·B < L, so k < c = ceil (L + M); with c = k + j, M + k·B + 1 ≤ M + L ≤ k·B + j·B, so M ≤ j·B, ceil M ≤ j and ceil L + ceil M ≤ c + 1. Python: both bounds hold for L, M < 40 and 1 ≤ B < 9.

## Calls
| # | call |
|---|---|
| H1 | here: the operator form maps 0.9 to 1.1 fresh arrays per expression |
| H2 | on every job: the operator form maps 2.9 to 3.1 per expression |
| H3 | known-bad, here and on every job: the nested calls with every intermediate held map at least 2.9 per expression |
| H4 | here and on every job: 4dp passes, with both jobs of run 51623099403 listed as miscommits |
| H5 | known-bad, here and on every job: 4dp's self-test plants a run whose head changed no records file; it must stay a disagreement |
| H6 | here, after the harvest and the miscommit pass: `machines.py --check` passes, having read every run since the pin |
| C1 | both jobs pass |
| L276 | `Ceil.sum_le`: for B > 0, `ceil (L + M) B ≤ ceil L B + ceil M B`; no axioms |
| L277 | `Ceil.sum_ge`: for B > 0, `ceil L B + ceil M B ≤ ceil (L + M) B + 1`; no axioms |
| L278 | KnownBad85: the ceiling adding exactly (`ceil 1 2 + ceil 1 2 = ceil 2 2`) and the lower bound without its +1 (`ceil 1 2 + ceil 1 2 ≤ ceil 2 2`), both rejected by decide |

# Before the gate · appended (the calls above are unchanged)
- **4do here, `--local`, before the gate** (records/elide-local-v0p84.json; 7 s): operator 1.012 fresh arrays per expression (mmap 694 at 500, 1,200 at 1,000) · nested 3.000 (1,699, 3,199). PASS.
- **The machines harvest, then the miscommit pass, before the gate:** `machines.py` read 134 of 134 runs since the pin (266 jobs) and found two disagreements, both run 51623099403 · `machines.py --check`: FAIL · `miscommit_v0p84.py --apply`: 2 miscommits, 0 disagreements left, run 51623099403's file analytical-cubit/records/results-v0p3.json restored by b07267d, which names the run in the lines it adds · `machines.py --check`: PASS (7 CPU models, 0 disagreements, 134 of 134 runs) · 4dp alone: PASS; its self-test: PASS (caught). **H6 measured.**
- **Lean:** `Nat.right_distrib` rests on propext, so `sum_le` uses the axiom-free `Mono.rdist`.

# GATE · appended
The witness for the calls push was harvested straight after it (WITNESS: 246 pushes read, v0p84 held) and 4bg/4bm/4bn repinned and run alone, before any run · GATE: PASS, run with `env -u MALLOC_TRIM_THRESHOLD_ -u MALLOC_MMAP_THRESHOLD_` · 1342 lines · 3148 s through scripts/ts_tee.py · 4do (9.7 s): operator 1.024 fresh arrays per expression (695 at 500, 1,207 at 1,000), nested 3.000 (1,702, 3,202); PASS · 4dp (1.4 s): 2 miscommits, run 51623099403, PASS; self-test PASS (caught) · 4af: MACHINES CHECK PASS (0 disagreements, 134 of 134 runs) · 2cg: KnownBad85 2 and 2 · verdicts 631 → 637 (added 6, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 637 lines, REPORT no number moved · VERDICT NAMES PASS after one cut name was listed · CI EXPECT PASS in a clean worktree

# Scores · appended after CI and the harvests (the calls above were committed alone as 33f72ae and pushed alone; GitHub's log: 2026-12-24T23:45:33Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | here: operator form 1.012 fresh arrays per expression before the gate, 1.024 in it |
| H2 | **held** | 2.996 on both jobs (EPYC 9V45, Xeon 6973P-C) |
| H3 | **held** | nested: 3.000 here, 3.002 and 3.000 on the jobs |
| H4 | **held** | 4dp PASS here and on both jobs, both jobs of run 51623099403 listed |
| H5 | **held** | the planted run stayed a disagreement here and on both jobs |
| H6 | **held** | before the gate: `machines.py --check` FAIL (2 disagreements), then after the miscommit pass PASS, 134 of 134 runs; after CI, 135 of 135 |
| C1 | **held** | both jobs passed, first time |
| L276 | **held** | `Ceil.sum_le`: no axioms |
| L277 | **held** | `Ceil.sum_ge`: no axioms |
| L278 | **held** | KnownBad85: errors 2, by-decide 2 (gate line 2cg) |

**[nobody asked] Elision is the whole difference.** One line of numpy, `(a + b) * 2.0 / 2.0`, makes one fresh array here and three on the runners, and three everywhere when every intermediate is held. trapezoid's two extra allocations a call on the runners (v0+83) are the two intermediates this sandbox's numpy reuses and theirs can't. Why numpy can elide here and not there (numpy checks that its caller is the Python interpreter before it reuses an array; this sandbox runs Ubuntu's Python, the runners setup-python's) is not measured.
**[nobody asked] Every call held.** Of the fourteen Scores tables from v0+70 to v0+83, only v0+71 had no broken call, and one of its held calls had a part that broke.

# v0+84b · CI
Run 51696942747 on bfdcb12: both jobs passed, first time (gate A on AMD EPYC 9V45, gate B on Intel Xeon 6973P-C) · the harvests: records/elide-ci-v0p84.json, records/ci-ctx-v0p77.json, records/machines.json (135 of 135 runs, then the miscommit pass: 2 miscommits, 0 disagreements) · 4db repinned and run alone, with 4bg, 4bm, 4bn, 4bo; no records file rewritten this time · UNRUN PASS, WITNESS LIVE 247 pushes, CI WATCH PASS (2 runs checked, both green), MACHINES CHECK PASS
