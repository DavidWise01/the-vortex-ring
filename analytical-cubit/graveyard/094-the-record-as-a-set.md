# 094 · rewriting records/verdicts.txt from a Python set (v0+51)
WHAT IT WAS: my update of the verdict record after the second gate: (old record − gone) ∪ new, built with set().
KILLED BY: --verdicts on the real log, run straight after: FAIL, 270 lines where the run had 298.
CAUSE: the record is a multiset. The same verdict line can appear more than once (several gate lines each print, say, "A1 PASS"), and a set keeps one copy.
REPLACED BY: the record written as the gate's own multiset of verdict lines (collections.Counter), C-sorted: 298 lines, +8 −3 against v0+50, each line reviewed.
WHY IT'S KEPT: The compare caught it in one call because I ran it right after the write. Written and committed without that step, the next gate would have failed on a record I had shortened myself.
