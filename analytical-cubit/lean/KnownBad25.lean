/-! KnownBad25 (v0+24, L94): "comparing two copies proves it can be made again". Both FALSE. -/
structure Rec where
  producer : Option (Nat → Nat)
  input : Nat
  output : Nat
def regen (r : Rec) : Bool := match r.producer with
  | none => false
  | some p => p r.input == r.output
/-- false: two identical producer-less copies do not regenerate -/
theorem copies_regen : regen ⟨none, 1, 42⟩ = true := by decide
/-- false: a record without a producer doesn't have one -/
theorem has_producer : (⟨none, 1, 42⟩ : Rec).producer.isSome = true := by decide
