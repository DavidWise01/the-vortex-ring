# 096 · "the untracked count stays exactly 27" (call G1, v0+52)
WHAT IT WAS: my call that this turn's new lines would all be tracked, because they start with a capital and have a colon.
KILLED BY: the new check itself, on the v0+52 gate log: 28.
CAUSE: gate-line headers are lines too. "4bk every PASS line tracked or named, on a log built from the records (v0+52):" starts with a digit, so neither rule tracks it, and it says PASS.
REPLACED BY: the header named in records/untracked-verdicts.txt (28 lines).
WHY IT'S KEPT: The check's first real catch was in the line that introduced it. Any later header that mentions PASS or FAIL will be caught the same way, and has to be named on purpose.
