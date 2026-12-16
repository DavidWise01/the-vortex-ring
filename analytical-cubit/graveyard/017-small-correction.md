# 017 · "The averaged tune is a small correction (< 0.3 rad)" (v0+9, T2)
WHAT IT WAS: My call: tuning on the field average would barely move the holds, because BB1 is already right.
KILLED BY: T2: shifts of −0.79, −0.58, −0.71 rad, about as big as B4's, which broke BB1.
CAUSE: Size of the move was the wrong test. B4 and T1 both moved far. B4 lost robustness and T1 kept it. What decided it was the objective, not the step size.
REPLACED BY: judging a tune by its averaged loss, never by how far it moved.
WHY IT'S KEPT: Box it in (B4b) and it gets worse; let it roam on the right objective and it gets better. "Stay close" was the wrong safety rule.
