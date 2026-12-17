/-! v0+31 KNOWN-BAD (L115): two FALSE claims about a fitted vertex. Both must be rejected by `decide`. Points at −h, 0, +h with h = 4; 2·x*·D = h·N. -/
namespace Vertex3Bad
/-- false: "the vertex moves no more than the data does": values (1, 1, 0) give D = −1, N = 1, x* = −2; moving a and c by 1 (to 2, −1)
gives N = 3, x* = −6. The data moved 1; the vertex moved 4 -/
theorem vertex_le_data : 2 * (-2 : Int) * (-1) = 4 * 1 ∧ 2 * (-6 : Int) * (-1) = 4 * 3 ∧ ((-6 : Int) - (-2)).natAbs ≤ 1 := by decide
/-- false: "the vertex never moves when the middle value is unchanged": (0, 1, 0) → (1, 1, −1) keeps b = 1 and D = −2, but X goes 0 → −1 -/
theorem fixed_middle_fixed_vertex : (0 : Int) * (-2) = 0 - 0 ∧ (-1 : Int) * (-2) = 1 - (-1) ∧ (0 : Int) = -1 := by decide
end Vertex3Bad
