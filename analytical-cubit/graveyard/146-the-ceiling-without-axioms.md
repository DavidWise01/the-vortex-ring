# 146 · the ceiling without axioms

**WHAT IT WAS.** Calls L265 and L266: `Ceiling.ceil_iff` (for B > 0, L ≤ e·B ↔ (L + B − 1)/B ≤ e) and `Ceiling.catch` (the rule as that ceiling), both "no axioms", like every Near-family theorem since v0+69.

**KILLED BY.** `#print axioms` before the gate. Every core lemma about Nat division in this Lean (4.34) rests on propext, down to division's own equation, `Nat.div_eq`, and `Nat.div_add_mod`. A first proof with omega also brought in Classical.choice, which the gate's line 3b refuses.

**CAUSE.** Nat division is defined by well-founded recursion, and the equation that unfolds it is proved with propext. Any proof that reasons about `/` instead of evaluating it with `decide` inherits it. The multiplicative form (`Threshold.threshold`) needs no division, which is why it could be axiom-free and this could not.

**REPLACED BY.** `Ceiling.ceil_iff`, `Ceiling.catches` (`catch` is a Lean keyword) and two controls, resting on propext alone. The step omega did is done by hand with the axiom-free `Mono.cancel_add` and `Threshold.add_sub_left`. `Threshold.threshold` stays the axiom-free statement of the same fact.

**WHY IT'S KEPT.** I wrote the "no axioms" call from the pattern of earlier calls without checking what division costs in this Lean. Checking `#print axioms` on the library lemmas first, as v0+80 did for subtraction, would have caught it before the call.
