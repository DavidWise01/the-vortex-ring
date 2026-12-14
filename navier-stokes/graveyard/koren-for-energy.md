# koren-for-energy  (v0+26 recommendation 1, killed v0+27)
WHAT IT WAS   A third-order limited face rebuild (Koren) to cut smearing and close the gap to the N = 192 energy (0.948).
KILLED BY     S1: 0.9085 at t = 0.82, the same as MC to four places.
CAUSE         At this resolution the loss is not set by the order of the face rebuild in smooth regions. The sheet is
              steep, and both limiters drop to the same low-order behaviour there.
REPLACED BY   Nothing yet. Koren stays in the code as an option (audited: 0 faces outside); MC is the default.
WHY IT'S KEPT A cheap, clean negative. It rules out the easiest fix.
