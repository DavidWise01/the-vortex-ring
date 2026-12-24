# 144 · the runners are the odd ones

**WHAT IT WAS.** My reading after v0+78: the runners' glibc gives 4d's freed temporaries back after every call "by default", and this machine is the normal one. The v0+78 board said "why the runners' glibc trims after every call when this one doesn't" was unmeasured, and the v0+79 calls (H1, H2) were written on that reading: set the trim threshold high on the runners and they should look like here.

**KILLED BY.** The environment line of the new gate line 4df, on its first local run, before any gate or CI. This sandbox's harness sets `MALLOC_TRIM_THRESHOLD_=268435456` and `MALLOC_MMAP_THRESHOLD_=67108864` for every process. With both removed, here gives 749.81 faults per call at 1.153 ms, the runners' number. With them, 0.01 at 0.583 ms.

**CAUSE.** I compared two machines without printing the environment either ran in. glibc's defaults hand a freed 1.6 MB block back and map a fresh one next call; that is what the runners do. Setting either variable switches off glibc's own tuning of both, so trim alone gives 781.83 per call and mmap alone 748.83; only the pair gives 0.01.

**REPLACED BY.** Every 4df copy starts from an environment with every `MALLOC_*` variable removed, then sets its own. 4df prints the environment it found. Job B's gate gets the pair, not trim alone, and job A keeps the defaults, so the A/B test compares the fix against the runners' own state.

**WHY IT'S KEPT.** Five rounds treated "here" as the baseline because it was the machine I could see. The fix for a slow line elsewhere came from reading my own machine's environment. A baseline gets its environment printed before it is called a baseline.
