# v0+78 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 228 jobs · EPYC 9V74 58 · Xeon 6975P-C 53 · EPYC 7763 52 · Xeon 8573C 28 · EPYC 9V45 24 · Xeon 6973P-C 9 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **v0+77b's CI (51463…) was still running when these calls were written**; it will be read with this turn's harvest.
- **Software, read before any run.** Here: Python 3.13.18, numpy 2.5.3, glibc 2.39, kernel 6.18 (a Firecracker VM), transparent huge pages `madvise`. The workflow pins ubuntu-24.04 (glibc 2.39), Python 3.13 (setup-python, latest patch) and **numpy 2.5.5**, and sets `NPY_ENABLE_CPU_FEATURES=X86_V3`, which the gate here doesn't. So numpy differs between here and CI. I hadn't noticed that before this turn.
- **The allocator switch** (`tests/faults_v0p78.py`, gate line 4dc): v0+77's fault counter on 4d's copy three more times, each in a fresh process: `MALLOC_MMAP_THRESHOLD_=67108864` (blocks under 64 MB come from glibc's reused heap, not fresh `mmap`); numpy's huge-page advice off (`numpy._core.multiarray._set_madvise_hugepage(False)` before the script); and the known-bad, `MALLOC_MMAP_THRESHOLD_=4096` (every block of 4 KB or more is a fresh `mmap`, so trapezoid's two 1.6 MB temporaries are fresh every call: 781 pages). Plus the bare loop as the reference, and one versions line. **Cost:** four 4d-sized runs per gate (about 2.5 min here, more on the runners).
- **The fault count on every line** (`tests/linefaults_v0p78.py`): the exit hook adds each process's minor and major faults (`ru_minflt`, `ru_majflt`). This turn's gate runs with the hook on for every line, here and in CI (the workflow sets `KIND72_OUT` and `PYTHONPATH` for the gate step and prints the hook's records in a later step). Each process is assigned to the gate line whose window holds its exit time; a line's faults per CPU-second = its processes' faults / their CPU. 4ai and 4d keep their own hook files (gate lines' own `KIND72_OUT`); their PROCTIME summary now also appends them to the whole-gate file before deleting. Only lines with at least 0.5 s of process CPU are ranked.
- **The known-bad for the line list:** a new short gate line, 4dd, writes 256 fresh 16 MB `mmap`s page by page (about 1 M faults). It must top the faults-per-CPU-second ranking, here and on every job. It can't top the "runner over here" list, because it faults the same everywhere; it tests the attribution, not the ratio.
- **The Lean triple with the hinge** needs 0 < f, R ≤ D, 0 < D, 0 < q.

## Calls
| # | call |
|---|---|
| H1 | the versions line: glibc 2.39 here and on every job; numpy 2.5.3 here and 2.5.5 on every job |
| H2 | known-bad, here and on every job: with `MALLOC_MMAP_THRESHOLD_=4096`, trapezoid inside 4d counts at least 700 minor faults per call |
| H3 | on every job, with `MALLOC_MMAP_THRESHOLD_=67108864`: trapezoid inside 4d counts under 1 minor fault per call, and its time per call is within 25% of the bare loop's in the same job |
| H4 | on every job, with numpy's huge-page advice off, trapezoid inside 4d still counts within 5% of 748.86 faults per call (huge pages are not the cause) |
| H5 | here, all three new variants but the known-bad leave faults inside 4d at 0.00 per call |
| H6 | the gate with the hook on every line passes here and on both jobs (the hook changes no pinned line) |
| H7 | the line list: on every job, 4d's faults per CPU-second are more than 10× its value here; on any job where 4l stands out, 4l's are too |
| H8 | known-bad: the planted line 4dd tops the faults-per-CPU-second ranking here and on every job |
| C1 | on every job, the gate total under v0+77's in-context forecast is within 10% |
| L256 | `Triple2.caught`: for 0 < f, R ≤ D, 0 < D, 0 < q, ε′ ≤ ε, rel′ ≥ rel, k·q′ ≤ k′·q: caught → caught; Hinge, RelMono, KMono composed; no axioms |
| L257 | control: at R = D = 3, K = 5/4 at ε = 1 carries to ε = 1/5, rel = 1, K = 11/8, through the theorem |
| L258 | KnownBad79: "0 < D can be dropped" (`rule 10 1 2 10 0 0 = true → rule 6 6 6 10 2 9 = true`) and "0 < q can be dropped" (`rule 7 5 0 0 0 9 = true → rule 3 4 4 4 7 8 = true`), both rejected by decide |

# GATE · appended
The witness for the calls push was harvested straight after it (228 pushes read, v0p78 held) and 4bg/4bm/4bn repinned and run alone, before any run · **the known-bad changed before the gate** (tombstone 142): its first run here gave 205.96 faults per call, not ≥ 700; this sandbox's kernel maps anonymous memory 16 KB per fault, and one fresh 1.6 MB array costs 103 to 106 faults here. Its test is now ≥ 1.8 × that probe, measured on the same machine · GATE: PASS, with the exit hook on every Python process (7,288 recorded) · 1279 lines · 2006 s, through scripts/ts_tee.py · gate line 4de printed "no local record yet" during the gate (the record is written from that gate's own log); after it, 4de was pinned, run alone, and its block spliced into a copy of the log (/tmp/gate_v78s.txt), from which verdicts and the CI expectation were built · verdicts 604 → 609 (added 5, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 609 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES PASS after one cut name was listed · CI EXPECT PASS in a clean worktree · **[nobody asked] a mistake of mine:** while trying to run 4de alone I started the whole gate a second time (check.sh takes no line argument); I stopped it, the process I started, about 5 minutes in, and cleaned its Lean temp file; nothing it wrote is kept

# Scores · appended after CI and the harvests (the calls above were committed alone as 61d631e and pushed alone; GitHub's log: 2026-12-23T23:55:05Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | glibc 2.39 everywhere; numpy 2.5.3 here, 2.5.5 on both jobs (A: EPYC 9V45, B: EPYC 9V74). Also: kernel 6.18 here, 7.0.0-azure there; 16 KB anonymous folios `always` here, `never` there |
| H2 | **broke** | here 205.96 faults per call, not ≥ 700 (tombstone 142); on both jobs 1563.65, about four fresh arrays at 391 each |
| H3 | **broke** | with `MALLOC_MMAP_THRESHOLD_=67108864` the faults inside 4d rose, from 748.86 to 1139.74 per call on both jobs, and the call took 1.79 and 2.10 ms against a bare 0.19 and 0.24 |
| H4 | **held** | huge-page advice off: 748.86 per call on both jobs, the same to the hundredth |
| H5 | **held** | here, big blocks kept and huge pages off: 0.00 per call |
| H6 | **held** | the gate with the hook on every Python process passed here (7,288 processes) and on both jobs |
| H7 | **held**; 4l's part **not drawn** | 4d's faults per CPU-second were 4380× (A) and 3446× (B) its value here; 4l stood out on neither job |
| H8 | **broke** | 4dd topped the ranking here but came fourth on both runners, while being credited with exactly its planted faults (1,050,228 against 1,048,576). The known-bad now tests the credit, not the rank (tombstone 143) |
| C1 | **broke** | gate totals +2.4% (A), −11.4% (B); 4d itself −2.4% and −2.5% |
| L256 | **held** | `Triple2.caught`: no axioms |
| L257 | **held** | `Triple2.control`: no axioms |
| L258 | **held** | KnownBad79: errors 2, by-decide 2 (gate line 2ca) |

**[nobody asked] What names the software.** Run here after the CI result, each 4d's copy under the fault wrapper: with numpy 2.5.5 in a throwaway environment, 0.00 faults per call; with numpy 2.5.3 and `NPY_ENABLE_CPU_FEATURES=X86_V3`, 0.00. So neither numpy's version nor the CPU-feature setting does it. With `MALLOC_TRIM_THRESHOLD_=0` (glibc gives its heap's free top back to the kernel on every free), **197.96 faults per call here**: two fresh arrays at this machine's 16 KB a fault, the runners' pattern; with `MALLOC_TRIM_THRESHOLD_=268435456`, 0.00. So the runners' glibc trims trapezoid's freed temporaries back to the kernel after each call, and here it doesn't. Setting `MALLOC_MMAP_THRESHOLD_` (H3) turns off glibc's own adjustment of the trim threshold, which is why the faults rose. Why the runners trim by default is not measured (AMBER: heap layout, or a glibc tunable in the runner's environment).
**The per-line list.** Lines faulting more than 10× their rate here on both runners: 4cv (the profiled 4d) 6069× and 4713×, 4d, 4c (another simulator line, 5.2 M faults on the runners against 2,250 here), 4ai, 4da, 4cp (the numeric yardstick), 4bg; 4ck on A.

# v0+78b · CI
Run 51475578708 on 1352f87: both jobs passed, first time (gate A on AMD EPYC 9V45, gate B on AMD EPYC 9V74), with the exit hook on every Python process · the harvests: records/faults78-ci-v0p78.json, records/linefaults-ci-v0p78.json, records/ci-ctx-v0p77.json · tests/linefaults_v0p78.py's known-bad changed to the planted line's credit (tombstone 143); gate lines 4de and 4db repinned and run alone; 4bg/4bm/4bn repinned for the witness · harvests: unrun PASS, witness v0p78 held (live 229 pushes), CI watch PASS, machines 123 of 123, 0 disagreements · the ocho, the index row and WORKFLOW T673–T681 ride in this commit
