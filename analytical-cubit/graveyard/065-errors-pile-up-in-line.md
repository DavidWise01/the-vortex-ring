# 065 · "S1's drift is per-step errors adding fully in line" (v0+42 lead)
WHAT IT WAS: After v0+42's referee showed each step's error is the right size, the missing 200–600× was put on accumulation: errors leaning one way, adding like N.
KILLED BY: the 40-digit check along S1's own path (27,759 steps, 300 sampled). The whole state's error adds at 0.011 of fully in line, barely above coin flips (0.006).
CAUSE: It was inferred from the drift's growth (×2.25–3.07 per halving) without measuring the per-step errors' alignment. Alignment turned out to matter only on the leak components (0.114), and size there mattered more (663×).
REPLACED BY: "blind and partly in line": real rounding is absolute (~ε per element), so it is 663× the relative nudge on the small leak components, and there it adds 11% in line.
WHY IT'S KEPT: Growth exponents don't reveal alignment. The drift's linear growth (p 0.98) is real, but the mechanism behind it is not the one the growth suggested.
