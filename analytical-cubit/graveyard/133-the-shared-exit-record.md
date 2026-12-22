# 133 · the shared exit record

**WHAT IT WAS.** mutate_gate handed every bash it started the caller's whole environment, EXF included. EXF is the gate's exit record: `x` appends a line to it when a command exits non-zero, and `exok` fails the gate line and empties it.

**KILLED BY.** Gate line 4cl, the first line that starts mutant runs from inside the gate. The workers' known-bad ran 20 nested gate lines; their caught mutants' EXIT lines went into the gate's own record, and their `exok` calls emptied it. The known-bad passed outside the gate and failed inside it.

**CAUSE.** gate_lib.sh sets EXF only when it is unset (`: "${EXF:=$(mktemp)}"`), so a nested run reused the outer one's file.

**REPLACED BY.** `ENV.pop("EXF", None)` in mutate_gate: every run it starts makes its own record.

**WHY IT'S KEPT.** Nothing before v0+70 started mutant runs from inside the gate, so the bug had no way to show. Any later line that does would have inherited it.
