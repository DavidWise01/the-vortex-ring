# 150 · the copy with every block fresh

**WHAT IT WAS.** Gate line 4dc (v0+78, tests/faults_v0p78.py): a copy of 4d's work, v0+77's fault counter wrapped around trapezoid, run with big blocks kept, with huge-page advice off, and with every block fresh (`MALLOC_MMAP_THRESHOLD_=4096`, its known-bad: at least 1.8 × the probe's faults per call). It was the first line to show that fresh pages, not the arithmetic, made 4d slow on the runners.

**KILLED BY.** A retirement, asked for in v0+83, not a failure: it passed in every gate it ran in. It cost 212 s of v0+82's 4,100 s local gate, and 2 to 4 minutes a CI job.

**CAUSE.** Its question has moved on to 4d itself. 4dg (v0+80) runs 4d's own script on glibc's defaults and counts its faults; 4di and 4dl (v0+81, v0+82) free one block first and read the heap rule; 4dk and 4dm (v0+82, v0+83) count the system calls behind the faults, 4dm with the same `MALLOC_MMAP_THRESHOLD_=4096` known-bad, now on 4d's own script. A copy that measures a stand-in (tombstone 145) is the weaker form of the same question.

**REPLACED BY.** 4dg, 4di, 4dk, 4dl, 4dm. tests/faults_v0p78.py stays in the tree, unchanged: its probe (one fresh 1.6 MB array) is still the yardstick every one of those lines is judged against. The deletion is listed in records/retired-lines.json and checked by gate line 4dn.

**WHY IT'S KEPT.** The gate is append-only, and this is a deletion. The tombstone and the retired list are how a deletion stays on the record.
