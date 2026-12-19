# 086 · norms.py's NORMS line computed inline from the frozen record (v0+38 to v0+49)
WHAT IT WAS: the summary line (largest, dot5 largest, smallest nonzero), built and printed in one statement from records/norms-v0p38.json.
KILLED BY: the v0+49 constant mutants `v['norm'] > 0` → `> 1` (both copies): SILENT.
CAUSE: The record's smallest nonzero norm is 6.29, so any threshold between 0 and 6.29 prints the same line. The mutant was equivalent on that one record, not in general, and nothing else ever fed the line.
REPLACED BY: summary(S), a function the self-test feeds a known record with a 0.5 norm (it must print "smallest nonzero b 5.000e-01").
WHY IT'S KEPT: Pinning an output on frozen data pins it only for that data. A known input is what tests the code.
