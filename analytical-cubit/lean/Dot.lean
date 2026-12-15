/-
  Analytical cubit · v0 · 2026-12-15
  Two electrons, 4 states, basis |uu>, |ud>, |du>, |dd>. Everything is scaled to integers:
  X4 = 4·S1·S2, Z2 = 2·(S1z + S2z), SW = swap. Vectors are unnormalised (normalising does not change
  "is an eigenvector of"). `decide` checks every entry in the kernel.
-/
namespace Dot

abbrev V := Fin 4 → Int
abbrev M := Fin 4 → Fin 4 → Int

def mv (A : M) (v : V) : V := fun i => A i 0 * v 0 + A i 1 * v 1 + A i 2 * v 2 + A i 3 * v 3
def smul (k : Int) (v : V) : V := fun i => k * v i
def dot (u v : V) : Int := u 0 * v 0 + u 1 * v 1 + u 2 * v 2 + u 3 * v 3

def X4 : M := fun i j =>
  match i.val, j.val with
  | 0, 0 => 1 | 1, 1 => -1 | 1, 2 => 2 | 2, 1 => 2 | 2, 2 => -1 | 3, 3 => 1 | _, _ => 0
def Z2 : M := fun i j =>
  match i.val, j.val with
  | 0, 0 => 2 | 3, 3 => -2 | _, _ => 0
def SW : M := fun i j =>
  match i.val, j.val with
  | 0, 0 => 1 | 1, 2 => 1 | 2, 1 => 1 | 3, 3 => 1 | _, _ => 0

def tp : V := fun i => if i.val = 0 then 1 else 0                         -- r : T+
def t0 : V := fun i => if i.val = 1 ∨ i.val = 2 then 1 else 0             -- g : T0
def tm : V := fun i => if i.val = 3 then 1 else 0                         -- b : T-
def sg : V := fun i => if i.val = 1 then 1 else if i.val = 2 then -1 else 0   -- singleton : S

/-- L1: exchange gives the three the value +1 (J/4 after scaling) and the singlet −3 (−3J/4) -/
theorem three_up : ∀ i, mv X4 tp i = tp i ∧ mv X4 t0 i = t0 i ∧ mv X4 tm i = tm i := by decide
theorem one_down : ∀ i, mv X4 sg i = smul (-3) sg i := by decide

/-- L2: a uniform field cannot see the singlet or T0; it sees T+ and T− with opposite signs -/
theorem singlet_blind : ∀ i, mv Z2 sg i = 0 := by decide
theorem t0_blind : ∀ i, mv Z2 t0 i = 0 := by decide
theorem tp_sees : ∀ i, mv Z2 tp i = smul 2 tp i := by decide
theorem tm_sees : ∀ i, mv Z2 tm i = smul (-2) tm i := by decide

/-- mirror: the three are symmetric, the singlet is the one antisymmetric state -/
theorem three_mirror : ∀ i, mv SW tp i = tp i ∧ mv SW t0 i = t0 i ∧ mv SW tm i = tm i := by decide
theorem singlet_flips : ∀ i, mv SW sg i = smul (-1) sg i := by decide

/-- the singlet is orthogonal to all three: 3 + 1 really is a split -/
theorem split : dot sg tp = 0 ∧ dot sg t0 = 0 ∧ dot sg tm = 0 := by decide

/-- CccC reads the same mirrored: the double dot is the symmetric (triplet) kind of shape -/
theorem cccc_palindrome : ['C', 'c', 'c', 'C'].reverse = ['C', 'c', 'c', 'C'] := by decide

end Dot
