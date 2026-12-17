/-! v0+37 KNOWN-BAD (L133): two FALSE claims about verdicts under variants. Both must be rejected by `decide`. -/
namespace VariantVerdictBad
/-- false: "it held under V2, so it holds under every variant": bar 1000, V2 at 1010 (held), V3 at 990 -/
theorem held_once_holds_always : 1010 > 1000 → 990 > 1000 := by decide
/-- false: "the slack grew under the variant, so any change is safe": original slack 10, variant slack 20, change −30 -/
theorem grew_means_any_change : 1020 - 1000 ≥ 1010 - 1000 → 1020 - 30 > 1000 := by decide
end VariantVerdictBad
