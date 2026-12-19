# 087 · drift_screen --check's comparison, inline (v0+34 to v0+49)
WHAT IT WAS: `same = stored["summary"] == S and len(rows) == len(out) and all(… isclose(B1, rel_tol=1e-12) …)`, then `same = same and …` twice more.
KILLED BY: the v0+49 logic and float mutants: every `and → or` in it, `max_ratio <= 1` → `<= 2`, and the tolerance ×10 and ÷10, all SILENT.
CAUSE: The comparison only ever saw a stored record equal to the recomputed one. With every part True, `and` and `or` give the same answer, and so does any tolerance. The instrument's good news was silence, and nothing ever made it speak.
REPLACED BY: agrees() and agrees_s(), fed by the self-test: the real stored record (must agree), and copies with a changed summary, one row short, a flipped risk flag, B1 moved 5e-12 (must disagree) and 5e-13 (must agree), max_ratio 1.0 / 1.5 / None, a G1 failure, a direct flip.
WHY IT'S KEPT: A checker that has only ever been shown matching pairs has never been tested.
