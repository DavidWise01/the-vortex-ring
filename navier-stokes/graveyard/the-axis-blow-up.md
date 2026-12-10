# the-axis-blow-up  (v0+2, 2026-12-10)
WHAT IT WAS   The claim that the far-away friction step (κ = 1/2) used next to the axis is "the start of blow-up".
KILLED BY     My own stability bisect: the explicit radial scheme stays bounded up to κ ≈ 0.5004, the same as plain
              heat. κ = 1/2 makes a new valley (-1/3) but does not grow. Growth starts above about 0.505.
CAUSE         Confused two different properties: monotonicity (no new peaks or valleys) and stability (no growth).
REPLACED BY   R4's docstring: 1/r near the axis costs the no-new-peak guarantee between 3/8 and 1/2, not stability.
WHY IT'S KEPT The axis is where the real equations get hard. That makes it the easiest place to over-claim.
