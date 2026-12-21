import Dot
/-! KnownBad64 (v0+63): "a fault that breaks both parts tells and from or". Two concrete claims: a family whose faults break both parts
together (or leave both whole) has a member where and differs from or. Both are false; decide must reject both. -/
-- claim 1: one fault breaking both parts
theorem both_broken_tells : ∃ p ∈ [(false, false)], (p.1 && p.2) ≠ (p.1 || p.2) := by decide
-- claim 2: that fault and the run with no fault
theorem both_broken_or_none_tells : ∃ p ∈ [(false, false), (true, true)], (p.1 && p.2) ≠ (p.1 || p.2) := by decide
