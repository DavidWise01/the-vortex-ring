# free-order-richardson  (tried v0+29 and v0+30, retired)
WHAT IT WAS   Fitting the order p from three grids, (E2 − E1)/(E3 − E2) = 2^p, then extrapolating E to an infinitely fine grid.
KILLED BY     v0+29: p = 0.22, E∞ = 1.18. v0+30 with a fourth grid: p = 0.38, E∞ = 1.07. For ν = 0 the exact E∞ is 1.
CAUSE         The method assumes the same order across all three grids. Here the order moves 0.54 → 0.71 → 0.98 between pairs, so
              differences of differences lag the true order and the extrapolation overshoots.
REPLACED BY   With the exact answer known, measure the order from the error itself. Extrapolate with that order from the finest pair
              (p = 1: E∞ = 0.9989). Fit p freely only once three successive pair-orders agree.
WHY IT'S KEPT It is the standard move and it is easy to trust. Twice it gave a number that was impossible on physical grounds, and
              only that physical bound gave it away.
