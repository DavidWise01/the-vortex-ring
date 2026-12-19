# 080 · the swap-site rule "the first comparison whose text contains the literal "--self-test"" (v0+48, twice amended before its run)
WHAT IT WAS: how mutate_gate.py picks the argument-swap site in each pooled script.
KILLED BY: its own preview. In mutate_gate.py it picked line 261, the rule function itself, whose search string contains the literal. The first amendment (a real string constant "--self-test" among the operands) matched its own new line again (`y.value == "--self-test"`).
CAUSE: A rule that searches source for a pattern, written in a file that is also searched, will find its own text. Twice, because the fix was written in the same form as the problem.
REPLACED BY: the comparison must be an if statement's whole test and have a string constant equal to "--self-test". The rule's own line is an `if`, but its test is an `and`, so it no longer matches.
WHY IT'S KEPT: The harness is one of the files it mutates. Every rule it applies to "the scripts" applies to itself.
