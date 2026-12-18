# 071 · gate line 4aq without the outcomes (v0+37 to v0+44)
WHAT IT WAS: 4aq ran variant_verdict and ldx_sweep, and required their self-tests to pass and the 1× sweep to flip 0.
KILLED BY: one planted fault (variant_verdict.py:16, `<=` → `>`): S1 went from cleared to NOT cleared, 4aq passed, and the 233-verdict compare passed too.
CAUSE: The line tested the instruments, not their answers. The answers sat in the output where only a person would read them.
REPLACED BY: 4aq requires "S1 … → cleared", "S2 … → cleared", "S3 … → NOT cleared".
WHY IT'S KEPT: Seven rounds of green gates never once checked the three verdicts that line exists to produce.
