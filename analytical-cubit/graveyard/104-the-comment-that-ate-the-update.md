# 104 · "… which overwrote it; e.update(gate_lines=…, executed=…, static=…)" (mutate_gate.py, mid v0+56)
WHAT IT WAS: my fix for the sample's lost metadata. I replaced one statement with a new one plus a "# v0+56: …" comment, on a line where another statement followed after a semicolon.
KILLED BY: me, reading KINDS6. check_clean's executed count still read 2183/3555 while its own run had just printed 2482/3807.
CAUSE: a Python comment runs to the end of the line. Everything after my "#" became comment, including the update that stores each run's gate lines, executed and static counts and self-test range. Three runs (kernel_spreads, check_clean ×2) wrote their rows but kept old metadata. Nothing failed, because nothing reads those fields strictly.
REPLACED BY: the comment moved to the end of the line. The three records' counts restored from each run's own printed line, and self_test recomputed by the harness's own self_test_range() on the current source. Each carries a note saying so.
WHY IT'S KEPT: An edit that removes code without any error is the worst kind. The only sign was a number that didn't move when it should have.
