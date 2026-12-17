# 044 · "The long-double Taylor step is unitary to 1e-18" (v0+31 call X3, second half)
WHAT IT WAS: The instrument check for the long-double propagator: ‖U†U − I‖ ≤ 1e-18.
KILLED BY: the check itself: 1.1e-18.
CAUSE: numpy's long double on this machine is the 80-bit x87 format, eps 1.08e-19. Scaling and squaring repeats the multiplication, and ten units of round-off is about what that leaves. I set the bar as if long double had a 1e-19 resolution with room to spare.
REPLACED BY: a bar of 1e-17, recorded in the script with the called value beside it. The step still matches eigh in double to 4.4e-16.
WHY IT'S KEPT: A precision bar has to be set from the format's eps and the number of operations, not from the format's name.
