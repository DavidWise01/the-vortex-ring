# 102 · BAR = {"S2": 3.2196e-14, "S3": 1.6267e-12} (kernel_spreads.py, v0+35 to v0+56)
WHAT IT WAS: the two binding bars, typed into kernel_spreads.py by hand. Both kernel scripts measure "did the operands move by under 1% of the bar?"
KILLED BY: v0+56's mutation pass. Eight float mutants of that line survived the gate. Checking the constants against the record they claimed to come from (drift-inputs-v0p35.json) showed S2 matches to 5 digits but S3 does not: the record says 1.6269208…e-12.
CAUSE: a two-digit transcription slip in v0+35. Nothing compared the constant with its source, so the gate passed it for 21 versions. It moved the 1% line by 0.012%, and no verdict changed.
REPLACED BY: the bars read from the record at run time. The self-test checks the 1% line from both sides (exactly 1% is not cleared, one float under is), and gate lines 4ao and 4ap pin the operands and the printed bar.
WHY IT'S KEPT: A number copied from a file is a second copy of the truth. When nothing checks it against the first, it will drift.
