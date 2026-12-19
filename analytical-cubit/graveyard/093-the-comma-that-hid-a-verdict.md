# 093 · "SELF-TEST (one injected disagreement, counted and named)" (v0+51)
WHAT IT WAS: my new label for machines' --self-test-check line, and a second one for KINDS3's self-test with semicolons in it.
KILLED BY: the post-gate verdict diff. The old SV line for that check was gone and no new one took its place.
CAUSE: the SV parser's label may hold letters, digits, spaces and + ( ) . / = -, but no comma and no semicolon. A label with either is silently untracked. Renaming a check dropped a verdict the record had held since v0+24.
REPLACED BY: the same labels without the comma and semicolons; a second full gate.
WHY IT'S KEPT: The same rule leaves 45 other indented PASS lines untracked, from before this turn (the 1x/16x table, the E-lines, labels with commas). Each is still guarded by its own gate line, but the verdict compare can't see them. That's next turn's first recommendation.
