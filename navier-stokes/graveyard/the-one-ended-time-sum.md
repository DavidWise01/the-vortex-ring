# the-one-ended-time-sum  (v0+34 to v0+39, replaced v0+40)
WHAT IT WAS   Integrating the loss-map rate over each step with the value at the START of the step (rate × dt).
KILLED BY     The per-side books (S3): the exchange between swirl and rolling is large (∫X ≈ 0.18 by t = 0.82), and a one-ended sum of
              it leaves ±8e-4 on each side at N = 48. The trapezoid takes that to ±1e-5, and halving the step takes it down ~4× more.
CAUSE         First-order quadrature of a big term; it cancels in the total, so the single-ledger budgets never showed it — except as
              part of v0+39's "−2e-5 leftover", which was mostly this.
REPLACED BY   Trapezoid rates at both ends of each step (gate 43), with a step-halving check that what is left is time error.
WHY IT'S KEPT Every budget figure from v0+34 to v0+39 used it. Their signs and the flux-form gain stand (10–100× above this error);
              the last digit of the small ones doesn't.
