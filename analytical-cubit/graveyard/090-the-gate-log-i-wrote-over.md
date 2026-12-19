# 090 · the v0+50 gate log, overwritten by its own summary (v0+50)
WHAT IT WAS: /tmp/gate_v50.txt, the 606-line log of a full gate that ended GATE: PASS.
KILLED BY: me. I ran `check_clean.py --fixture-log /tmp/gate_v50.txt`, but --fixture-log takes the path to WRITE. It replaced the log with its 289 verdict lines.
CAUSE: I typed the flag from memory. In the steps I follow, --fixture-log always took a scratch path, and I reached for the file I was already working on.
REPLACED BY: a second full gate (/tmp/gate_v50b.txt) for the whole-log diff. The verdict compare had already run on the real log and passed (293 identical); the round trip now writes to /tmp/fx50b.txt.
WHY IT'S KEPT: The overwritten file still passes `--verdicts`. A file of bare verdict lines and a real gate log look the same to that check, so a run can be swapped for its own summary without anything noticing. That is a gap in the check, not only in my typing, and it is next turn's first recommendation.
