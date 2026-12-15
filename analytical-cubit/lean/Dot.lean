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

/-
  v0+1 · 2026-12-15 · appended. Five levels, four around one: uu, ud, du, dd = (1,1); index 4 = (0,2), both electrons
  in one dot (black/white). Rec 3: the uniform field commutes with the pair's energy, so it can never reach the singleton.
-/
namespace DotV1
open Dot

/-- commutator of two 4×4 integer matrices, entry (i, j) -/
def comm (A B : M) (i j : Fin 4) : Int :=
  (A i 0 * B 0 j + A i 1 * B 1 j + A i 2 * B 2 j + A i 3 * B 3 j)
  - (B i 0 * A 0 j + B i 1 * A 1 j + B i 2 * A 2 j + B i 3 * A 3 j)

/-- 2·(S1z − S2z): the field difference between the dots -/
def D2 : M := fun i j =>
  match i.val, j.val with
  | 1, 1 => 2 | 2, 2 => -2 | _, _ => 0

/-- L4a: uniform field and exchange commute, entry by entry -/
theorem uniform_commutes_exchange : ∀ i j, comm Z2 X4 i j = 0 := by decide

/-- L5: the field difference does NOT commute with exchange: it is the handle that reaches the singleton -/
theorem gradient_does_not_commute : ¬ (∀ i j, comm D2 X4 i j = 0) := by decide

/-- ... and it really does connect the singlet to T0 -/
theorem gradient_turns_singlet_to_t0 : ∀ i, mv D2 sg i = smul 2 t0 i := by decide

/-- the five-level field operator: (0,2) singlet carries no spin -/
def Z5 (i j : Fin 5) : Int :=
  match i.val, j.val with
  | 0, 0 => 2 | 3, 3 => -2 | _, _ => 0

/-- tunnelling t couples ud → (0,2) with +t and du → (0,2) with −t; detuning puts (0,2) at −e -/
def H5 (t e : Int) (i j : Fin 5) : Int :=
  match i.val, j.val with
  | 1, 4 => t | 4, 1 => t | 2, 4 => -t | 4, 2 => -t | 4, 4 => -e | _, _ => 0

def comm5 (t e : Int) (i j : Fin 5) : Int :=
  (Z5 i 0 * H5 t e 0 j + Z5 i 1 * H5 t e 1 j + Z5 i 2 * H5 t e 2 j + Z5 i 3 * H5 t e 3 j + Z5 i 4 * H5 t e 4 j)
  - (H5 t e i 0 * Z5 0 j + H5 t e i 1 * Z5 1 j + H5 t e i 2 * Z5 2 j + H5 t e i 3 * Z5 3 j + H5 t e i 4 * Z5 4 j)

/-- L4b: for EVERY integer tunnelling t and detuning e, the uniform field commutes with the charge part too.
    Switching the exchange on and off by detuning never gives the uniform field a way in. -/
theorem uniform_commutes_switch (t e : Int) :
    comm5 t e 0 0 = 0 ∧ comm5 t e 0 1 = 0 ∧ comm5 t e 0 2 = 0 ∧ comm5 t e 0 3 = 0 ∧ comm5 t e 0 4 = 0 ∧ comm5 t e 1 0 = 0 ∧ comm5 t e 1 1 = 0 ∧ comm5 t e 1 2 = 0 ∧ comm5 t e 1 3 = 0 ∧ comm5 t e 1 4 = 0 ∧ comm5 t e 2 0 = 0 ∧ comm5 t e 2 1 = 0 ∧ comm5 t e 2 2 = 0 ∧ comm5 t e 2 3 = 0 ∧ comm5 t e 2 4 = 0 ∧ comm5 t e 3 0 = 0 ∧ comm5 t e 3 1 = 0 ∧ comm5 t e 3 2 = 0 ∧ comm5 t e 3 3 = 0 ∧ comm5 t e 3 4 = 0 ∧ comm5 t e 4 0 = 0 ∧ comm5 t e 4 1 = 0 ∧ comm5 t e 4 2 = 0 ∧ comm5 t e 4 3 = 0 ∧ comm5 t e 4 4 = 0 := by
  simp [comm5, Z5, H5]

end DotV1
