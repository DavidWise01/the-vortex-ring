# 148 · four live temporaries

**WHAT IT WAS.** My guess in v0+81's continuance, turned into calls H2 and H4 of v0+82: on the runners, with a 1.75 MB block freed first, 4 of trapezoid's temporaries are live at once, the extra fresh array arrives as one `mmap` and one `munmap` per call, and the runners' edge sits near 3,265,568 bytes, so S = 3.0 MB would still refault.

**KILLED BY.** CI run 51636679326, gate lines 4dk and 4dl, on an EPYC 9V74 and an EPYC 7763 with identical counts. With 1.75 MB freed first: `mmap` 111 and `munmap` 12 in the whole run, but `brk` **144,126**, four per call. With 3.0 MB freed first: 0.25 faults per call, under 1.

**CAUSE.** I fitted the guess to the v0+79 side note (4 fresh arrays with trim alone) instead of to v0+81's own number. Three live temporaries fit every count: the heap top after a call is 3 × 1,600,016 + 131,072 bytes, trimmed back to the pad it costs (4,800,048 − 131,072) / 4,096 = **1,139.89** pages a call (measured 1,139.85), through three grows and one trim (4 `brk` a call). The edge is (3 × 1,600,016 + 131,072) / 2 = **2,465,560** bytes, which 1.75 MB (1,753,088) is under and 3.0 MB (3,002,368) is over. With nothing freed, or 1.55 MB, the runners show two live (749 pages, 3 `brk` a call), as here.

**REPLACED BY.** The three-live reading, derived after the counts and checked against all of them. Why a third temporary joins the heap on the runners only when the mmap threshold is raised to 1.75 MB is not measured; an allocation between 1,601,536 and 1,753,088 bytes would do it.

**WHY IT'S KEPT.** v0+81 already held the number that settles it: 1,139.85 is three temporaries' worth to four figures. I reached for an older side note instead of dividing the number I had.
