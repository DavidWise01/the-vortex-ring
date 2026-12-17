# 035 · "Every tie-rule verdict that chose the default is certified by the four-way margin" (v0+26 call T4)
WHAT IT WAS: The call that once the tie rule carried ΔP and its floor, all five default-choosing verdicts (X2, W2, K4, C1, C2) would be certified by L98.
KILLED BY: the instrument. W2 is `best in (1.5, 2)`, where `best` is the p the tie rule ranks first out of four. It compares a choice against a set, not one number against another, so it carries no slack.
CAUSE: I treated "decided by the tie rule" and "is a tie-rule comparison" as the same thing. An argmax is decided by many comparisons, and its margin is the gap between the winner and the runner-up.
REPLACED BY: 4 of 5 certified four-way (X2, K4, C1, C2); W2 named as reachable only once best minus runner-up is recorded against the floor.
WHY IT'S KEPT: A verdict that picks a winner is the one most likely to be fragile, and it was the one the instrument could not see.
