# the-two-stage-step  (v0+24 to v0+27, replaced v0+28)
WHAT IT WAS   The lab's time step since v0+24: Heun / RK2, two stages, ψ solved once per step.
KILLED BY     A6 (RK3 took the can's early rise from 3.2e-3 to 0) and gate 32's known-bad (Arakawa + RK2 rises 1.1e-3, while the
              same carrying with RK3 never steps up).
CAUSE         On a pure carrying mode, RK2 multiplies the squared size by 1 + y⁴/4 every step. It always grows. RK3 multiplies by
              1 − y⁴/12 + y⁶/36, which is below 1 for y² ≤ 3 (Lean T1/T2 at y = 1: ×5/4 against ×34/36).
REPLACED BY   SSP-RK3 with ψ re-solved at each stage.
WHY IT'S KEPT Two turns blamed the push term and then the carrying. The step was a third of the cause the whole time, and the
              v0+27 run with a third of the step size (rise ÷ 2) was already pointing at it.
