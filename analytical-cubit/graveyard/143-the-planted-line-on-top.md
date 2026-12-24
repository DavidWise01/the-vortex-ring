# 143 · the planted line on top

**WHAT IT WAS.** v0+78's known-bad for the per-line fault count (call H8, gate line 4de): the planted line 4dd, which writes 256 fresh 16 MB maps, must top the ranking of gate lines by minor faults per CPU-second, here and on every job.

**KILLED BY.** Run 51475578708. Here 4dd topped it (660,170 per CPU-second). On both runners it came fourth (386,113 and 331,302), behind 4dc, 4d and 4da. It was credited with exactly its faults everywhere: 1,050,228 on both runners, 1,049,670 here, against 1,048,576 planted.

**CAUSE.** Faults per CPU-second depends on what a fault costs, and a fresh-page fault costs more CPU on the runners (4dd took 2.7 and 3.2 s there, 1.6 s here). Meanwhile the runners' own fault-heavy lines (4d's trapezoid, refaulting every call) climbed. The rank was a property of the machine; the attribution was what the known-bad was for.

**REPLACED BY.** 4dd must be credited with 256 × 4,096 = 1,048,576 faults, plus at most 1%, on every machine. Changed after the CI result, and said so in the calls file and the script.

**WHY IT'S KEPT.** Second time in two turns (after 141) that a known-bad tested a machine-dependent proxy instead of its property. The next known-bad gets its property written first.
