# 077 · "3 of 22 capturing gate lines read an exit code" (v0+46 ocho seat XUN, ad #547: "19 of 22" drop it)
WHAT IT WAS: a regex count, any `$?` on a line that captures a script's output, stamped LIT.
KILLED BY: reading the three lines before building the wrapper (v0+47). 4ac's `rcl=$?` is the exit code of `… | tail -1`, i.e. tail's, and `rcl` is never read again.
CAUSE: The count checked that a `$?` was present, not whose exit it was or whether anything used it. Two real readers (4ba, 4m), not three; 20 lines dropped the code, not 19.
REPLACED BY: x / exok on all 21 capturing lines (4m already read its own code correctly). The dead `rcl=$?` is removed. The LIT stamp is retracted in WORKFLOW, not edited out of the v0+46 page or the ad.
WHY IT'S KEPT: A count of where a check appears is not a count of where a check works.
