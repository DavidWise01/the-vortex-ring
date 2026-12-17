/-! v0+33 KNOWN-BAD (L121): two FALSE claims about the step size. Both must be rejected by `decide`. T(N) = 32/N² + N, compared
cross-multiplied: T(M) ≤ T(N) ⟺ (32 + M³)·N² ≤ (32 + N³)·M². -/
namespace BestStepBad
/-- false: "finer steps always help": T(N+1) ≤ T(N) for every N from 1 to 9 (it fails from N = 4: T(5) = 6.28 > T(4) = 6) -/
theorem finer_helps : ∀ N < 10, 1 ≤ N → (32 + (N + 1) * (N + 1) * (N + 1)) * (N * N) ≤ (32 + N * N * N) * ((N + 1) * (N + 1)) := by decide
/-- false: "the best N is where the two errors are equal": a/N² = bN at N³ = 32, nearest grid point 3; but T(3) = 6.56 > T(4) = 6 -/
theorem equal_is_best : (32 + 3 * 3 * 3) * (4 * 4) ≤ (32 + 4 * 4 * 4) * (3 * 3) := by decide
end BestStepBad
