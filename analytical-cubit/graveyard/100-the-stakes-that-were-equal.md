# 100 · "the JUMP line's stake indices hold equal values" (E24, first draft, v0+55)
WHAT IT WAS: my reason why four jump_sim mutants on lines 67 and 68 change nothing: that the top verdict's stake at c = 1, 10 and 100 were equal, so swapping the index printed the same number.
KILLED BY: E24 itself, which measured it and printed DEAD: stake[0] ≠ stake[1] and stake[2] ≠ stake[1].
CAUSE: I wrote a reason before reading the mutants. Read exactly, L67 only changes which stake ranks the verdicts (the same verdict tops both), and L68's three changes sit inside the list of verdicts flipped at c = 1, which is empty on the record, so nothing in it is ever evaluated.
REPLACED BY: those two measured facts, which hold.
WHY IT'S KEPT: Writing reasons as checks is what caught this. As prose in a calls file, the wrong reason would have stood, and nobody would have looked.
