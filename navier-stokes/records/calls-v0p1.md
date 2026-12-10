# Calls for v0+1 (2026-12-10), written before any code or search
## Lean: time and viscosity (AxisSwirl v0+1, appended)
- T10 Γ rides with the water (uniform lift, one cell per tick), every tick, every height: proved by induction. ~85%
- T12 friction leak identity 4(a²+2b²+c²) − (a+2b+c)² = 2(a−b)² + 2(b−c)² + (a−c)²: provable in core Lean without a ring tactic. ~55%
- T13/T14 no new peak; uniform spin untouched by friction. ~90%
- A spike visibly leaks on a 5-cell ring (decide). ~95%
## Lean: periodic box
- T16 discrete div(curl A) = 0 everywhere on an integer grid, by omega. ~80%
## Numeric: quanta's ABC flow as a test the folder runs itself
- Residual of the exact decaying ABC solution falls by 4 ± 0.2 per halving (second order). ~85%
- Known-bad: wrong decay rate e^{−2νt} gives a residual that does NOT shrink with h. ~95%
## Search: Lean embedded in .html across all repos
- At least one .html page holds a Lean block outside the known Quantum-Box file. ~70%
- At least one embedded block declares an `axiom` or `sorry`. ~75%
