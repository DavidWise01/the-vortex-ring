# 132 · the gate lines in file order

**WHAT IT WAS.** The mutation run ran check_clean's six gate lines in the order they sit in check.sh: 4ay, 4ba, 4bi, 4bk, 4bl, 4ac. That order is the order they were written, v0+44 to v0+53, with 4ac (v0+22) last by an accident of where it was filed.

**KILLED BY.** A timed sample of 200 mutants, each line run alone (records/gate-order-v0p69.json). 4ba costs 0.26 s and catches 6 mutants no other line catches; it went from second to last. 4bk is the dearest line (0.38 s) but catches the most (52 of 200), so it moved to second.

**CAUSE.** Nobody had measured which line catches what. Before v0+68's early stop the order didn't matter, because every line always ran.

**REPLACED BY.** The greedy order 4ay, 4bk, 4bl, 4bi, 4ac, 4ba (new catches per second), read from the record by `mutate_gate.py --v0p69`, with a known-bad: a mutant only the last line catches stays caught.

**WHY IT'S KEPT.** The saving is real but small: 10%, predicted and then measured. The uncaught 531 still pay for all six lines; no order can change that.
