# 036 · "Converging if the 8→16 move is at most half the 1→8 move" (v0+26 calls R1–R3)
WHAT IT WAS: The number rule I wrote to tell converging verdicts from noisy ones at REFINE 16.
KILLED BY: arithmetic about the steps themselves. Going 1×→8× removes 7/8 of a first-order error; 8×→16× removes 1/16 of the original. So real first-order step error shrinks to about 0.07× and second-order to about 0.012×. A ½ threshold passes almost anything, including S2 (0.473) and S3 (0.464), which R2 had called noisy in words.
CAUSE: I wrote the threshold for "smaller" instead of for "smaller at the rate a step error must shrink". The two step pairs aren't the same size.
REPLACED BY: the order-aware split, ratio ≤ 1/8: 6 step-like (B7b, H3, A1, W3, E7, A2), 4 noise-like (W1, D2, S2, S3). R2 scored DEAD by the rule as written; the split sits beside it, appended.
WHY IT'S KEPT: A convergence test has to know how fast convergence should go, or it only measures "went down".
