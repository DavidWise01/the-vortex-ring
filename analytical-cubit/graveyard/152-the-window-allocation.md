# 152 · the window allocation

**WHAT IT WAS.** My reading in v0+82, turned into call H1 of v0+83: the third temporary the runners hold when 1.75 MB is freed first is an allocation between 1,601,536 and 1,753,088 bytes, which under glibc's defaults is mapped fresh on every trapezoid call, so the runners would show at least 36,029 `mmap` with nothing freed first.

**KILLED BY.** CI run 51666626085, gate line 4dm, identical on an EPYC 9V74 and an EPYC 7763: with nothing freed first, **116** `mmap` and 108,205 `brk` (three a call: two live temporaries, the 749 case). And with `MALLOC_MMAP_THRESHOLD_=4096`, which maps every temporary fresh, **144,518** `mmap`, four a call, where this sandbox makes 72,424, two a call.

**CAUSE.** I fitted the third temporary to a size window instead of counting the temporaries. The count with every temporary mapped says it plainly: trapezoid makes four large allocations a call on the runners and two here, and at most three of the four are live at once. The difference is not numpy's version: numpy 2.5.5, the runners' version, gives 72,382 here, two a call. What else differs (the Python build, numpy's handling of temporaries in it, the kernel) is not measured.

**REPLACED BY.** The count: four allocations a call on the runners, two here. 4dm stays in the gate with its known-bad, which held everywhere.

**WHY IT'S KEPT.** v0+79 already recorded "trim alone maps 4 fresh arrays per call there and 2 here". That was the answer, three rounds early, filed as a side note.
