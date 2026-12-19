# 083 · the first proof of ExitFlip.py_flip_moves (v0+48, before commit)
WHAT IT WAS: the int case closed with `simp only [flip, this, status]; intro e; … by simpa using e.symm; omega`.
KILLED BY: the full gate's axiom check (3b: every theorem rests on propext and Quot.sound at most): "OUTSIDE ExitFlip.py_flip_moves uses Classical.choice", GATE: FAIL.
CAUSE: The theorem was true, and Lean accepted it with 0 warnings. One automated rewrite step (simp/simpa through the `if`) brought in the axiom of choice. Every step checked alone was clean; the combination wasn't.
REPLACED BY: explicit rewrites (unfold flip, rw with truthy = true, show, then omega): propext and Quot.sound only, checked with #print axioms before it went back in.
WHY IT'S KEPT: "it compiles" and "it's constructive" are different claims, and only the second one is gated here.
