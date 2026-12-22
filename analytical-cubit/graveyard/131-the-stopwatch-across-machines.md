# 131 · the stopwatch across machines

**WHAT IT WAS.** A run's wall-clock time, compared with the last turn's, as the measure of a change to the run. v0+68 reported "38.7 → 30.7 minutes" for the early stop, and v0+69's call C1 asked for "faster than 1842 s".

**KILLED BY.** A control the run already carried: the 531 mutants that no gate line catches run all six lines in any order. On the same mutants and the same six lines they took 1.96 s each in v0+68 and 1.32 s in v0+69. Nothing about them changed but the machine.

**CAUSE.** The workspace's speed moves by a third between turns. A change worth 10% drowns in that.

**REPLACED BY.** Attribution through the control: divide by the not-caught ratio (0.674). And a prediction from a timed sample, in both orders, taken on one machine at one sitting (tests/gate_order_v0p69.py): 1269 s → 1143 s, the same 10% (127 s) the control shows.

**WHY IT'S KEPT.** v0+69 met its AMBER "under 25 minutes" call only because of the machine. A call scored on wall-clock time alone would have credited the order with five times what it did.
