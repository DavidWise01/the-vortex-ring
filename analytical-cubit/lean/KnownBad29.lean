/-! v0+28 KNOWN-BAD (L106): two FALSE claims about a tournament pick. Both must be rejected by `decide`. Candidates 0, 1, 2; the
holder 0 meets 1, then the winner meets 2. -/
namespace TournamentBad
def step (w : Nat → Nat → Bool) (h c : Nat) : Nat := if w h c then c else h
def pick (w : Nat → Nat → Bool) : Nat → List Nat → Nat
  | h, [] => h
  | h, c :: cs => pick w (step w h c) cs
/-- original: 1 beats 0, then 1 keeps against 2 → pick 1 -/
def wA (h c : Nat) : Bool := h == 0 && c == 1
/-- perturbed: 1 no longer beats 0 (first match flipped), and 0 keeps against 2;; the original's final match (1 vs 2) still says 1 keeps -/
def wB (_h _c : Nat) : Bool := false
/-- false: "the pick stands if the final match stands": wA 1 2 = wB 1 2, yet the picks are 1 and 0 -/
theorem final_match_suffices : wA 1 2 = wB 1 2 → pick wB 0 [1, 2] = pick wA 0 [1, 2] := by decide
/-- original: 1 beats 0, 2 beats 1 → pick 2. perturbed: 1 beats 0 (first match same), 1 keeps against 2 → pick 1 -/
def wC (h c : Nat) : Bool := (h == 0 && c == 1) || (h == 1 && c == 2)
/-- false: "the pick stands if the first match stands" -/
theorem first_match_suffices : wC 0 1 = wA 0 1 → pick wA 0 [1, 2] = pick wC 0 [1, 2] := by decide
end TournamentBad
