# 147 · the edge holds everywhere

**WHAT IT WAS.** Call H1 of v0+81, written from v0+80's derivation: free a mapped block larger than about 1,665,552 bytes before 4d's own script starts, and on glibc's defaults the refaulting stops, under 1 fault per trapezoid call, here and on every job.

**KILLED BY.** CI run 51614798891, gate line 4di. Both runners (Xeon 6973P-C and 6975P-C) gave **1,139.85** faults per call with S = 1.75 MB, more than with nothing freed first (749.03). That is 749 plus 390.8, about one more fresh 1.6 MB array per call. Here the same line gave 0.21, and so did 1.70 MB, while 1.64 MB gave 749.00: the edge sits where the arithmetic put it, here.

**CAUSE.** Not measured. It is not numpy: numpy 2.5.5, the runners' version, installed beside this sandbox's 2.5.3 gave 0.21 with S = 1.75 MB and 749.13 with nothing freed. glibc is 2.39 on both. What differs that I can name is the kernel (Linux 7.0 on the runners, 6.18 here) and the machine. v0+79 already saw the runners map 4 fresh arrays per call with trim alone where this sandbox mapped 2, and nothing followed that up.

**REPLACED BY.** Nothing yet. 4di stays in the gate with its known-bad (40 MB, over the cap: 750.14 here, 749.16 there), which held everywhere. The 1.75 MB and 1.55 MB lines stay unpinned and are recorded per job.

**WHY IT'S KEPT.** The rule was derived and confirmed on one machine, then called for all of them. The earlier sign that the runners allocate differently (v0+79, trim alone) was recorded as "[nobody asked]" and left there.
