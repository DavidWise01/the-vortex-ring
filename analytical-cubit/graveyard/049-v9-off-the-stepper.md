# 049 · "v0+9 doesn't use the five-level stepper" (v0+34 tombstone 048, CAUSE line)
WHAT IT WAS: Part of the reason given for 8 verdicts staying open: all 8 "don't use the five-level stepper", so the long-double switch can't reach them.
KILLED BY: reading v0+9's scorer while writing v0+35's calls. It runs v0+8's model by exec, and that model imports dot5. The v0+35 long-double run then moved its p0n operand from 0 to 3.2e-12.
CAUSE: The list was sorted by guessing from scorer file names instead of tracing what each one imports.
REPLACED BY: v0+35 C2: CUBIT_LD=1 on v0+9 at 1×, moving 0.32% of its bar, so it is cleared. The correction was written first in calls-v0p35.md, before any run.
WHY IT'S KEPT: A reason can be wrong even when the verdict it backs is right. v9 really was open; we just had the wrong reason why.
