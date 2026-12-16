# 034 · "Every verdict can be checked against the margin theorem" (v0+24 Rec 1, my plan)
WHAT IT WAS: The plan for Rec 1: parse each of the 221 verdicts' printed value and threshold, compute its slack, and certify it by v0+23's margin theorem.
KILLED BY: the table itself. Only 57 of 221 messages state a value and its threshold in a parseable form ("X vs Y", "X (call < Y)"). The other 162 are text verdicts, counts, or messages with several numbers and no marked threshold.
CAUSE: The scorers were written to be read by a person. A verdict's slack lives in the scorer's code (its comparison), not in its sentence. Parsing sentences recovers a quarter of them.
REPLACED BY: the honest split: 54 certified, 3 named held-uncertified, 2 flipped (both instrument checks), 162 held with no threshold parsed. Next: scorers emit (value, threshold) as data next to each verdict.
WHY IT'S KEPT: A theorem is only as useful as the data it can be applied to. "Every verdict" was 26% of them.
