# 072 · jump_sim's SIM line printing only how many law cases were reached (v0+40 to v0+45)
WHAT IT WAS: "SIM: law cases reached 6 of 12 · …", checked by gate line 4at only for its other numbers.
KILLED BY: the second planted fault (line 66, `> 0` → `<= 0`): every one of the 12 cases switched sides, the reached set became the other six, and the line printed "6 of 12" exactly as before.
CAUSE: 6 law cases have D_sim > 0 and 6 have D_sim = 0. A count of a set can't see the set being swapped for its complement when the two halves are the same size. The Lean of this turn says the flipped comparison changes at every input; it did, and the print threw that away.
REPLACED BY: the line names the reached cases, and 4at pins the list.
WHY IT'S KEPT: A summary that's invariant under the exact change you're guarding against is a blindfold, however precise it looks.
