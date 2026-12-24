# 145 · the copy stands in for the line

**WHAT IT WAS.** v0+80's first gate line 4dg: a verdict read from 4df's "default" copy, v0+77's fault counter wrapped around trapezoid inside a copy of 4d's work, run from an environment with every `MALLOC_*` variable removed. It had to show at least 1.8 × the probe's faults per call, so that glibc's defaults kept a step in the gate once both CI jobs moved to the pair. In v0+79 that copy gave 748.81 per call here and 748.86 on both runners.

**KILLED BY.** This turn's first complete local gate on glibc's defaults. 4df's default copy gave 0.06 faults per call; 4dg read it and failed; GATE: FAIL. In the same gate, 4d's own run took 69.5 s, and 4d's own script run alone on the defaults counted 26,990,367 minor faults, 749 per trapezoid call. Five more runs of the copy with environments padded by 0 to 16,000 bytes all gave about 0.06.

**CAUSE.** Whether glibc hands trapezoid's two 1.6 MB temporaries back after each call depends on the heap the process has built before them: once a mapped block is freed, glibc raises its own mmap and trim thresholds, and whether the freed top then exceeds the trim threshold depends on what else sits in the heap. The copy builds a different heap from 4d's own script. The sandbox was also restarted between v0+79 and this gate, onto a slower machine (the three yardsticks 1.21 to 1.36 times slower), and on it the copy lands on the other side of that line. The copy agreeing with 4d on one machine never made it 4d.

**REPLACED BY.** 4dg now runs 4d's own script once more on the defaults, with the exit hook counting its faults, and requires at least 1.8 × the probe per trapezoid call: 749.12 here. Run once with the pair leaked in on purpose, it fails (0.19 per call).

**WHY IT'S KEPT.** Third time (after 141 and 143) that a known-bad tested a stand-in instead of its property. This time the stand-in was a copy of the thing itself, and it still drifted.
