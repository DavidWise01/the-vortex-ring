# arakawa-as-the-default  (v0+27 recommendation 1, demoted v0+28)
WHAT IT WAS   The plan: carry the rolling with Arakawa's Jacobian and add a controlled smoothing. No rise, and the loss visible and tunable.
KILLED BY     A5: for a field as clean as the limited flux scheme's, κ ≈ 3e-4 is needed, and the energy at t = 0.82 is 0.877 against flux's 0.896.
CAUSE         Arakawa makes no energy, but it doesn't stop grid-scale noise from growing (κ = 0: noise index 9.5e-2). Plain Laplacian
              smoothing removes noise and resolved structure alike. The limiter removes energy only where the field is steep.
REPLACED BY   Arakawa + κ is kept on the toggle as the provable option. Limited flux + RK3 is the default.
WHY IT'S KEPT Everything it promised came true (no rise, proof, tunable loss) and it still lost on the number that mattered.
