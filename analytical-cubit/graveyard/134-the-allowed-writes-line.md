# 134 · the allowed-writes line

**WHAT IT WAS.** A second line printed by tests/isolate_v0p71.py: for each of the six gate lines, whether it wrote anything inside its own copy, its own TMPDIR and its own HOME ("4bk copy some, TMPDIR some, HOME none").

**KILLED BY.** Its own pin. Repinned and run again, 4ay's TMPDIR flipped from "none" to "some" with nothing changed.

**CAUSE.** "Written inside" was read with `find -newer stamp`, and a file made in the same clock tick as the stamp is not newer than it. Whether 4ay's one temporary file landed in that tick is luck.

**REPLACED BY.** Nothing printed. The search for paths written outside a line's own copy is unaffected: those paths are made well after the stamp, and every one of the six lines read 0 in nine runs.

**WHY IT'S KEPT.** It is the same blind spot the outside search has, in miniature: a write in the stamp's own tick goes unseen. Outside, that would need a line to write elsewhere within its first moment of running.
