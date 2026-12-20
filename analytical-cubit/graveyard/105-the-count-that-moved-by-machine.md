# 105 · "cpu names 8, with a colon 0" (E26 as pinned by gate line 4bg, v0+56 work commit 36c8a9f)
WHAT IT WAS: E26's printed count of CPU names checked for a second colon: every name in records/machines.json plus this machine's own. Gate line 4bg pins every printed line exactly.
KILLED BY: CI run 50643347769. Both jobs ended GATE: FAIL. The only difference from the local log was "cpu names 7": CI's machines are already on record, so adding their own name added nothing, while mine is not on record and made 8.
CAUSE: I pinned a number that depends on which machine prints it. The check itself was right on both machines; only its count moved.
REPLACED BY: the count is of the record's names only (7 everywhere). This machine's name is still checked for a colon, but it isn't counted.
WHY IT'S KEPT: The second machine is the reason CI runs at all. A pin is a claim that the output is the same everywhere, and this one wasn't.
