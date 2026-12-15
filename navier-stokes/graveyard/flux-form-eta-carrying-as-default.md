# flux-form-eta-carrying-as-default  (v0+0 to v0+38, replaced v0+39)
WHAT IT WAS   Carrying η with limited flux-form face values — the lab default since the start (Arakawa was an option from v0+28).
KILLED BY     The energy budget: on the focused grid it MADE energy, +2.1e-4 over t 0.1–0.3 and +1.6e-3 over the whole run (~0.6% of
              E); even uniform made +4.3e-4. Every energy figure from it carried that gain.
CAUSE         The centred flux form is skew in the plain Σ(area)η² norm, but the solver's energy is Σψη; on stretched cells the
              carrying and that weight stop commuting (Lean FluxForms K3).
REPLACED BY   arakawa+: Arakawa's energy-exact Jacobian + the limited-minus-centred correction (gate 42, budget leftover ~1e-6).
WHY IT'S KEPT Its energy numbers from v0+24 to v0+38 are in the records. Read them as "loss minus a hidden gain", not loss.
