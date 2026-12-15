# the-limiter-as-the-energy-source  (v0+36–37 reading, corrected v0+38)
WHAT IT WAS   The reading that the exact (width-aware) candidates themselves hand energy back on stretched grids — that their loss map
              would show a positive patch where the step-ups happen.
KILLED BY     P1/P2: the loss map's total is negative at all 150 step-ups. The energy budget found the gain elsewhere: actual ΔE exceeds
              the map by ~2e-4 (focused, t 0.1–0.3), dt-independent, solver-tolerance-independent, and gone with Arakawa carrying.
CAUSE         Centred flux-form carrying of η is not energy-neutral on stretched cells (the reason v0+28 brought in Arakawa for the
              rolling at all). Limiters that damp more hide it; the exact candidates damp less and let it through.
REPLACED BY   Gate 41's budget check (flux residual > 0, Arakawa < 10% of it) and, next, a limited correction on top of Arakawa.
WHY IT'S KEPT Two turns blamed the visible part (the limiter) for a gain made by the part the meter didn't measure (the centred
              carrying). A meter only finds leaks where it has a sensor.
