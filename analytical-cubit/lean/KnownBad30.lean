/-! v0+29 KNOWN-BAD (L109): two FALSE claims about reversing paths. Both must be rejected by `decide`. -/
namespace ShrinkPathBad
def alt : Nat → Int := fun j => [0, 256, 128, 192, 160, 176, 168, 172, 170].getD j 170
/-- false: "a path that reverses doesn't converge": some later point leaves the halving interval. It reverses at every step and never leaves. -/
theorem reversing_escapes : ∃ k < 9, ∃ n < 9, k ≤ n ∧ (alt n - alt k).natAbs * 2 ^ k > 512 := by decide
/-- false: "where it ends lies between the two points around a reversal": 0, 16, 8, 4, 2, 1 reverses at 16, yet ends at 1, outside [8, 16] -/
def one : Nat → Int := fun j => [0, 16, 8, 4, 2, 1].getD j 1
theorem ends_between : one 2 ≤ one 5 ∧ one 5 ≤ one 1 := by decide
end ShrinkPathBad
