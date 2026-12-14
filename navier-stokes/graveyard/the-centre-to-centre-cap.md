# the-centre-to-centre-cap  (v0+25 -> v0+26, 2026-12-14)
WHAT IT WAS   The MC limiter in lab.html: face slope capped at twice the slope to each neighbour, slopes measured between
              CELL CENTRES.
KILLED BY     Writing the Lean for it (LimiterCap K3: widths 3 and 1, the cap allows an offset of 3 where 2 is the most
              that stays below the neighbour), then the face audit: 1257 face values past their neighbour on the focused grid.
CAUSE         The face is half a cell from the centre. A wide cell next to a narrow one can reach past the narrow one's
              value. On a uniform grid this never happens, which is why v0+25 never saw it.
REPLACED BY   A geometric cap on the offset itself (slope x dr/2 <= step to the neighbour). Gate 30, Lean K1/K2.
WHY IT'S KEPT It came from a textbook rule that is right on the grid the textbook draws. The proof found it before any
              run did.
