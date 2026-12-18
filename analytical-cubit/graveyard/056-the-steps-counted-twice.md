# 056 · "rec 1's k·κ·ε·(N + ‖A‖) counts the steps twice, so it would cover almost anything and test nothing" (v0+39 calls, flag 1)
WHAT IT WAS: The reason given for replacing rec 1's formula with k·κ·ε·(1 + ‖A‖) before any run. κ is measured by nudging every expm result, so it already sums over the steps; adding N on top double-counts them.
KILLED BY: the numbers, v0+39. The double count is real in principle, but for the direct class ‖A‖ (1e7 to 4e7) is larger than N (run time ÷ 2 µs, about 5e5 to 7e6), so N + ‖A‖ ≈ ‖A‖. Rec 1's form came out only about 2× looser (median tightness 1.6e-3 vs 3.4e-3), not vacuous.
CAUSE: I sized N from memory ("~1e6") and assumed it dominated without putting it next to the measured norms.
REPLACED BY: both forms in records/kappa-v0p39.json. k·κ·ε·(1 + ‖A‖) stays the one that decides, because the reason for it holds; the claim that the other "tests nothing" is withdrawn.
WHY IT'S KEPT: The flag was right about the structure and wrong about the size. That's the same mistake as 054: a story about magnitudes that nobody measured.
