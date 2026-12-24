# 142 · seven hundred, from four kilobytes

**WHAT IT WAS.** The known-bad for v0+78's allocator switch, written into the calls (H2): with `MALLOC_MMAP_THRESHOLD_=4096`, trapezoid inside 4d must count at least 700 minor faults per call. Two fresh 200,001-point arrays are 2 × 200,001 × 8 / 4,096 = 781 pages: checked in Python, and true.

**KILLED BY.** Its first run here: 205.96 faults per call. The counter wasn't blind (default 0.00; system time per call 0.003 ms → 0.335 ms). This sandbox's kernel (6.18) has 16 KB anonymous folios set to `always`: one fault maps four pages, so one fresh 1.6 MB array filled with the same setting costs 103 to 106 faults here, not 391.

**CAUSE.** Faults count kernel events, not bytes. I turned bytes into faults with the page size and didn't measure what one fresh array costs on the machine at hand.

**REPLACED BY.** A probe on the same machine, same setting: one fresh 1.6 MB array filled, median of 5. The known-bad is now "at least 1.8 × the probe" (two fresh temporaries). Here: 205.96 against 106, 1.94 arrays. The change was made before any gate ran, and is in the calls file.

**WHY IT'S KEPT.** A threshold derived on paper is a claim about the machine. The probe measures it. H2 stays scored as written: it broke here.
