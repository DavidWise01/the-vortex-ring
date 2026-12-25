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

/-
  v0+2 · 2026-12-15 · appended. Rec 3: the switch (tunnelling t + tilt e, the whole charge part) cannot touch
  r, g, b. It reaches the singleton, and only the singleton. Basis uu, ud, du, dd, (0,2) as in DotV1.
  Entry lemmas are by rfl (each is the definition read at one index), so simp never has to open a match.
-/
namespace DotV2
open DotV1

def mv5 (A : Fin 5 → Fin 5 → Int) (v : Fin 5 → Int) (i : Fin 5) : Int :=
  A i 0 * v 0 + A i 1 * v 1 + A i 2 * v 2 + A i 3 * v 3 + A i 4 * v 4

def tp5 : Fin 5 → Int := fun i => if i.val = 0 then 1 else 0
def t05 : Fin 5 → Int := fun i => if i.val = 1 ∨ i.val = 2 then 1 else 0
def tm5 : Fin 5 → Int := fun i => if i.val = 3 then 1 else 0
def sg5 : Fin 5 → Int := fun i => if i.val = 1 then 1 else if i.val = 2 then -1 else 0

theorem h00 (t e : Int) : H5 t e 0 0 = 0 := rfl
theorem h01 (t e : Int) : H5 t e 0 1 = 0 := rfl
theorem h02 (t e : Int) : H5 t e 0 2 = 0 := rfl
theorem h03 (t e : Int) : H5 t e 0 3 = 0 := rfl
theorem h04 (t e : Int) : H5 t e 0 4 = 0 := rfl
theorem h10 (t e : Int) : H5 t e 1 0 = 0 := rfl
theorem h11 (t e : Int) : H5 t e 1 1 = 0 := rfl
theorem h12 (t e : Int) : H5 t e 1 2 = 0 := rfl
theorem h13 (t e : Int) : H5 t e 1 3 = 0 := rfl
theorem h14 (t e : Int) : H5 t e 1 4 = t := rfl
theorem h20 (t e : Int) : H5 t e 2 0 = 0 := rfl
theorem h21 (t e : Int) : H5 t e 2 1 = 0 := rfl
theorem h22 (t e : Int) : H5 t e 2 2 = 0 := rfl
theorem h23 (t e : Int) : H5 t e 2 3 = 0 := rfl
theorem h24 (t e : Int) : H5 t e 2 4 = -t := rfl
theorem h30 (t e : Int) : H5 t e 3 0 = 0 := rfl
theorem h31 (t e : Int) : H5 t e 3 1 = 0 := rfl
theorem h32 (t e : Int) : H5 t e 3 2 = 0 := rfl
theorem h33 (t e : Int) : H5 t e 3 3 = 0 := rfl
theorem h34 (t e : Int) : H5 t e 3 4 = 0 := rfl
theorem h40 (t e : Int) : H5 t e 4 0 = 0 := rfl
theorem h41 (t e : Int) : H5 t e 4 1 = t := rfl
theorem h42 (t e : Int) : H5 t e 4 2 = -t := rfl
theorem h43 (t e : Int) : H5 t e 4 3 = 0 := rfl
theorem h44 (t e : Int) : H5 t e 4 4 = -e := rfl
theorem tp5_0 : tp5 0 = 1 := rfl
theorem tp5_1 : tp5 1 = 0 := rfl
theorem tp5_2 : tp5 2 = 0 := rfl
theorem tp5_3 : tp5 3 = 0 := rfl
theorem tp5_4 : tp5 4 = 0 := rfl
theorem t05_0 : t05 0 = 0 := rfl
theorem t05_1 : t05 1 = 1 := rfl
theorem t05_2 : t05 2 = 1 := rfl
theorem t05_3 : t05 3 = 0 := rfl
theorem t05_4 : t05 4 = 0 := rfl
theorem tm5_0 : tm5 0 = 0 := rfl
theorem tm5_1 : tm5 1 = 0 := rfl
theorem tm5_2 : tm5 2 = 0 := rfl
theorem tm5_3 : tm5 3 = 1 := rfl
theorem tm5_4 : tm5 4 = 0 := rfl
theorem sg5_0 : sg5 0 = 0 := rfl
theorem sg5_1 : sg5 1 = 1 := rfl
theorem sg5_2 : sg5 2 = -1 := rfl
theorem sg5_3 : sg5 3 = 0 := rfl
theorem sg5_4 : sg5 4 = 0 := rfl

/-- L7: for EVERY integer tunnelling t and tilt e, the switch sends r = T+ to zero -/
theorem switch_kills_r (t e : Int) : mv5 (H5 t e) tp5 0 = 0 ∧ mv5 (H5 t e) tp5 1 = 0 ∧ mv5 (H5 t e) tp5 2 = 0 ∧ mv5 (H5 t e) tp5 3 = 0 ∧ mv5 (H5 t e) tp5 4 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp only [mv5, h00, h01, h02, h03, h04, h10, h11, h12, h13, h14, h20, h21, h22, h23, h24, h30, h31, h32, h33, h34, h40, h41, h42, h43, h44, tp5_0, tp5_1, tp5_2, tp5_3, tp5_4] <;> omega
/-- ... and g = T0: the +t and −t tunnelling amplitudes cancel (the fermion sign) -/
theorem switch_kills_g (t e : Int) : mv5 (H5 t e) t05 0 = 0 ∧ mv5 (H5 t e) t05 1 = 0 ∧ mv5 (H5 t e) t05 2 = 0 ∧ mv5 (H5 t e) t05 3 = 0 ∧ mv5 (H5 t e) t05 4 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp only [mv5, h00, h01, h02, h03, h04, h10, h11, h12, h13, h14, h20, h21, h22, h23, h24, h30, h31, h32, h33, h34, h40, h41, h42, h43, h44, t05_0, t05_1, t05_2, t05_3, t05_4] <;> omega
/-- ... and b = T− -/
theorem switch_kills_b (t e : Int) : mv5 (H5 t e) tm5 0 = 0 ∧ mv5 (H5 t e) tm5 1 = 0 ∧ mv5 (H5 t e) tm5 2 = 0 ∧ mv5 (H5 t e) tm5 3 = 0 ∧ mv5 (H5 t e) tm5 4 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp only [mv5, h00, h01, h02, h03, h04, h10, h11, h12, h13, h14, h20, h21, h22, h23, h24, h30, h31, h32, h33, h34, h40, h41, h42, h43, h44, tm5_0, tm5_1, tm5_2, tm5_3, tm5_4] <;> omega
/-- L8: the switch sends the singleton to 2t·(0,2): the same +t and −t now ADD -/
theorem switch_reaches_singleton (t e : Int) : mv5 (H5 t e) sg5 0 = 0 ∧ mv5 (H5 t e) sg5 1 = 0 ∧ mv5 (H5 t e) sg5 2 = 0 ∧ mv5 (H5 t e) sg5 3 = 0 ∧ mv5 (H5 t e) sg5 4 = 2 * t := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp only [mv5, h00, h01, h02, h03, h04, h10, h11, h12, h13, h14, h20, h21, h22, h23, h24, h30, h31, h32, h33, h34, h40, h41, h42, h43, h44, sg5_0, sg5_1, sg5_2, sg5_3, sg5_4] <;> omega

/-- same-sign tunnelling, kept only for the known-bad -/
def Hsame (i j : Fin 5) : Int :=
  match i.val, j.val with
  | 1, 4 => 1 | 4, 1 => 1 | 2, 4 => 1 | 4, 2 => 1 | _, _ => 0

end DotV2

/-
  v0+3 · 2026-12-15 · appended. Rec 3: the whole swap Hamiltonian (tunnelling t, tilt e, gradient d, uniform field b)
  keeps the singlet/g block closed: a state with no r and no b component never gains one. Basis uu, ud, du, dd, (0,2).
-/
namespace DotV3
open DotV1 DotV2

/-- the full swap Hamiltonian, integer-scaled: b·(S1z+S2z)·2 on uu/dd, d on ud/du (the gradient), and the v0+1 switch -/
def Hall (t e d b : Int) (i j : Fin 5) : Int :=
  match i.val, j.val with
  | 0, 0 => b | 3, 3 => -b | 1, 1 => d | 2, 2 => -d
  | 1, 4 => t | 4, 1 => t | 2, 4 => -t | 4, 2 => -t | 4, 4 => -e | _, _ => 0

theorem k00 (t e d b : Int) : Hall t e d b 0 0 = b := rfl
theorem k01 (t e d b : Int) : Hall t e d b 0 1 = 0 := rfl
theorem k02 (t e d b : Int) : Hall t e d b 0 2 = 0 := rfl
theorem k03 (t e d b : Int) : Hall t e d b 0 3 = 0 := rfl
theorem k04 (t e d b : Int) : Hall t e d b 0 4 = 0 := rfl
theorem k30 (t e d b : Int) : Hall t e d b 3 0 = 0 := rfl
theorem k31 (t e d b : Int) : Hall t e d b 3 1 = 0 := rfl
theorem k32 (t e d b : Int) : Hall t e d b 3 2 = 0 := rfl
theorem k33 (t e d b : Int) : Hall t e d b 3 3 = -b := rfl
theorem k34 (t e d b : Int) : Hall t e d b 3 4 = 0 := rfl

/-- L10: for EVERY integer t, e, d, b and EVERY integer state v with no r (index 0) and no b (index 3) part,
    the Hamiltonian gives back a vector with no r and no b part. The block {S(1,1), T0, S(0,2)} is closed. -/
theorem block_closed (t e d b : Int) (v : Fin 5 → Int) (h0 : v 0 = 0) (h3 : v 3 = 0) :
    mv5 (Hall t e d b) v 0 = 0 ∧ mv5 (Hall t e d b) v 3 = 0 := by
  refine ⟨?_, ?_⟩ <;> simp only [mv5, k00, k01, k02, k03, k04, k30, k31, k32, k33, k34, h0, h3] <;> omega

/-- L11: with the gradient and the uniform field off, it is exactly the v0+1 switch -/
theorem extends_switch (t e : Int) : Hall t e 0 0 0 0 = H5 t e 0 0 ∧ Hall t e 0 0 0 1 = H5 t e 0 1 ∧ Hall t e 0 0 0 2 = H5 t e 0 2 ∧ Hall t e 0 0 0 3 = H5 t e 0 3 ∧ Hall t e 0 0 0 4 = H5 t e 0 4 ∧ Hall t e 0 0 1 0 = H5 t e 1 0 ∧ Hall t e 0 0 1 1 = H5 t e 1 1 ∧ Hall t e 0 0 1 2 = H5 t e 1 2 ∧ Hall t e 0 0 1 3 = H5 t e 1 3 ∧ Hall t e 0 0 1 4 = H5 t e 1 4 ∧ Hall t e 0 0 2 0 = H5 t e 2 0 ∧ Hall t e 0 0 2 1 = H5 t e 2 1 ∧ Hall t e 0 0 2 2 = H5 t e 2 2 ∧ Hall t e 0 0 2 3 = H5 t e 2 3 ∧ Hall t e 0 0 2 4 = H5 t e 2 4 ∧ Hall t e 0 0 3 0 = H5 t e 3 0 ∧ Hall t e 0 0 3 1 = H5 t e 3 1 ∧ Hall t e 0 0 3 2 = H5 t e 3 2 ∧ Hall t e 0 0 3 3 = H5 t e 3 3 ∧ Hall t e 0 0 3 4 = H5 t e 3 4 ∧ Hall t e 0 0 4 0 = H5 t e 4 0 ∧ Hall t e 0 0 4 1 = H5 t e 4 1 ∧ Hall t e 0 0 4 2 = H5 t e 4 2 ∧ Hall t e 0 0 4 3 = H5 t e 4 3 ∧ Hall t e 0 0 4 4 = H5 t e 4 4 := by
  refine ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/-- transverse uniform field (total Sx, ×2): couples uu↔ud, uu↔du, ud↔dd, du↔dd. Kept for the known-bad. -/
def Hx (i j : Fin 5) : Int :=
  match i.val, j.val with
  | 0, 1 => 1 | 1, 0 => 1 | 0, 2 => 1 | 2, 0 => 1 | 1, 3 => 1 | 3, 1 => 1 | 2, 3 => 1 | 3, 2 => 1 | _, _ => 0

/-- ... but even it cannot touch the singleton: total spin 0 -/
theorem transverse_spares_singlet : ∀ i, mv5 Hx sg5 i = 0 := by decide

end DotV3

/-
  v0+4 · 2026-12-15 · appended. Rec 3: total S_z commutes with the whole swap Hamiltonian, for every integer
  tunnelling t, tilt e, gradient d and uniform field b. That is the one-line reason the room of v0+3 stays closed.
-/
namespace DotV4
open DotV1 DotV2 DotV3

/-- [Z5, A] entry (i, j), written out over the five basis states -/
def commZ (A : Fin 5 → Fin 5 → Int) (i j : Fin 5) : Int :=
  (Z5 i 0 * A 0 j + Z5 i 1 * A 1 j + Z5 i 2 * A 2 j + Z5 i 3 * A 3 j + Z5 i 4 * A 4 j)
  - (A i 0 * Z5 0 j + A i 1 * Z5 1 j + A i 2 * Z5 2 j + A i 3 * Z5 3 j + A i 4 * Z5 4 j)

theorem ha00 (t e d b : Int) : Hall t e d b 0 0 = b := rfl
theorem ha01 (t e d b : Int) : Hall t e d b 0 1 = 0 := rfl
theorem ha02 (t e d b : Int) : Hall t e d b 0 2 = 0 := rfl
theorem ha03 (t e d b : Int) : Hall t e d b 0 3 = 0 := rfl
theorem ha04 (t e d b : Int) : Hall t e d b 0 4 = 0 := rfl
theorem ha10 (t e d b : Int) : Hall t e d b 1 0 = 0 := rfl
theorem ha11 (t e d b : Int) : Hall t e d b 1 1 = d := rfl
theorem ha12 (t e d b : Int) : Hall t e d b 1 2 = 0 := rfl
theorem ha13 (t e d b : Int) : Hall t e d b 1 3 = 0 := rfl
theorem ha14 (t e d b : Int) : Hall t e d b 1 4 = t := rfl
theorem ha20 (t e d b : Int) : Hall t e d b 2 0 = 0 := rfl
theorem ha21 (t e d b : Int) : Hall t e d b 2 1 = 0 := rfl
theorem ha22 (t e d b : Int) : Hall t e d b 2 2 = -d := rfl
theorem ha23 (t e d b : Int) : Hall t e d b 2 3 = 0 := rfl
theorem ha24 (t e d b : Int) : Hall t e d b 2 4 = -t := rfl
theorem ha30 (t e d b : Int) : Hall t e d b 3 0 = 0 := rfl
theorem ha31 (t e d b : Int) : Hall t e d b 3 1 = 0 := rfl
theorem ha32 (t e d b : Int) : Hall t e d b 3 2 = 0 := rfl
theorem ha33 (t e d b : Int) : Hall t e d b 3 3 = -b := rfl
theorem ha34 (t e d b : Int) : Hall t e d b 3 4 = 0 := rfl
theorem ha40 (t e d b : Int) : Hall t e d b 4 0 = 0 := rfl
theorem ha41 (t e d b : Int) : Hall t e d b 4 1 = t := rfl
theorem ha42 (t e d b : Int) : Hall t e d b 4 2 = -t := rfl
theorem ha43 (t e d b : Int) : Hall t e d b 4 3 = 0 := rfl
theorem ha44 (t e d b : Int) : Hall t e d b 4 4 = -e := rfl
theorem hz00 : Z5 0 0 = 2 := rfl
theorem hz01 : Z5 0 1 = 0 := rfl
theorem hz02 : Z5 0 2 = 0 := rfl
theorem hz03 : Z5 0 3 = 0 := rfl
theorem hz04 : Z5 0 4 = 0 := rfl
theorem hz10 : Z5 1 0 = 0 := rfl
theorem hz11 : Z5 1 1 = 0 := rfl
theorem hz12 : Z5 1 2 = 0 := rfl
theorem hz13 : Z5 1 3 = 0 := rfl
theorem hz14 : Z5 1 4 = 0 := rfl
theorem hz20 : Z5 2 0 = 0 := rfl
theorem hz21 : Z5 2 1 = 0 := rfl
theorem hz22 : Z5 2 2 = 0 := rfl
theorem hz23 : Z5 2 3 = 0 := rfl
theorem hz24 : Z5 2 4 = 0 := rfl
theorem hz30 : Z5 3 0 = 0 := rfl
theorem hz31 : Z5 3 1 = 0 := rfl
theorem hz32 : Z5 3 2 = 0 := rfl
theorem hz33 : Z5 3 3 = -2 := rfl
theorem hz34 : Z5 3 4 = 0 := rfl
theorem hz40 : Z5 4 0 = 0 := rfl
theorem hz41 : Z5 4 1 = 0 := rfl
theorem hz42 : Z5 4 2 = 0 := rfl
theorem hz43 : Z5 4 3 = 0 := rfl
theorem hz44 : Z5 4 4 = 0 := rfl

/-- L13: every one of the 25 commutator entries vanishes, for all integers t, e, d, b -/
theorem sz_commutes (t e d b : Int) : commZ (Hall t e d b) 0 0 = 0 ∧ commZ (Hall t e d b) 0 1 = 0 ∧ commZ (Hall t e d b) 0 2 = 0 ∧ commZ (Hall t e d b) 0 3 = 0 ∧ commZ (Hall t e d b) 0 4 = 0 ∧ commZ (Hall t e d b) 1 0 = 0 ∧ commZ (Hall t e d b) 1 1 = 0 ∧ commZ (Hall t e d b) 1 2 = 0 ∧ commZ (Hall t e d b) 1 3 = 0 ∧ commZ (Hall t e d b) 1 4 = 0 ∧ commZ (Hall t e d b) 2 0 = 0 ∧ commZ (Hall t e d b) 2 1 = 0 ∧ commZ (Hall t e d b) 2 2 = 0 ∧ commZ (Hall t e d b) 2 3 = 0 ∧ commZ (Hall t e d b) 2 4 = 0 ∧ commZ (Hall t e d b) 3 0 = 0 ∧ commZ (Hall t e d b) 3 1 = 0 ∧ commZ (Hall t e d b) 3 2 = 0 ∧ commZ (Hall t e d b) 3 3 = 0 ∧ commZ (Hall t e d b) 3 4 = 0 ∧ commZ (Hall t e d b) 4 0 = 0 ∧ commZ (Hall t e d b) 4 1 = 0 ∧ commZ (Hall t e d b) 4 2 = 0 ∧ commZ (Hall t e d b) 4 3 = 0 ∧ commZ (Hall t e d b) 4 4 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp only [commZ, ha00, ha01, ha02, ha03, ha04, ha10, ha11, ha12, ha13, ha14, ha20, ha21, ha22, ha23, ha24, ha30, ha31, ha32, ha33, ha34, ha40, ha41, ha42, ha43, ha44, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] <;> omega

/-- spin-flip tunnelling (a spin–orbit term): uu ↔ (0,2). Kept for the known-bad and as the named threat. -/
def Hso (i j : Fin 5) : Int :=
  match i.val, j.val with
  | 0, 4 => 1 | 4, 0 => 1 | _, _ => 0

end DotV4

/-
  v0+5 · 2026-12-15 · appended. Rec 3: the room's closure, derived from commutation alone.
  For ANY integer matrix A whose commutator with S_z vanishes on the entries that matter, and ANY v with S_z·v = 0,
  S_z·(A·v) = 0. Then v0+3's block_closed falls out of sz_commutes with no row-by-row work.
-/
namespace DotV5
open DotV1 DotV2 DotV3 DotV4

set_option linter.unusedSimpArgs false in
/-- L15: closure from commutation, for any integer A -/
theorem closure_of_comm (A : Fin 5 → Fin 5 → Int) (v : Fin 5 → Int) (c01 : commZ A 0 1 = 0) (c02 : commZ A 0 2 = 0) (c03 : commZ A 0 3 = 0) (c04 : commZ A 0 4 = 0) (c30 : commZ A 3 0 = 0) (c31 : commZ A 3 1 = 0) (c32 : commZ A 3 2 = 0) (c34 : commZ A 3 4 = 0)
    (hv0 : mv5 Z5 v 0 = 0) (hv3 : mv5 Z5 v 3 = 0) :
    mv5 Z5 (mv5 A v) 0 = 0 ∧ mv5 Z5 (mv5 A v) 1 = 0 ∧ mv5 Z5 (mv5 A v) 2 = 0 ∧
    mv5 Z5 (mv5 A v) 3 = 0 ∧ mv5 Z5 (mv5 A v) 4 = 0 := by
  have a01 : A 0 1 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c01; omega
  have a02 : A 0 2 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c02; omega
  have a03 : A 0 3 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c03; omega
  have a04 : A 0 4 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c04; omega
  have a30 : A 3 0 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c30; omega
  have a31 : A 3 1 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c31; omega
  have a32 : A 3 2 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c32; omega
  have a34 : A 3 4 = 0 := by simp only [commZ, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at c34; omega
  have v0 : v 0 = 0 := by simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at hv0; omega
  have v3 : v 3 = 0 := by simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44] at hv3; omega
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44, a01, a02, a03, a04, a30, a31, a32, a34, v0, v3, Int.mul_zero, Int.zero_mul, Int.add_zero, Int.zero_add]

set_option linter.unusedSimpArgs false in
/-- L16: v0+3's block_closed, now a corollary of sz_commutes + closure_of_comm -/
theorem block_closed_from_sz (t e d b : Int) (v : Fin 5 → Int) (h0 : v 0 = 0) (h3 : v 3 = 0) :
    mv5 (Hall t e d b) v 0 = 0 ∧ mv5 (Hall t e d b) v 3 = 0 := by
  have hv0 : mv5 Z5 v 0 = 0 := by simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44, h0, h3]; omega
  have hv3 : mv5 Z5 v 3 = 0 := by simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44, h0, h3]; omega
  have k := closure_of_comm (Hall t e d b) v (sz_commutes t e d b).2.1 (sz_commutes t e d b).2.2.1 (sz_commutes t e d b).2.2.2.1 (sz_commutes t e d b).2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 hv0 hv3
  have z0 : ∀ w : Fin 5 → Int, mv5 Z5 w 0 = 2 * w 0 := by intro w; simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44]; omega
  have z3 : ∀ w : Fin 5 → Int, mv5 Z5 w 3 = -2 * w 3 := by intro w; simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44]; omega
  have k0 := k.1; have k3 := k.2.2.2.1
  rw [z0] at k0; rw [z3] at k3
  exact ⟨by omega, by omega⟩

end DotV5

/-
  v0+6 · 2026-12-15 · appended. Rec 3: "stays in the room for all time", discrete version.
  Any number of steps of any integer matrix that commutes with S_z keeps an S_z = 0 state at S_z = 0.
-/
namespace DotV6
open DotV1 DotV2 DotV3 DotV4 DotV5

/-- n steps of A applied to v -/
def iter (A : Fin 5 → Fin 5 → Int) : Nat → (Fin 5 → Int) → (Fin 5 → Int)
  | 0, v => v
  | n + 1, v => mv5 A (iter A n v)

/-- L18: induction on closure_of_comm -/
theorem room_forever (A : Fin 5 → Fin 5 → Int) (v : Fin 5 → Int) (c01 : commZ A 0 1 = 0) (c02 : commZ A 0 2 = 0) (c03 : commZ A 0 3 = 0) (c04 : commZ A 0 4 = 0) (c30 : commZ A 3 0 = 0) (c31 : commZ A 3 1 = 0) (c32 : commZ A 3 2 = 0) (c34 : commZ A 3 4 = 0)
    (hv0 : mv5 Z5 v 0 = 0) (hv3 : mv5 Z5 v 3 = 0) :
    ∀ n, mv5 Z5 (iter A n v) 0 = 0 ∧ mv5 Z5 (iter A n v) 3 = 0 := by
  intro n
  induction n with
  | zero => exact ⟨hv0, hv3⟩
  | succ k ih =>
    have h := closure_of_comm A (iter A k v) c01 c02 c03 c04 c30 c31 c32 c34 ih.1 ih.2
    exact ⟨h.1, h.2.2.2.1⟩

set_option linter.unusedSimpArgs false in
/-- L19: under the full swap Hamiltonian (every integer t, e, d, b), no number of steps reaches r or b -/
theorem swap_never_reaches_rb (t e d b : Int) (v : Fin 5 → Int) (h0 : v 0 = 0) (h3 : v 3 = 0) :
    ∀ n, iter (Hall t e d b) n v 0 = 0 ∧ iter (Hall t e d b) n v 3 = 0 := by
  intro n
  have hv0 : mv5 Z5 v 0 = 0 := by simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44, h0, h3]; omega
  have hv3 : mv5 Z5 v 3 = 0 := by simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44, h0, h3]; omega
  have k := room_forever (Hall t e d b) v (sz_commutes t e d b).2.1 (sz_commutes t e d b).2.2.1 (sz_commutes t e d b).2.2.2.1 (sz_commutes t e d b).2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 (sz_commutes t e d b).2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1 hv0 hv3 n
  have z0 : ∀ w : Fin 5 → Int, mv5 Z5 w 0 = 2 * w 0 := by intro w; simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44]; omega
  have z3 : ∀ w : Fin 5 → Int, mv5 Z5 w 3 = -2 * w 3 := by intro w; simp only [mv5, hz00, hz01, hz02, hz03, hz04, hz10, hz11, hz12, hz13, hz14, hz20, hz21, hz22, hz23, hz24, hz30, hz31, hz32, hz33, hz34, hz40, hz41, hz42, hz43, hz44]; omega
  have k0 := k.1; have k3 := k.2
  rw [z0] at k0; rw [z3] at k3
  exact ⟨by omega, by omega⟩

/-- the (0,2) singlet as a vector, for the known-bad -/
def bw5 : Fin 5 → Int := fun i => if i.val = 4 then 1 else 0

end DotV6

/-
  v0+7 · 2026-12-15 · appended. Rec 3: the echo's algebra, in a 2×2 integer model.
  X is the flip; F = diag(p, q) is a static error that is the same in both halves (a detuning: diagonal in the
  basis where the flip swaps the two states). The echo X·F·X·F leaves only a scalar, (p·q)·I: a global phase.
  And the limit, which is why rec 1 needed a composite pulse instead: an error that COMMUTES with the flip
  (collinear with it, like the nuclear wobble on the gradient) is NOT cancelled (see KnownBad8).
-/
namespace Echo

abbrev M2 := Fin 2 → Fin 2 → Int

def mul (A B : M2) : M2 := fun i j => A i 0 * B 0 j + A i 1 * B 1 j
def X : M2 := fun i j => if i = j then 0 else 1
def F (p q : Int) : M2 := fun i j => if i = j then (if i.val = 0 then p else q) else 0
def scal (k : Int) : M2 := fun i j => if i = j then k else 0

theorem x00 : X 0 0 = 0 := rfl
theorem x01 : X 0 1 = 1 := rfl
theorem x10 : X 1 0 = 1 := rfl
theorem x11 : X 1 1 = 0 := rfl
theorem f00 (p q : Int) : F p q 0 0 = p := rfl
theorem f01 (p q : Int) : F p q 0 1 = 0 := rfl
theorem f10 (p q : Int) : F p q 1 0 = 0 := rfl
theorem f11 (p q : Int) : F p q 1 1 = q := rfl
theorem s00 (k : Int) : scal k 0 0 = k := rfl
theorem s01 (k : Int) : scal k 0 1 = 0 := rfl
theorem s10 (k : Int) : scal k 1 0 = 0 := rfl
theorem s11 (k : Int) : scal k 1 1 = k := rfl

/-- L22: the flip and the error trade places: X·F·X = diag(q, p), for every integer p, q -/
theorem flip_swaps (p q : Int) :
    mul (mul X (F p q)) X 0 0 = q ∧ mul (mul X (F p q)) X 0 1 = 0 ∧
    mul (mul X (F p q)) X 1 0 = 0 ∧ mul (mul X (F p q)) X 1 1 = p := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> simp only [mul, x00, x01, x10, x11, f00, f01, f10, f11] <;> omega

set_option linter.unusedSimpArgs false in
/-- L21: the echo X·F·X·F is the scalar p·q, for every integer p, q: the static error is gone up to a global factor -/
theorem echo_scalar (p q : Int) :
    mul (mul (mul X (F p q)) X) (F p q) 0 0 = scal (p * q) 0 0 ∧
    mul (mul (mul X (F p q)) X) (F p q) 0 1 = scal (p * q) 0 1 ∧
    mul (mul (mul X (F p q)) X) (F p q) 1 0 = scal (p * q) 1 0 ∧
    mul (mul (mul X (F p q)) X) (F p q) 1 1 = scal (p * q) 1 1 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;>
    simp only [mul, x00, x01, x10, x11, f00, f01, f10, f11, s00, s01, s10, s11,
      Int.zero_mul, Int.mul_zero, Int.zero_add, Int.add_zero, Int.one_mul, Int.mul_one, Int.mul_comm]

/-- an error that commutes with the flip (collinear with it), for the known-bad -/
def G (a b : Int) : M2 := fun i j => if i = j then a else b

end Echo

/-! ## v0+8 · BB1 first-order cancellation, exact (appended; everything above untouched)
Rationals alone are NOT enough: sin φ = √15/4. Numbers live in ℤ[√k] as pairs (a, b) = a + b·√k, with the
denominators carried by hand as integer scales. For BB1, k = 15, 4·cos φ = −1, 4·sin φ = √15.
In the toggling frame the first-order error of Rx(θ)·R_φ(π)·R_3φ(2π)·R_φ(π) is
  θ·x̂ + π·n_φ + 2π·(n_3φ reflected across n_φ) + π·n_φ,   with θ = π. -/
namespace BB1

/-- a + b·√k, k fixed by the caller -/
structure E where
  a : Int
  b : Int
deriving DecidableEq, Repr

def add (x y : E) : E := ⟨x.a + y.a, x.b + y.b⟩
def neg (x : E) : E := ⟨-x.a, -x.b⟩
def sc (n : Int) (x : E) : E := ⟨n * x.a, n * x.b⟩
/-- multiplication in ℤ[√k] -/
def mul (k : Int) (x y : E) : E := ⟨x.a * y.a + k * x.b * y.b, x.a * y.b + x.b * y.a⟩

/-- 16·cos 2φ and 16·sin 2φ from c4 = 4 cos φ, s4 = 4 sin φ (double angle) -/
def c2 (k : Int) (c _s : E) : E := add (sc 2 (mul k c c)) ⟨-16, 0⟩
def s2 (k : Int) (c s : E) : E := sc 2 (mul k s c)
/-- 64·cos 3φ and 64·sin 3φ (angle addition 2φ + φ) -/
def c3 (k : Int) (c s : E) : E := add (mul k (c2 k c s) c) (neg (mul k (s2 k c s) s))
def s3 (k : Int) (c s : E) : E := add (mul k (s2 k c s) c) (mul k (c2 k c s) s)
/-- 256·(n_φ · n_3φ) -/
def dot (k : Int) (c s : E) : E := add (mul k c (c3 k c s)) (mul k s (s3 k c s))
/-- 1024·(reflection of n_3φ across n_φ) = 2(u·w)u − w, each part brought to scale 1024 -/
def rx (k : Int) (c s : E) : E := add (sc 2 (mul k (dot k c s) c)) (neg (sc 16 (c3 k c s)))
def ry (k : Int) (c s : E) : E := add (sc 2 (mul k (dot k c s) s)) (neg (sc 16 (s3 k c s)))
/-- 1024/π × the first-order error: θ = π on x, π·u, 2π·reflection, π·u -/
def errx (k : Int) (c s : E) : E := add (add ⟨1024, 0⟩ (sc 512 c)) (sc 2 (rx k c s))
def erry (k : Int) (c s : E) : E := add (sc 512 s) (sc 2 (ry k c s))

/-- BB1's angle: 4 cos φ = −1, 4 sin φ = √15 -/
def cB : E := ⟨-1, 0⟩
def sB : E := ⟨0, 1⟩

/-- L24a: n_φ is a unit vector (16 = 16) -/
theorem unit_phi : add (mul 15 cB cB) (mul 15 sB sB) = ⟨16, 0⟩ := by decide
/-- L24b: the triple-angle step gives n_3φ = (11, −3√15)/16 -/
theorem n3 : c3 15 cB sB = ⟨44, 0⟩ ∧ s3 15 cB sB = ⟨0, -12⟩ := by decide
/-- L24c: n_3φ is a unit vector (4096 = 64²) -/
theorem unit_3phi : add (mul 15 (c3 15 cB sB) (c3 15 cB sB)) (mul 15 (s3 15 cB sB) (s3 15 cB sB)) = ⟨4096, 0⟩ := by decide
/-- the dot product n_φ·n_3φ = −7/8 -/
theorem dot_val : dot 15 cB sB = ⟨-224, 0⟩ := by decide
/-- L25: the reflection of n_3φ across n_φ is n_−φ = (−1/4, −√15/4), i.e. 256·(cB, −sB) at scale 1024 -/
theorem reflect_is_minus_phi : rx 15 cB sB = sc 256 cB ∧ ry 15 cB sB = sc 256 (neg sB) := by decide
/-- L26: BB1's total first-order error is exactly zero -/
theorem first_order_zero : errx 15 cB sB = ⟨0, 0⟩ ∧ erry 15 cB sB = ⟨0, 0⟩ := by decide

end BB1

/-! ## v0+9 · BB1 cancellation for EVERY θ, symbolically (appended; everything above untouched)
Formal symbols: θ, and the products π·cos φ and π·sin φ kept as atoms. A first-order error is a linear form in them,
stored as integer coefficients. Toggling-frame turns: θ along x̂, then π, 2π, π along n_φ, n_−φ, n_φ. -/
namespace BB1Sym

/-- a linear form a·θ + b·(π cos φ) + d·(π sin φ), as integer coefficients -/
structure F where
  th : Int
  pc : Int
  ps : Int
deriving DecidableEq, Repr

def addF (u v : F) : F := ⟨u.th + v.th, u.pc + v.pc, u.ps + v.ps⟩
/-- a turn of k·π about n_{σφ} (σ = ±1) adds k·(π cos φ) to x and σ·k·(π sin φ) to y -/
def turnX (k : Int) : F := ⟨0, k, 0⟩
def turnY (k σ : Int) : F := ⟨0, 0, σ * k⟩
/-- BB1's toggling-frame error, x part and y part -/
def ex : F := addF ⟨1, 0, 0⟩ (addF (turnX 1) (addF (turnX 2) (turnX 1)))
def ey : F := addF (turnY 1 1) (addF (turnY 2 (-1)) (turnY 1 1))

/-- L28: computed coefficients: x error = θ + 4·(π cos φ), y error = 0 -/
theorem coeffs : ex = ⟨1, 4, 0⟩ ∧ ey = ⟨0, 0, 0⟩ := by decide

/-- evaluate a form at values θ, π cos φ, π sin φ (any integers, standing for the formal symbols) -/
def ev (u : F) (t pc ps : Int) : Int := u.th * t + u.pc * pc + u.ps * ps

/-- L29: for EVERY θ and every value of π cos φ with 4·(π cos φ) = −θ (φ = arccos(−θ/4π)), the x error is 0 -/
theorem x_cancels (t pc ps : Int) (h : 4 * pc = -t) : ev ex t pc ps = 0 := by
  simp only [ev, ex, addF, turnX]; omega

/-- L30: for EVERY value of π sin φ the y error is 0, with no condition at all -/
theorem y_cancels (t pc ps : Int) : ev ey t pc ps = 0 := by
  simp only [ev, ey, addF, turnY]; omega

/-- the same, for the actual products π·c: θ + p·c + 2·(p·c) + p·c = 0 whenever 4·(p·c) = −θ -/
theorem x_cancels_prod (t p c : Int) (h : 4 * (p * c) = -t) : t + p * c + 2 * (p * c) + p * c = 0 := by
  generalize p * c = k at h ⊢; omega

end BB1Sym

/-! ## v0+10 · the reflection for ANY vector (appended; everything above untouched)
u = (c, s) and n_3φ written homogeneously as (c³ − 3cs², 3c²s − s³) (de Moivre). The reflection 2(u·w)u − |u|²w equals
|u|⁴·(c, −s) for EVERY integer c, s: no unit condition needed, because both sides are homogeneous of degree 5. With
c² + s² = 1 it is exactly n_−φ. Proof: expand, write 2x and 3x as sums, normalize monomials (ac_nf), close by omega.
(grind proves it too, but pulls in Classical.choice, which the gate forbids.) -/
namespace BB1Any

private theorem two (x : Int) : 2 * x = x + x := by omega
private theorem three (x : Int) : 3 * x = x + x + x := by omega

set_option linter.unusedSimpArgs false in
/-- L32: de Moivre: (c² − s² + i·2cs)(c + i·s) = (c³ − 3cs²) + i·(3c²s − s³), real and imaginary parts -/
theorem de_moivre (c s : Int) :
    (c*c - s*s)*c - (2*(c*s))*s = c*c*c - 3*c*(s*s) ∧ (c*c - s*s)*s + (2*(c*s))*c = 3*(c*c)*s - s*s*s := by
  refine ⟨?_, ?_⟩ <;> simp only [two, three, Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul] <;> ac_nf <;> omega

/-- L33x: the x-part of the reflection, for all c, s -/
theorem reflect_x (c s : Int) :
    2*(c*(c*c*c-3*c*(s*s))+s*(3*(c*c)*s-s*s*s))*c - (c*c+s*s)*(c*c*c-3*c*(s*s)) = (c*c+s*s)*(c*c+s*s)*c := by
  simp only [two, three, Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]; ac_nf; omega

/-- L33y: the y-part of the reflection, for all c, s: it lands on −s -/
theorem reflect_y (c s : Int) :
    2*(c*(c*c*c-3*c*(s*s))+s*(3*(c*c)*s-s*s*s))*s - (c*c+s*s)*(3*(c*c)*s-s*s*s) = -((c*c+s*s)*(c*c+s*s)*s) := by
  simp only [two, three, Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]; ac_nf; omega

/-- L34: on the unit circle the reflection of n_3φ across n_φ is exactly n_−φ = (c, −s) -/
theorem reflect_unit (c s : Int) (h : c*c + s*s = 1) :
    2*(c*(c*c*c-3*c*(s*s))+s*(3*(c*c)*s-s*s*s))*c - (c*c+s*s)*(c*c*c-3*c*(s*s)) = c ∧
    2*(c*(c*c*c-3*c*(s*s))+s*(3*(c*c)*s-s*s*s))*s - (c*c+s*s)*(3*(c*c)*s-s*s*s) = -s := by
  refine ⟨?_, ?_⟩
  · rw [reflect_x, h]; omega
  · rw [reflect_y, h]; omega

/-- the reflection as a function, for the known-bad -/
def refl (c s wx wy : Int) : Int × Int :=
  (2*(c*wx + s*wy)*c - (c*c+s*s)*wx, 2*(c*wx + s*wy)*s - (c*c+s*s)*wy)

end BB1Any

/-! ## v0+11 · first-order errors add (appended; everything above untouched)
Toggling-frame first-order error of a sequence: err = Σ_k R_k·v_k, with R_k the integer 3×3 frame of step k and v_k
that step's perturbation vector. It is linear in the v_k, so the push's error plus the hum's error equals the error of
both together, for every sequence length and every frame list. Second order (cross products of steps) is NOT additive. -/
namespace FirstOrder

structure V3 where
  x : Int
  y : Int
  z : Int
deriving DecidableEq, Repr

structure M3 where
  a : Int
  b : Int
  c : Int
  d : Int
  e : Int
  f : Int
  g : Int
  h : Int
  i : Int
deriving DecidableEq, Repr

def vadd (u v : V3) : V3 := ⟨u.x + v.x, u.y + v.y, u.z + v.z⟩
def vzero : V3 := ⟨0, 0, 0⟩
def mv (m : M3) (v : V3) : V3 :=
  ⟨m.a * v.x + m.b * v.y + m.c * v.z, m.d * v.x + m.e * v.y + m.f * v.z, m.g * v.x + m.h * v.y + m.i * v.z⟩

/-- first-order error: Σ_k R_k·v_k over paired frames and perturbations -/
def err : List M3 → List V3 → V3
  | m :: ms, v :: vs => vadd (mv m v) (err ms vs)
  | _, _ => vzero

/-- step-wise sum of two perturbation lists (push + hum, step by step) -/
def ladd : List V3 → List V3 → List V3
  | u :: us, v :: vs => vadd u v :: ladd us vs
  | _, _ => []

/-- L37: each frame acts linearly: R·(a + b) = R·a + R·b, every integer matrix and vector -/
theorem mv_add (m : M3) (u v : V3) : mv m (vadd u v) = vadd (mv m u) (mv m v) := by
  simp only [mv, vadd, Int.mul_add, V3.mk.injEq]
  refine ⟨?_, ?_, ?_⟩ <;> omega

theorem vadd_zero (u : V3) : vadd u vzero = u := by
  cases u; simp only [vadd, vzero, Int.add_zero]

theorem vadd_swap (a b c d : V3) : vadd (vadd a b) (vadd c d) = vadd (vadd a c) (vadd b d) := by
  simp only [vadd, V3.mk.injEq]; refine ⟨?_, ?_, ?_⟩ <;> omega

/-- L38: the whole first-order error is additive, for every frame list and every pair of equal-length perturbation lists -/
theorem err_add : ∀ (ms : List M3) (us vs : List V3), us.length = vs.length →
    err ms (ladd us vs) = vadd (err ms us) (err ms vs)
  | [], _, _, _ => by simp only [err, vadd, vzero, Int.add_zero]
  | _ :: _, [], [], _ => by simp only [ladd, err, vadd, vzero, Int.add_zero]
  | _ :: _, [], _ :: _, h => (Nat.succ_ne_zero _ h.symm).elim
  | _ :: _, _ :: _, [], h => (Nat.succ_ne_zero _ h).elim
  | m :: ms, u :: us, v :: vs, h => by
      have h' : us.length = vs.length := Nat.succ.inj h
      simp only [ladd, err, mv_add, err_add ms us vs h', vadd_swap]

/-- frames of a BB1-like sequence: identity, a quarter turn about z, a half turn, a quarter turn back -/
def I3 : M3 := ⟨1, 0, 0, 0, 1, 0, 0, 0, 1⟩
def Qz : M3 := ⟨0, -1, 0, 1, 0, 0, 0, 0, 1⟩
def Hz : M3 := ⟨-1, 0, 0, 0, -1, 0, 0, 0, 1⟩
def Qz' : M3 := ⟨0, 1, 0, -1, 0, 0, 0, 0, 1⟩
def frames : List M3 := [I3, Qz, Hz, Qz']
/-- push: sideways kicks during the exchange steps; hum: a z-tilt during the gradient steps (integer stand-ins) -/
def push : List V3 := [⟨0, 0, 0⟩, ⟨2, 3, 0⟩, ⟨0, 0, 0⟩, ⟨1, 4, 0⟩]
def hum : List V3 := [⟨0, 0, 5⟩, ⟨0, 0, 0⟩, ⟨0, 0, 5⟩, ⟨0, 0, 0⟩]

/-- L39: on the concrete sequence, err(push) + err(hum) = err(push + hum) -/
theorem shares_add : vadd (err frames push) (err frames hum) = err frames (ladd push hum) := by decide

/-- the second-order cross term of two steps (a cross product), for the known-bad -/
def cross (u v : V3) : V3 := ⟨u.y * v.z - u.z * v.y, u.z * v.x - u.x * v.z, u.x * v.y - u.y * v.x⟩

end FirstOrder

/-! ## v0+12 · the second-order cross term is bilinear (appended; everything above untouched)
cross(a + b, c) = cross(a, c) + cross(b, c), and likewise in the second slot. So for push + hum the cross term splits
exactly as cross(p, p') + cross(h, h') + [cross(p, h') + cross(h, p')]: the part that fails to add is exactly the two
mixed terms. -/
namespace SecondOrder
open FirstOrder

/-- L41a: linear in the first slot, every integer vector -/
theorem cross_add_left (a b c : V3) : cross (vadd a b) c = vadd (cross a c) (cross b c) := by
  simp only [cross, vadd, Int.add_mul, V3.mk.injEq]
  refine ⟨?_, ?_, ?_⟩ <;> omega

/-- L41b: linear in the second slot -/
theorem cross_add_right (a b c : V3) : cross a (vadd b c) = vadd (cross a b) (cross a c) := by
  simp only [cross, vadd, Int.mul_add, V3.mk.injEq]
  refine ⟨?_, ?_, ?_⟩ <;> omega

/-- L42: the exact split: the non-additive part of the cross term is the two mixed terms -/
theorem cross_split (p h p' h' : V3) :
    cross (vadd p h) (vadd p' h') = vadd (vadd (cross p p') (cross h h')) (vadd (cross p h') (cross h p')) := by
  rw [cross_add_left, cross_add_right, cross_add_right]
  simp only [vadd, V3.mk.injEq]; refine ⟨?_, ?_, ?_⟩ <;> omega

/-- the mixed part, by name -/
def mixed (p h p' h' : V3) : V3 := vadd (cross p h') (cross h p')

/-- L43: on KnownBad12's own vectors: cross(both) − [cross(p,p') + cross(h,h')] is exactly the mixed part, (−1, −1, 0) -/
theorem kb12_gap : cross (vadd ⟨1, 0, 0⟩ ⟨0, 0, 1⟩) (vadd ⟨0, 1, 0⟩ ⟨0, 0, 1⟩) =
    vadd (vadd (cross ⟨1, 0, 0⟩ ⟨0, 1, 0⟩) (cross ⟨0, 0, 1⟩ ⟨0, 0, 1⟩)) (mixed ⟨1, 0, 0⟩ ⟨0, 0, 1⟩ ⟨0, 1, 0⟩ ⟨0, 0, 1⟩) ∧
    mixed ⟨1, 0, 0⟩ ⟨0, 0, 1⟩ ⟨0, 1, 0⟩ ⟨0, 0, 1⟩ = ⟨-1, -1, 0⟩ := by decide

end SecondOrder

/-! ## v0+13 · switch off either cause and the mixed term vanishes (appended; everything above untouched) -/
namespace MixedOff
open FirstOrder SecondOrder

/-- L45: a zero vector kills the cross term, in either slot -/
theorem cross_zero_right (a : V3) : cross a vzero = vzero := by
  simp only [cross, vzero, Int.mul_zero, Int.sub_zero]
theorem cross_zero_left (a : V3) : cross vzero a = vzero := by
  simp only [cross, vzero, Int.zero_mul, Int.sub_zero]

theorem vadd_vzero (a : V3) : vadd vzero a = a := by
  cases a; simp only [vadd, vzero, Int.zero_add]

/-- L46a: hum off (h = h′ = 0): the mixed term is zero, for every push -/
theorem mixed_hum_off (p p' : V3) : mixed p vzero p' vzero = vzero := by
  simp only [mixed, cross_zero_right, cross_zero_left, vadd_vzero]

/-- L46b: push off (p = p′ = 0): the mixed term is zero, for every hum -/
theorem mixed_push_off (h h' : V3) : mixed vzero h vzero h' = vzero := by
  simp only [mixed, cross_zero_right, cross_zero_left, vadd_vzero]

/-- L47: with the hum off, the second-order term of push + hum is the push's own term alone -/
theorem hum_off_only_push (p p' : V3) : cross (vadd p vzero) (vadd p' vzero) = cross p p' := by
  rw [cross_split, cross_zero_right, cross_zero_left, cross_zero_right]
  cases (cross p p'); simp only [vadd, vzero, Int.add_zero]

end MixedOff

/-! ## v0+14 · the detour's phase is k·Δ·f (appended; everything above untouched)
A path that spans a list of turns picks up phase Δ·ΣL_i. Shortening every spanned turn by f changes that by exactly
−k·Δ·f, with k the number of spanned turns, for every list, every Δ and every f. -/
namespace DetourPhase

def sumL : List Int → Int
  | [] => 0
  | x :: xs => x + sumL xs

def shorten (f : Int) : List Int → List Int
  | [] => []
  | x :: xs => (x - f) :: shorten f xs

/-- L49: Σ(L_i − f) = ΣL_i − length·f, every list -/
theorem sum_shorten (f : Int) : ∀ (ls : List Int), sumL (shorten f ls) = sumL ls - (ls.length : Int) * f
  | [] => by simp only [shorten, sumL, List.length_nil, Int.natCast_zero, Int.zero_mul, Int.sub_zero]
  | x :: xs => by
      have ih := sum_shorten f xs
      simp only [shorten, sumL, List.length_cons, ih, Int.natCast_add, Int.add_mul]
      omega

/-- L50: the phase Δ·Σ changes by exactly −k·Δ·f, k = number of spanned turns -/
theorem phase_shift (Δ f : Int) (ls : List Int) :
    Δ * sumL (shorten f ls) = Δ * sumL ls - (ls.length : Int) * (Δ * f) := by
  rw [sum_shorten, Int.mul_sub, Int.mul_left_comm]

/-- the sequence's four gradient turns (in units of π/ΔB) and which the detour spans: the two middle ones -/
def turns : List Int := [1, 1, 2, 1]
def span : List Bool := [false, true, true, false]
/-- a cut pattern (how much each turn is shortened per unit f), and the detour's phase rate: Σ over spanned turns of the cut -/
def rate (cuts : List Int) : Int := ((span.zip cuts).filter (·.1)).foldr (fun p acc => p.2 + acc) 0

/-- L51: both middle turns cut → k = 2 · the π-turn only → 1 · the outer turns only → 0 -/
theorem rates : rate [0, 1, 1, 0] = 2 ∧ rate [0, 1, 0, 0] = 1 ∧ rate [1, 0, 0, 1] = 0 := by decide

end DetourPhase

/-! ## v0+15 · the tie rule is symmetric and monotone (appended; everything above untouched)
tie d a b : |d| ≤ a + b, written without abs as d ≤ a + b ∧ −d ≤ a + b. Integers stand for P differences and ripple amplitudes in a
common unit (1e-5 here). -/
namespace TieRule

def tie (d a b : Int) : Prop := d ≤ a + b ∧ -d ≤ a + b
instance (d a b : Int) : Decidable (tie d a b) := by unfold tie; exact inferInstance

/-- the verdict for a call that the second result is greater -/
inductive Verdict | TIE | LIT | DEAD
deriving DecidableEq, Repr
def verdict (d a b : Int) : Verdict := if tie d a b then .TIE else if 0 < d then .LIT else .DEAD

/-- L53: symmetric: swapping the two results (d → −d, ripples swapped) keeps a TIE a TIE -/
theorem tie_swap (d a b : Int) : tie d a b ↔ tie (-d) b a := by
  unfold tie; constructor <;> intro ⟨h1, h2⟩ <;> refine ⟨?_, ?_⟩ <;> omega

/-- L54: monotone: widening a ripple keeps a TIE a TIE -/
theorem tie_widen (d a a' b : Int) (ha : a ≤ a') (h : tie d a b) : tie d a' b := by
  unfold tie at *; obtain ⟨h1, h2⟩ := h; refine ⟨?_, ?_⟩ <;> omega

/-- L55: contrapositive: a non-tie under the wider ripple was a non-tie under the narrower one -/
theorem not_tie_narrow (d a a' b : Int) (ha : a ≤ a') (h : ¬ tie d a' b) : ¬ tie d a b :=
  fun ht => h (tie_widen d a a' b ha ht)

/-- L56: the two recorded cases, in units of 1e-5 (rounded): v0+12 D3 is a TIE, v0+11 H2 is LIT -/
theorem recorded : verdict 37 24 22 = .TIE ∧ verdict 290 40 31 = .LIT := by decide

end TieRule

/-! ## v0+16 · landing order (appended; everything above untouched)
Near the landing, g ≈ c·(1 − x)², and the time spent with g < δ satisfies c·t² = δ. Working with the squared time T = t² keeps it in ℕ:
c·T = δ. A landing half as steep (c instead of 2c) spends twice the squared time. -/
namespace LandingOrder

/-- L58: soft landing (c) vs a landing twice as steep (2c): T_s = 2·T_c -/
theorem half_steep_twice_time (c Ts Tc δ : Nat) (hc : 0 < c) (hs : c * Ts = δ) (hcos : (2 * c) * Tc = δ) : Ts = 2 * Tc := by
  have h : c * Ts = c * (2 * Tc) := by rw [hs, ← hcos, Nat.mul_assoc, Nat.mul_left_comm]
  exact Nat.eq_of_mul_eq_mul_left hc h

/-- L59: monotone: a gentler landing (smaller c) spends strictly longer, given the same δ -/
theorem gentler_longer (c₁ c₂ T₁ T₂ : Nat) (hlt : c₁ < c₂) (hT : 0 < T₂) (h : c₁ * T₁ = c₂ * T₂) : T₂ < T₁ := by
  apply Nat.lt_of_not_le; intro hle
  have h1 : c₁ * T₁ ≤ c₁ * T₂ := Nat.mul_le_mul_left c₁ hle
  have h2 : c₁ * T₂ < c₂ * T₂ := Nat.mul_lt_mul_of_pos_right hlt hT
  omega

/-- L60: concrete: δ = 8, c = 1 vs 2: T = 8 vs 4 -/
def T (c δ : Nat) : Nat := δ / c
theorem concrete : T 1 8 = 8 ∧ T 2 8 = 4 ∧ T 2 8 < T 1 8 := by decide

end LandingOrder

/-! ## v0+17 · the time budget (appended; everything above untouched)
A ramp of fixed length T is a list of integer time slices summing to T. Giving the landing more time takes exactly that much from the rest. -/
namespace TimeBudget

def total : List Nat → Nat
  | [] => 0
  | x :: xs => x + total xs

/-- L62: split into a landing slice and the rest: (a + d) + Σrest′ = a + Σrest forces Σrest′ + d = Σrest -/
theorem landing_costs (a d T : Nat) (rest rest' : List Nat) (h1 : total (a :: rest) = T) (h2 : total ((a + d) :: rest') = T) :
    total rest' + d = total rest := by
  simp only [total] at h1 h2; omega

/-- replace slice i by v -/
def setAt : List Nat → Nat → Nat → List Nat
  | [], _, _ => []
  | _ :: xs, 0, v => v :: xs
  | x :: xs, i + 1, v => x :: setAt xs i v

/-- slice i (0 past the end) -/
def getAt : List Nat → Nat → Nat
  | [], _ => 0
  | x :: _, 0 => x
  | _ :: xs, i + 1 => getAt xs i

/-- L63: replacing any one slice changes the total by exactly the change in that slice, for every list and index in range -/
theorem total_setAt : ∀ (l : List Nat) (i v : Nat), i < l.length → total (setAt l i v) + getAt l i = total l + v
  | [], _, _, h => by simp at h
  | x :: xs, 0, v, _ => by simp only [setAt, total, getAt]; omega
  | x :: xs, i + 1, v, h => by
      have h' : i < xs.length := by simp only [List.length_cons] at h; omega
      have ih := total_setAt xs i v h'
      simp only [setAt, total, getAt]; omega

/-- L64: slices [3, 5, 1] (total 9): landing +2 leaves 4 for the rest -/
theorem concrete : total [3, 5, 1] = 9 ∧ total [5, 3, 1] = 9 ∧ total [3 + 2, 4 - 1, 1] = 9 ∧ 9 - (3 + 2) = 4 := by decide

end TimeBudget

/-! ## v0+18 · RoundAgree: rounding to a declared precision makes two machines agree, except across a boundary.
Rounding to precision q is the bucket x / q (ℕ, floor). Two machines' inputs x ≤ y. -/
namespace RoundAgree

/-- L66: no multiple of q in (x, y] (y < (x / q + 1) · q) → the same bucket -/
theorem agree (q x y : Nat) (hxy : x ≤ y) (hy : y < (x / q + 1) * q) : y / q = x / q := by
  have hq : 0 < q := by
    rcases Nat.eq_zero_or_pos q with h | h
    · subst h; simp at hy
    · exact h
  have h1 : x / q * q ≤ y := Nat.le_trans (Nat.div_mul_le_self x q) hxy
  have h2 : x / q ≤ y / q := (Nat.le_div_iff_mul_le hq).2 h1
  have h3 : y / q < x / q + 1 := (Nat.div_lt_iff_lt_mul hq).2 hy
  omega

/-- L67: close inputs agree when the gap fits before the next boundary: x mod q + (y − x) < q -/
theorem agree_close (q x y : Nat) (hxy : x ≤ y) (h : x % q + (y - x) < q) : y / q = x / q := by
  apply agree q x y hxy
  have := Nat.div_add_mod x q
  have e : (x / q + 1) * q = q * (x / q) + q := by rw [Nat.add_mul, Nat.one_mul, Nat.mul_comm]
  omega

/-- L68: a boundary between them splits them: (x / q + 1) · q ≤ y → x / q < y / q -/
theorem split (q x y : Nat) (hq : 0 < q) (hb : (x / q + 1) * q ≤ y) : x / q < y / q :=
  Nat.lt_of_lt_of_le (Nat.lt_succ_self _) ((Nat.le_div_iff_mul_le hq).2 hb)

/-- L69: q 10: 13 and 18 agree; 19 and 20 differ by 1 and disagree -/
theorem concrete : 13 / 10 = 18 / 10 ∧ 19 / 10 ≠ 20 / 10 ∧ 20 - 19 < 10 := by decide

end RoundAgree

/-! ## v0+19 · ResidualShift: a fit's residual ignores a constant shift, and is only as exact as its inputs. -/
namespace ResidualShift

/-- a fit: additive, and exact on constants (a least-squares quadratic is both) -/
structure Fit where
  fit : (Nat → Int) → (Nat → Int)
  add : ∀ (P Q : Nat → Int) (i : Nat), fit (fun j => P j + Q j) i = fit P i + fit Q i
  const : ∀ (c : Int) (i : Nat), fit (fun _ => c) i = c

def resid (F : Fit) (P : Nat → Int) (i : Nat) : Int := P i - F.fit P i

/-- L71: shifting P by a constant leaves the residual unchanged -/
theorem resid_shift (F : Fit) (P : Nat → Int) (c : Int) (i : Nat) :
    resid F (fun j => P j + c) i = resid F P i := by
  unfold resid
  have h := F.add P (fun _ => c) i
  rw [F.const c i] at h
  rw [h]
  show P i + c - (F.fit P i + c) = P i - F.fit P i
  omega

/-- L72: inputs known to ±e each → the residual is known to ±2e; its own size doesn't enter -/
theorem resid_error (p f d1 d2 e : Int) (h1 : -e ≤ d1 ∧ d1 ≤ e) (h2 : -e ≤ d2 ∧ d2 ≤ e) :
    -(2 * e) ≤ ((p + d1) - (f + d2)) - (p - f) ∧ ((p + d1) - (f + d2)) - (p - f) ≤ 2 * e := by
  obtain ⟨a, b⟩ := h1; obtain ⟨c, d⟩ := h2
  refine ⟨?_, ?_⟩ <;> omega

/-- third difference on a grid: the residual of a quadratic -/
def d3 (P : Nat → Int) (i : Nat) : Int := P (i + 3) - 3 * P (i + 2) + 3 * P (i + 1) - P i

/-- L73: i² + 7 and i² have the same (zero) third differences at i = 0..4 -/
theorem concrete :
    (List.range 5).map (d3 (fun j => (j : Int) * j + 7)) = (List.range 5).map (d3 (fun j => (j : Int) * j)) ∧
    (List.range 5).map (d3 (fun j => (j : Int) * j)) = [0, 0, 0, 0, 0] := by decide

end ResidualShift

/-! ## v0+20 · Grouping: an exact sum ignores how it's grouped; a rounded one doesn't. -/
namespace Grouping

def sumL : List Nat → Nat | [] => 0 | x :: xs => x + sumL xs

theorem sumL_append : ∀ (a b : List Nat), sumL (a ++ b) = sumL a + sumL b
  | [], b => by simp [sumL]
  | x :: xs, b => by simp only [List.cons_append, sumL]; rw [sumL_append xs b]; omega

/-- L75: split anywhere, same total -/
theorem split_any (l : List Nat) (k : Nat) : sumL l = sumL (l.take k) + sumL (l.drop k) := by
  rw [← sumL_append, List.take_append_drop]

/-- L76: any grouping of three agrees -/
theorem assoc3 (a b c : Nat) : (a + b) + c = a + (b + c) := by omega

/-- one significant digit, floor (below 1000) -/
def rnd (n : Nat) : Nat := if n < 10 then n else if n < 100 then n / 10 * 10 else n / 100 * 100
def radd (a b : Nat) : Nat := rnd (a + b)

/-- L77: (5 ⊕ 6) ⊕ 90 = 100, 5 ⊕ (6 ⊕ 90) = 90: grouping changes a rounded total -/
theorem rounded_grouping : radd (radd 5 6) 90 = 100 ∧ radd 5 (radd 6 90) = 90 := by decide

end Grouping

/-! ## v0+21 · StepError: a stepped evolution's error, in scaled ℕ units. Per step, phase x = Δ·dt and angle jump j give error ≤ x²·j/2. -/
namespace StepError

def bound (x j : Nat) : Nat := x * x * j / 2

def sumL : List Nat → Nat | [] => 0 | a :: as => a + sumL as

/-- L79: if each step's error is within its bound, the total error is within the total bound -/
theorem total_le : ∀ (e b : List Nat), e.length = b.length → (∀ i, e.getD i 0 ≤ b.getD i 0) → sumL e ≤ sumL b
  | [], [], _, _ => Nat.le_refl 0
  | x :: xs, y :: ys, hl, h => by
    have h0 := h 0
    have ht : sumL xs ≤ sumL ys := total_le xs ys (Nat.succ.inj hl) (fun i => h (i + 1))
    simp only [List.getD_cons_zero] at h0
    simp only [sumL]; omega
  | [], _ :: _, hl, _ => absurd hl (Nat.succ_ne_zero _).symm
  | _ :: _, [], hl, _ => absurd hl (Nat.succ_ne_zero _)

/-- L80: halving the phase per step quarters the bound (exact when y²·j is even) -/
theorem halve (y j : Nat) (h : (y * y * j) % 2 = 0) : bound (2 * y) j = 4 * bound y j := by
  unfold bound
  have e : 2 * y * (2 * y) * j = 4 * (y * y * j) := by
    rw [show 2 * y * (2 * y) = 4 * (y * y) by rw [Nat.mul_mul_mul_comm]]; rw [Nat.mul_assoc]
  rw [e]; omega

/-- L81: x 4, j 6 → 48; x 2, j 6 → 12 -/
theorem concrete : bound 4 6 = 48 ∧ bound 2 6 = 12 := by decide

end StepError

/-! ## v0+22 · Ladder: the fold's moves under step halving shrink at least 2× each time. Units of 1e-5 (1e-3 = 100). -/
namespace Ladder

/-- L83: the measured moves 6200, 1000, 220, 67 each at most half the one before -/
theorem measured : 2 * 1000 ≤ 6200 ∧ 2 * 220 ≤ 1000 ∧ 2 * 67 ≤ 220 := by decide

/-- L84: halving each time → e(k)·2^k ≤ e(0) -/
theorem decay (e : Nat → Nat) (h : ∀ k, e (k + 1) * 2 ≤ e k) : ∀ k, e k * 2 ^ k ≤ e 0
  | 0 => by simp
  | k + 1 => by
    have ih := decay e h k
    have hk := h k
    rw [Nat.pow_succ, ← Nat.mul_assoc]
    calc e (k + 1) * 2 ^ k * 2 = e (k + 1) * 2 * 2 ^ k := by rw [Nat.mul_right_comm]
      _ ≤ e k * 2 ^ k := Nat.mul_le_mul_right _ hk
      _ ≤ e 0 := ih

/-- L85: from nper 8000 on (e 0 = 67 < 100), every later move stays below 1e-3 -/
theorem stays_under (e : Nat → Nat) (h : ∀ k, e (k + 1) * 2 ≤ e k) (h0 : e 0 = 67) : ∀ k, e k < 100 := by
  intro k
  have d := decay e h k
  have p : 1 ≤ 2 ^ k := Nat.one_le_two_pow
  have : e k ≤ e k * 2 ^ k := Nat.le_mul_of_pos_right _ p
  omega

end Ladder

/-! ## v0+23 · Margin: a verdict decided with margin m survives any change of its inputs below m/2. -/
namespace Margin

/-- L87: a − b ≥ m, each input moves by less than k, 2k ≤ m → the sign of the comparison stands -/
theorem survives (a b da db m k : Int) (hm : a - b ≥ m) (hk : 2 * k ≤ m)
    (ha : -k < da ∧ da < k) (hb : -k < db ∧ db < k) : (a + da) - (b + db) > 0 := by
  obtain ⟨h1, h2⟩ := ha; obtain ⟨h3, h4⟩ := hb; omega

/-- L88: the tie rule: ΔP − floor ≥ m; ΔP and the floor each move by less than m/2 → still LIT -/
theorem tie_survives (dP fl x y m : Int) (hm : dP - fl ≥ m) (hx : 2 * x < m ∧ -(2 * x) < m) (hy : 2 * y < m ∧ -(2 * y) < m) :
    dP + x > fl + y := by
  obtain ⟨h1, h2⟩ := hx; obtain ⟨h3, h4⟩ := hy; omega

/-- L89 (numbers corrected from the records, v0+18 E8 and v0+21): p 3 over p 2, units 1e-7: nper 1000 ΔP 182, floor 82 → slack 100;
nper 8000 ΔP 249, floor 45. ΔP moved +67, which exceeds slack/2 = 50, and the verdict held anyway: sufficient, not necessary -/
theorem concrete : (182 : Int) - 82 = 100 ∧ (67 : Int) * 2 > 100 ∧ (249 : Int) > 45 := by decide

end Margin

/-! ## v0+24 · Regen: only regeneration proves a record's producer exists. A record is (producer?, input, output). -/
namespace Regen

structure Rec where
  producer : Option (Nat → Nat)
  input : Nat
  output : Nat

/-- regeneration: the producer exists and makes the output again -/
def regen (r : Rec) : Bool := match r.producer with
  | none => false
  | some p => p r.input == r.output

/-- file check: the output equals a copy's output -/
def fileCheck (r c : Rec) : Bool := r.output == c.output

/-- L91: no producer → regeneration fails -/
theorem missing (i o : Nat) : regen ⟨none, i, o⟩ = false := rfl

/-- L92: a producer that no longer makes the output → regeneration fails -/
theorem changed (p : Nat → Nat) (i o : Nat) (h : p i ≠ o) : regen ⟨some p, i, o⟩ = false := by
  simp only [regen]; exact beq_eq_false_iff_ne.mpr h

/-- L93: the file check is blind: two producer-less copies pass it and both fail regeneration -/
theorem blind : fileCheck ⟨none, 1, 42⟩ ⟨none, 1, 42⟩ = true ∧ regen ⟨none, 1, 42⟩ = false := by decide

end Regen

/-! ## v0+25 · Pinned: two machines that agree on a shared set of feature levels give equal outputs when pinned to one of them. -/
namespace Pinned

/-- L95: agreement on every input at every level of S → equal outputs at any pinned level in S -/
theorem agree_when_pinned (f g : Nat → Nat → Nat) (S : Nat → Prop) (h : ∀ x, S x → ∀ i, f x i = g x i)
    (L : Nat) (hL : S L) (i : Nat) : f L i = g L i := h L hL i

/-- two model machines: identical below level 4; at level 4 (the AVX-512 one) the second rounds differently -/
def m1 (x i : Nat) : Nat := 10 * i + x
def m2 (x i : Nat) : Nat := if x = 4 then 10 * i + x + 1 else 10 * i + x

/-- L96: pinned to level 3, they agree on every input below 20 -/
theorem at_level_3 : ∀ i < 20, m1 3 i = m2 3 i := by decide

end Pinned

/-! v0+26 · the tie rule's margin splits four ways (L98, L99). The tie rule says LIT when ΔP − (A_a + A_b) > 0. If that slack is at
least m, and each of the three inputs moves by less than m/4, the three moves together stay under 3m/4, so the slack stays above m/4 > 0:
the verdict stands. Units are integers (say 1e-9 of probability), so omega decides it. -/
namespace TieCompose

/-- L98: three inputs, each moved by less than m/4 IN THE HARMFUL DIRECTION (ΔP down, either floor up), cannot use up a margin of m.
The gate's unused-variable linter showed the other three bounds were never used: a move in the helpful direction can be any size. -/
theorem tie_stands (dP a b m e1 e2 e3 : Int) (hm : 0 ≤ m) (h : dP - (a + b) ≥ m)
    (h1 : -m < 4 * e1) (h2 : 4 * e2 < m) (h3 : 4 * e3 < m) :
    (dP + e1) - ((a + e2) + (b + e3)) > 0 := by omega

/-- L98b: the same for the DEAD side (ΔP below −(A_a + A_b) by at least m); here the harmful move of ΔP is upward -/
theorem dead_stands (dP a b m e1 e2 e3 : Int) (hm : 0 ≤ m) (h : -dP - (a + b) ≥ m)
    (h1 : 4 * e1 < m) (h2 : 4 * e2 < m) (h3 : 4 * e3 < m) :
    -(dP + e1) - ((a + e2) + (b + e3)) > 0 := by omega

/-- L98c: and the slack left over is more than m/4 (this one needs no sign on m; the two above need 0 ≤ m, which the two-sided
bounds of the call had implied without saying so: −m < 4e < m forces m > 0) -/
theorem tie_slack_left (dP a b m e1 e2 e3 : Int) (h : dP - (a + b) ≥ m)
    (h1 : -m < 4 * e1) (h2 : 4 * e2 < m) (h3 : 4 * e3 < m) :
    4 * ((dP + e1) - ((a + e2) + (b + e3))) > m := by omega

/-- L98d: the two-sided form the call wrote (|move| < m/4 each) follows from the one-sided one -/
theorem tie_stands_abs (dP a b m e1 e2 e3 : Int) (h : dP - (a + b) ≥ m)
    (h1 : 4 * e1.natAbs < m) (h2 : 4 * e2.natAbs < m) (h3 : 4 * e3.natAbs < m) :
    (dP + e1) - ((a + e2) + (b + e3)) > 0 :=
  tie_stands dP a b m e1 e2 e3 (by omega) h (by omega) (by omega) (by omega)

/-- L99: m/3 each is the edge: three moves of m/3 against margin m (m = 3) leave slack exactly 0, so the rule says TIE, not LIT -/
theorem third_is_edge : (3 : Int) - 1 - 1 - 1 = 0 := by decide

end TieCompose

/-! v0+27 · the convergence-ratio bound (L101, L102). A step error of order p shrinks as e·u^k at step 2^-k, u = 2^-p. Measured from 1× to
8× it moves e(1 − u³); from 8× to 16× it moves e(u³ − u⁴). Their ratio is u³(1 − u)/(1 − u³) = u³/(1 + u + u²). Put u = a/b:
ratio ≤ 1/14 ⟺ 14a³ ≤ b³ + ab² + a²b. Order p ≥ 1 is u ≤ 1/2, i.e. 2a ≤ b. -/
namespace ConvRatio

/-- L101: order ≥ 1 ⇒ ratio ≤ 1/14. Each of the three terms is bounded by its value at b = 2a: 8a³ + 4a³ + 2a³ = 14a³ -/
theorem ratio_le (a b : Nat) (h : 2 * a ≤ b) : 14 * (a * a * a) ≤ b * b * b + a * (b * b) + (a * a) * b := by
  have h1 : (2 * a) * (2 * a) * (2 * a) ≤ b * b * b := Nat.mul_le_mul (Nat.mul_le_mul h h) h
  have h2 : a * ((2 * a) * (2 * a)) ≤ a * (b * b) := Nat.mul_le_mul_left a (Nat.mul_le_mul h h)
  have h3 : (a * a) * (2 * a) ≤ (a * a) * b := Nat.mul_le_mul_left (a * a) h
  have e1 : (2 * a) * (2 * a) * (2 * a) = 8 * (a * a * a) := by simp only [Nat.mul_assoc, Nat.mul_left_comm a 2]; omega
  have e2 : a * ((2 * a) * (2 * a)) = 4 * (a * a * a) := by simp only [Nat.mul_assoc, Nat.mul_left_comm a 2]; omega
  have e3 : (a * a) * (2 * a) = 2 * (a * a * a) := by simp only [Nat.mul_assoc, Nat.mul_left_comm a 2]
  omega

/-- L101b: equality at exactly first order (b = 2a): the bound 1/14 is reached, not beaten -/
theorem ratio_eq (a : Nat) : 14 * (a * a * a) = (2 * a) * (2 * a) * (2 * a) + a * ((2 * a) * (2 * a)) + (a * a) * (2 * a) := by
  have e1 : (2 * a) * (2 * a) * (2 * a) = 8 * (a * a * a) := by simp only [Nat.mul_assoc, Nat.mul_left_comm a 2]; omega
  have e2 : a * ((2 * a) * (2 * a)) = 4 * (a * a * a) := by simp only [Nat.mul_assoc, Nat.mul_left_comm a 2]; omega
  have e3 : (a * a) * (2 * a) = 2 * (a * a * a) := by simp only [Nat.mul_assoc, Nat.mul_left_comm a 2]
  omega

/-- L102: on a grid (b ≤ 12), raising u = a/b to (a+1)/b strictly raises the ratio: a lower order always reads as a larger ratio -/
theorem ratio_mono : ∀ b < 13, ∀ a < b, a + 1 ≤ b →
    a * a * a * (b * b * b + (a + 1) * (b * b) + (a + 1) * (a + 1) * b)
      < (a + 1) * (a + 1) * (a + 1) * (b * b * b + a * (b * b) + a * a * b) := by decide

end ConvRatio

/-! v0+28 · the tournament (L104, L105). A pick made by a chain of matches: the holder meets each challenger in turn, and a win
replaces the holder. Which matches get played depends on earlier results, so "every match stands" needs an induction: if every match the
ORIGINAL run played has the same result in the perturbed run, the perturbed run plays the same matches (played_same) and picks the
same winner (pick_stands). In the tie rule, "a match stands" is L98 applied to that match. -/
namespace Tournament
def step (w : Nat → Nat → Bool) (h c : Nat) : Nat := if w h c then c else h
def pick (w : Nat → Nat → Bool) : Nat → List Nat → Nat
  | h, [] => h
  | h, c :: cs => pick w (step w h c) cs
def played (w : Nat → Nat → Bool) : Nat → List Nat → List (Nat × Nat)
  | _, [] => []
  | h, c :: cs => (h, c) :: played w (step w h c) cs
theorem played_same (w w' : Nat → Nat → Bool) : ∀ (cs : List Nat) (h : Nat),
    (∀ p ∈ played w h cs, w' p.1 p.2 = w p.1 p.2) → played w' h cs = played w h cs := by
  intro cs; induction cs with
  | nil => intro h _; rfl
  | cons c cs ih =>
    intro h hs
    have hc : w' h c = w h c := hs (h, c) (by simp [played])
    have hst : step w' h c = step w h c := by simp [step, hc]
    have rest : ∀ p ∈ played w (step w h c) cs, w' p.1 p.2 = w p.1 p.2 := fun p hp => hs p (by simp [played, hp])
    simp only [played, hst, ih _ rest]
theorem pick_stands (w w' : Nat → Nat → Bool) : ∀ (cs : List Nat) (h : Nat),
    (∀ p ∈ played w h cs, w' p.1 p.2 = w p.1 p.2) → pick w' h cs = pick w h cs := by
  intro cs; induction cs with
  | nil => intro h _; rfl
  | cons c cs ih =>
    intro h hs
    have hc : w' h c = w h c := hs (h, c) (by simp [played])
    have hst : step w' h c = step w h c := by simp [step, hc]
    have rest : ∀ p ∈ played w (step w h c) cs, w' p.1 p.2 = w p.1 p.2 := fun p hp => hs p (by simp [played, hp])
    simp only [pick, hst, ih _ rest]

/-- W2 itself: candidates 0..3 are p 1.5, 2, 3, 4. Results at REFINE 1: 2 beats 1.5, 3 beats 2, 4 does not beat 3. The pick is 2 (p 3),
and the matches played are exactly (0,1), (1,2), (2,3) -/
def w2 (h c : Nat) : Bool := (h == 0 && c == 1) || (h == 1 && c == 2)
theorem w2_pick : pick w2 0 [1, 2, 3] = 2 := by decide
theorem w2_played : played w2 0 [1, 2, 3] = [(0, 1), (1, 2), (2, 3)] := by decide
end Tournament

/-! v0+29 · a reversing path can still converge (L107, L108). If every move satisfies |x(j+1) − x(j)| · 2^j ≤ C (moves shrink at least
geometrically, any signs), then every later point stays within 2C/2^k of x(k): an interval that halves each step. Nothing here needs the
path to go one way. The step: |x(k+m) − x(k)| · 2^(k+m) + 2C ≤ 2C · 2^m, by induction on m with the triangle inequality. -/
namespace ShrinkPath
/-- the triangle inequality in the form used below -/
theorem tri (a b c : Int) : (a - c).natAbs ≤ (a - b).natAbs + (b - c).natAbs := by omega

/-- the key step: after m more moves, |x(k+m) − x(k)| · 2^(k+m) ≤ 2C·(2^m − 1) -/
theorem partial_bound (x : Nat → Int) (C : Nat) (h : ∀ j, (x (j + 1) - x j).natAbs * 2 ^ j ≤ C) (k : Nat) :
    ∀ m, (x (k + m) - x k).natAbs * 2 ^ (k + m) + 2 * C ≤ 2 * C * 2 ^ m := by
  intro m; induction m with
  | zero => simp
  | succ m ih =>
    have hd := h (k + m)
    have ht := tri (x (k + m + 1)) (x (k + m)) (x k)
    have e1 : 2 ^ (k + m + 1) = 2 * 2 ^ (k + m) := by rw [Nat.pow_succ, Nat.mul_comm]
    have e2 : 2 ^ (m + 1) = 2 * 2 ^ m := by rw [Nat.pow_succ, Nat.mul_comm]
    rw [← Nat.add_assoc, e1, e2]
    have hm := Nat.mul_le_mul_right (2 * 2 ^ (k + m)) ht
    rw [Nat.add_mul] at hm
    generalize (x (k + m + 1) - x k).natAbs = A at hm ⊢
    generalize (x (k + m + 1) - x (k + m)).natAbs = B at hm hd
    generalize (x (k + m) - x k).natAbs = D at hm ih
    generalize 2 ^ (k + m) = Q at hm hd ih
    generalize 2 ^ m = M at ih ⊢
    have : A * (2 * Q) = 2 * (A * Q) := by rw [Nat.mul_left_comm]
    have : B * (2 * Q) = 2 * (B * Q) := by rw [Nat.mul_left_comm]
    have : D * (2 * Q) = 2 * (D * Q) := by rw [Nat.mul_left_comm]
    have : 2 * C * (2 * M) = 2 * (2 * C * M) := by rw [Nat.mul_left_comm]
    omega

/-- L107: every later point stays inside the shrinking interval: |x(n) − x(k)| · 2^k ≤ 2C for all n ≥ k -/
theorem stays_inside (x : Nat → Int) (C : Nat) (h : ∀ j, (x (j + 1) - x j).natAbs * 2 ^ j ≤ C) (k n : Nat) (hkn : k ≤ n) :
    (x n - x k).natAbs * 2 ^ k ≤ 2 * C := by
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le hkn
  have hp := partial_bound x C h k m
  rw [Nat.pow_add] at hp
  have hpos : 0 < 2 ^ m := Nat.two_pow_pos m
  have : (x (k + m) - x k).natAbs * 2 ^ k * 2 ^ m ≤ 2 * C * 2 ^ m := by rw [Nat.mul_assoc]; omega
  exact Nat.le_of_mul_le_mul_right this hpos

/-- L108: a path that reverses at EVERY step (+256, −128, +64, −32, …) has C = 256 and stays inside 2C/2^k = 512/2^k for every k ≤ n ≤ 8 -/
def alt : Nat → Int := fun j => [0, 256, 128, 192, 160, 176, 168, 172, 170].getD j 170
theorem alt_moves : ∀ j < 8, (alt (j + 1) - alt j).natAbs * 2 ^ j ≤ 256 := by decide
theorem alt_inside : ∀ k < 9, ∀ n < 9, k ≤ n → (alt n - alt k).natAbs * 2 ^ k ≤ 512 := by decide
end ShrinkPath

/-! v0+30 · rounding has no convergence order (L110, L111). Rounding to a grid of 2m units is a step function: two points one unit
apart, on either side of a half-grid edge, round a whole grid step apart. However small one unit is relative to the grid (1/(2m)), the jump
stays 2m. So a quantity that converges can stop converging once rounded; v0+29 saw exactly this with round(vertex, 3). -/
namespace RoundJump
/-- round to a grid of 2m units: ⌊(x + m)/(2m)⌋ · 2m (round half up) -/
def rnd (m x : Nat) : Nat := (x + m) / (2 * m) * (2 * m)
theorem below (m k : Nat) (hm : 0 < m) : rnd m (2 * m * k + m - 1) = 2 * m * k := by
  unfold rnd
  have h : 2 * m * k + m - 1 + m = 2 * m * k + (2 * m - 1) := by omega
  rw [h, Nat.mul_add_div (by omega), Nat.div_eq_of_lt (by omega), Nat.add_zero, Nat.mul_comm]
theorem above (m k : Nat) (hm : 0 < m) : rnd m (2 * m * k + m) = 2 * m * (k + 1) := by
  unfold rnd
  have h : 2 * m * k + m + m = 2 * m * (k + 1) := by rw [Nat.mul_succ]; omega
  rw [h, Nat.mul_div_cancel_left _ (by omega), Nat.mul_comm]
/-- L110: one unit apart (1/(2m) of the grid), a whole grid step apart after rounding -/
theorem jump (m k : Nat) (hm : 0 < m) :
    (2 * m * k + m) - (2 * m * k + m - 1) = 1 ∧ rnd m (2 * m * k + m) - rnd m (2 * m * k + m - 1) = 2 * m := by
  refine ⟨by omega, ?_⟩; rw [above m k hm, below m k hm, Nat.mul_succ]; omega
/-- L111: for every N ≥ 1 there are two points 1/(2N) of a grid step apart whose roundings differ by a full grid step -/
theorem no_order (N : Nat) (hN : 0 < N) : ∃ x y, y - x = 1 ∧ x < y ∧ rnd N y - rnd N x = 2 * N :=
  ⟨2 * N * 0 + N - 1, 2 * N * 0 + N, by omega, by omega, (jump N 0 hN).2⟩
end RoundJump

/-- the v0+29 case: grid 1e-3 in units of 1e-4 (m = 5): 13.0885 rounds to 13.089, 13.0884 to 13.088 -/
theorem vertex_case : RoundJump.rnd 5 130885 = 130890 ∧ RoundJump.rnd 5 130884 = 130880 := by decide

/-! v0+31 · the three-point vertex is linear in the data (L113, L114). Its sensitivity is 1/|D|: a flat peak (small |D|) magnifies every
data change, which is why v0+30 fitted 21 points across ±0.05 (large effective D) instead of comparing neighbours. -/
namespace Vertex3
/-! three points at −h, 0, +h with values a, b, c. N = a − c, D = a − 2b + c (the curvature, negative at a peak).
The vertex x* satisfies 2·x*·D = h·N. Work in X = 2x*/h (half-spacing units): X·D = N, all integers. -/
/-- L113: with D unchanged and a, c each moved by at most δ, the vertex moves by |ΔX·D| ≤ 2δ, so |Δx*| ≤ h·δ/|D| -/
theorem moves_le (a c a' c' D X X' δ : Int) (hX : X * D = a - c) (hX' : X' * D = a' - c')
    (ha : (a' - a).natAbs ≤ δ.natAbs) (hc : (c' - c).natAbs ≤ δ.natAbs) :
    ((X' - X) * D).natAbs ≤ 2 * δ.natAbs := by
  have e : (X' - X) * D = (a' - c') - (a - c) := by rw [Int.sub_mul, hX, hX']
  rw [e]; omega
/-- L114: the bound is reached: a peak (0, 1, 0) with a and c moved by +1 and −1 keeps D = −2 and moves X from 0 to −1: |ΔX·D| = 2 = 2δ -/
theorem reached : (0 : Int) * (0 - 2 * 1 + 0) = 0 - 0 ∧ (-1 : Int) * (1 - 2 * 1 + (-1)) = 1 - (-1) ∧ (((-1 : Int) - 0) * (-2)).natAbs = 2 * 1 := by decide
/-- L113b: the same bound with the curvature divided out: |ΔX|·|D| ≤ 2δ, so the vertex moves at most 2δ/|D| half-spacings -/
theorem moves_le_div (a c a' c' D X X' δ : Int) (hX : X * D = a - c) (hX' : X' * D = a' - c')
    (ha : (a' - a).natAbs ≤ δ.natAbs) (hc : (c' - c).natAbs ≤ δ.natAbs) :
    (X' - X).natAbs * D.natAbs ≤ 2 * δ.natAbs := by
  rw [← Int.natAbs_mul]; exact moves_le a c a' c' D X X' δ hX hX' ha hc
end Vertex3

/-! v0+32 · round-off that always leans one way adds up linearly (L116, L117). Each step adds an error in [0, ε]; after N steps the
total is in [0, N·ε], and it reaches N·ε when every step leans the full amount. v0+31 measured exactly this growth (the double −
long-double gap doubled each time the step count doubled). Errors of random sign can cancel; one-way errors cannot. -/
namespace OneWay
/-- L116: N errors, each between 0 and ε (Nat: ≥ 0 by type), sum to at most N·ε -/
theorem sum_le (ε : Nat) : ∀ l : List Nat, (∀ x ∈ l, x ≤ ε) → l.sum ≤ l.length * ε
  | [], _ => by simp
  | x :: xs, h => by
    have hx : x ≤ ε := h x (by simp)
    have ih := sum_le ε xs (fun y hy => h y (by simp [hy]))
    simp only [List.sum_cons, List.length_cons, Nat.succ_mul]; omega
/-- L117: and N copies of ε sum to exactly N·ε: one-direction round-off reaches the linear bound -/
theorem reached (ε : Nat) : ∀ N, (List.replicate N ε).sum = N * ε
  | 0 => by simp
  | N + 1 => by rw [List.replicate_succ, List.sum_cons, reached ε N, Nat.succ_mul]; omega
/-- for contrast: errors of alternating sign (+ε, −ε, …) never total more than ε in size: 8 steps of ±3 -/
theorem alternating : ([3, -3, 3, -3, 3, -3, 3, -3] : List Int).sum = 0 ∧ ([3, -3, 3, -3, 3, -3, 3] : List Int).sum = 3 := by decide
end OneWay

/-! v0+33 · the best step size (L119, L120). Step error a/N² falls, one-way round-off b·N rises; the total T(N) = a/N² + b·N is
smallest at N₀ with 2a/N₀³ = b, where the step error is HALF the round-off, not equal to it. Cross-multiplied by 2N²N₀², T(N) ≥ T(N₀) is
b·N₀²·(N − N₀)²·(2N + N₀) ≥ 0. Past N₀, refining makes the answer worse. -/
namespace BestStep
theorem ident (x y : Int) :
    (x * x * x + x * x * x) + y * y * y - (y * (x * x) + y * (x * x) + y * (x * x)) = (x - y) * (x - y) * ((x + x) + y) := by
  simp only [Int.mul_sub, Int.mul_add, Int.mul_comm, Int.mul_left_comm]; omega
theorem sq_nonneg' (z : Int) : 0 ≤ z * z := by
  rcases Int.le_total 0 z with h | h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h
theorem gap_nonneg (b N N0 : Int) (hb : 0 ≤ b) (hN : 0 ≤ N) (h0 : 0 ≤ N0) :
    0 ≤ b * ((N * N * N + N * N * N) + N0 * N0 * N0 - (N0 * (N * N) + N0 * (N * N) + N0 * (N * N))) := by
  rw [ident]; exact Int.mul_nonneg hb (Int.mul_nonneg (sq_nonneg' _) (by omega))
/-- T(N) ≥ T(N₀), cross-multiplied: with 2a = b·N₀³, N₀²·(2a + 2b·N³) ≥ N²·(2a + 2b·N₀³) -/
theorem best (a b N N0 : Int) (hb : 0 ≤ b) (hN : 0 ≤ N) (h0 : 0 ≤ N0) (hbal : a + a = b * (N0 * N0 * N0)) :
    N * N * ((a + a) + (b * (N0 * N0 * N0) + b * (N0 * N0 * N0))) ≤ N0 * N0 * ((a + a) + (b * (N * N * N) + b * (N * N * N))) := by
  have g := Int.mul_nonneg (sq_nonneg' N0) (gap_nonneg b N N0 hb hN h0)
  rw [hbal]
  simp only [Int.mul_sub, Int.mul_add, Int.mul_comm, Int.mul_left_comm] at g ⊢; omega
/-- L120: the grid case a = 32, b = 1 (N₀ = 4): N²·T(N) = 32 + N³ ≥ 6N² = N²·T(4), equality only at N = 4 -/
theorem grid : ∀ N < 100, 6 * (N * N) ≤ 32 + N * N * N := by decide
theorem grid_unique : ∀ N < 100, 6 * (N * N) = 32 + N * N * N → N = 4 := by decide
end BestStep

/-! v0+34 · stepping error and drift add (L122, L123). A verdict whose true value clears its bar by s holds if the stepping error e₁
and the drift e₂ TOGETHER stay under s: |e₁| + |e₂| < s. The sum is what counts, not each one alone, and not their signed sum. -/
namespace TwoErrors
/-- L122: |e₁| + |e₂| < s, v₀ − bar ≥ s ⇒ (v₀ + e₁ + e₂) − bar > 0 -/
theorem holds (v0 bar s e1 e2 : Int) (hs : v0 - bar ≥ s) (h : e1.natAbs + e2.natAbs < s) : v0 + e1 + e2 - bar > 0 := by omega
/-- L122b: the same for a verdict below its bar (bar − v₀ ≥ s) -/
theorem holds_below (v0 bar s e1 e2 : Int) (hs : bar - v0 ≥ s) (h : e1.natAbs + e2.natAbs < s) : bar - (v0 + e1 + e2) > 0 := by omega
/-- L123: tight: s = 10, e₁ = −4, e₂ = −6 (sum of sizes exactly s) lands exactly on the bar -/
theorem tight : (10 : Int) + (-4) + (-6) - 0 = 0 ∧ (-4 : Int).natAbs + (-6 : Int).natAbs = 10 := by decide
end TwoErrors

/-! v0+35 · a calibration factor that covers each measured drift covers their maximum (L125, L126). The screen picks k so that
dᵢ ≤ k·bᵢ for every measured pair; then the largest drift is covered by k times the largest bound. Covering an AVERAGE says nothing
about any one case. -/
namespace CoverMax
def maxD : List (Nat × Nat) → Nat | [] => 0 | p :: ps => max p.1 (maxD ps)
def maxB : List (Nat × Nat) → Nat | [] => 0 | p :: ps => max p.2 (maxB ps)
/-- L125: dᵢ ≤ k·bᵢ for every pair ⇒ max d ≤ k · max b -/
theorem covers_max (k : Nat) : ∀ l : List (Nat × Nat), (∀ p ∈ l, p.1 ≤ k * p.2) → maxD l ≤ k * maxB l
  | [], _ => by simp [maxD]
  | p :: ps, h => by
    have hp : p.1 ≤ k * p.2 := h p (by simp)
    have ih := covers_max k ps (fun q hq => h q (by simp [hq]))
    have e1 : k * p.2 ≤ k * maxB (p :: ps) := Nat.mul_le_mul_left k (by simp only [maxB]; exact Nat.le_max_left _ _)
    have e2 : k * maxB ps ≤ k * maxB (p :: ps) := Nat.mul_le_mul_left k (by simp only [maxB]; exact Nat.le_max_right _ _)
    simp only [maxD]; omega
/-- L126: the largest drift belongs to some pair in the list (so it was itself one of the covered cases) -/
theorem max_attained : ∀ l : List (Nat × Nat), l ≠ [] → ∃ p ∈ l, p.1 = maxD l
  | [], h => absurd rfl h
  | p :: [], _ => ⟨p, by simp, by simp [maxD]⟩
  | p :: q :: qs, _ => by
    obtain ⟨r, hr, he⟩ := max_attained (q :: qs) (by simp)
    by_cases hc : p.1 ≥ maxD (q :: qs)
    · exact ⟨p, by simp, by simp only [maxD] at *; omega⟩
    · exact ⟨r, by simp [hr], by simp only [maxD] at *; omega⟩
end CoverMax

/-! v0+36 · when "the change is under 1% of the bar" is safe (L128, L129). A clearance of the form |c| < bar/100 keeps a verdict on its
side of the bar only if the verdict already had slack ≥ bar/100. Scaled by 100 so everything stays in ℤ. -/
namespace SameSide
/-- L128: above the bar with slack ≥ 1% of it; a change that moves TOWARD the bar by less than 1% of it stays above.
(Only the downward size is needed: the first draft also assumed 100·c < bar, and the linter found it unused. A change away from the
bar can't flip anything.) -/
theorem stays_above (v bar c : Int) (hs : 100 * (v - bar) ≥ bar) (hc : -bar < 100 * c) : v + c > bar := by omega
/-- L129: under the bar (the zero checks), slack ≥ 1% of it; a change that moves UP by less than 1% of it stays under -/
theorem stays_below (v bar c : Int) (hs : 100 * (bar - v) ≥ bar) (hc : 100 * c < bar) : v + c < bar := by omega
/-- the slack condition is tight: slack exactly 1% of the bar, a change just under 1% of it, still lands on the bar's side -/
theorem tight : (100 * ((1010 : Int) - 1000) ≥ 1000) ∧ (100 * (-9 : Int) > -1000) ∧ ((1010 : Int) + -9 > 1000) := by decide
end SameSide

/-! v0+37 · the variant-verdict rule (L131, L132). A verdict is recorded with slack s (distance to the bar on its recorded side). A
variant run keeps the recorded side with slack s' ≥ s. Then any later change toward the bar smaller than s keeps the VARIANT on the
recorded side too: the original guarantee carries over. Holding under ONE variant says nothing about another (KnownBad38). -/
namespace VariantVerdict
/-- L131: recorded above the bar with slack s; the variant sits at least s above; a change toward the bar under s keeps it above -/
theorem carries_above (bar s v' c : Int) (hv : v' - bar ≥ s) (hc : -s < c) : v' + c > bar := by omega
/-- L132: recorded under the bar (zero checks, and failed calls like v0+21b S3); the variant at least s under; stays under -/
theorem carries_below (bar s v' c : Int) (hv : bar - v' ≥ s) (hc : c < s) : v' + c < bar := by omega
/-- the general form: whatever the variant's own slack s', it is safe under changes smaller than min(s, s'); s' ≥ s is what makes min = s -/
theorem safe_under_min (bar s s' v' c : Int) (hv : v' - bar ≥ s') (hc : -(min s s') < c) : v' + c > bar := by omega
end VariantVerdict

/-! v0+38 · two error laws in one bound (L134, L135). Round-off has a step part (about ε per step, N steps) and a leap part (about ε·‖A‖
for one long evolution). If one factor k covers each part on its own, it covers their sum against the two-term bound k·(N + A). And the
two-term bound never undercuts either one-term bound, so adding the term can only un-flag, never hide, a covered case. A bound on steps
alone says nothing about a long leap (KnownBad39). Units: multiples of ε, in ℕ. -/
namespace TwoLaws
/-- L134: each part covered ⇒ the sum is covered by the two-term bound -/
theorem covers_sum (k N A d₁ d₂ : Nat) (h₁ : d₁ ≤ k * N) (h₂ : d₂ ≤ k * A) : d₁ + d₂ ≤ k * (N + A) := by
  rw [Nat.mul_add]; omega
/-- L135: the two-term bound dominates each one-term bound -/
theorem dominates (k N A : Nat) : k * N ≤ k * (N + A) ∧ k * A ≤ k * (N + A) :=
  ⟨Nat.mul_le_mul_left k (Nat.le_add_right N A), Nat.mul_le_mul_left k (Nat.le_add_left A N)⟩
/-- and the leap part alone can dwarf the step part: one leap of size A ≫ N needs the A term -/
theorem leap_needs_its_term : ¬ (500 ≤ 10 * 1) ∧ 500 ≤ 10 * (1 + 1000) := by decide
end TwoLaws

/-! v0+39 · conditioning composes (L137, L138). An answer read from computed data P moves at most κ times as much as P does. So a bound
e on P's error becomes κ·e on the answer, and two readings in a row multiply: κ₁·κ₂·e. A small error in P says nothing about an answer
with a large κ (KnownBad40). Units: multiples of a smallest step, in ℕ. -/
namespace Conditioning
/-- L137: |ΔP| ≤ e and |Δop| ≤ κ·|ΔP| ⇒ |Δop| ≤ κ·e -/
theorem bound_through (κ e dP dOp : Nat) (hP : dP ≤ e) (hOp : dOp ≤ κ * dP) : dOp ≤ κ * e :=
  Nat.le_trans hOp (Nat.mul_le_mul_left κ hP)
/-- L138: two readings compose: κ₁ then κ₂ gives κ₂·κ₁·e -/
theorem compose (κ₁ κ₂ e dP d₁ d₂ : Nat) (hP : dP ≤ e) (h₁ : d₁ ≤ κ₁ * dP) (h₂ : d₂ ≤ κ₂ * d₁) : d₂ ≤ κ₂ * (κ₁ * e) :=
  Nat.le_trans h₂ (Nat.mul_le_mul_left κ₂ (bound_through κ₁ e dP d₁ hP h₁))
/-- and a reading with κ = 1 changes nothing: the bound on P is the bound on the answer -/
theorem kappa_one (e dP dOp : Nat) (hP : dP ≤ e) (hOp : dOp ≤ 1 * dP) : dOp ≤ e := by omega
end Conditioning

/-! v0+40 · a threshold reading is safe when its distance to the threshold exceeds the nudge (L140, L141). A reading that jumps
(a window start, a rounding, a pass/fail) has no slope to bound; what bounds it is how far the input sits from the jump. If that
distance is larger than any nudge, the reading can't change. A reading that didn't move under a small nudge says nothing about a
bigger one (KnownBad41). In ℤ. -/
namespace Jump
/-- L140: r(x) = [x ≥ t]. With d the distance from x to t, a change toward the threshold smaller than d keeps the reading -/
theorem ge_above (x t c d : Int) (hd : d = x - t) (hc : -d < c) : x + c ≥ t := by omega
theorem ge_below (x t c d : Int) (hd : d = t - x) (hc : c < d) : ¬ (x + c ≥ t) := by omega
/-- L141: the strict reading r(x) = [x > t], same guarantee (the first draft concluded a tautology; the linter caught it) -/
theorem gt_above (x t c d : Int) (hd : d = x - t) (hc : -d < c) : x + c > t := by omega
theorem gt_below (x t c d : Int) (hd : d = t - x) (hc : c < d) : ¬ (x + c > t) := by omega
/-- the bound is tight: a change exactly the distance lands on the threshold, and [x ≥ t] flips there -/
theorem tight : ¬ ((10 : Int) ≥ 12) ∧ ((10 : Int) + 2 ≥ 12) := by decide
end Jump

/-! v0+41 · biased errors add linearly (L143, L144). If every one of N step errors is at least e in the same direction, their sum is
at least N·e: no cancellation is available. The matching upper bound holds for any signs: each at most e in size gives a sum at
most N·e. So N·e is both the ceiling for any errors and the floor for biased ones, and a √N bound can only describe errors whose signs
cancel (KnownBad42). Errors here are natural numbers (one sign) for the floor, integers for the ceiling. -/
namespace Biased
/-- L143: each error ≥ e ⇒ the sum ≥ N·e (N = the list's length) -/
theorem sum_ge : ∀ (l : List Nat) (e : Nat), (∀ x ∈ l, e ≤ x) → l.length * e ≤ l.sum
  | [], _, _ => by simp
  | x :: xs, e, h => by
    have hx : e ≤ x := h x (by simp)
    have ih := sum_ge xs e (fun y hy => h y (by simp [hy]))
    simp only [List.length_cons, List.sum_cons, Nat.succ_mul]; omega
/-- L144: each error ≤ e in size ⇒ |sum| ≤ N·e, for any signs (stated on the natural-number sizes) -/
theorem sum_le : ∀ (l : List Nat) (e : Nat), (∀ x ∈ l, x ≤ e) → l.sum ≤ l.length * e
  | [], _, _ => by simp
  | x :: xs, e, h => by
    have hx : x ≤ e := h x (by simp)
    have ih := sum_le xs e (fun y hy => h y (by simp [hy]))
    simp only [List.length_cons, List.sum_cons, Nat.succ_mul]; omega
/-- so for biased errors of exactly e, the sum is exactly N·e: both bounds meet -/
theorem exact (l : List Nat) (e : Nat) (h : ∀ x ∈ l, x = e) : l.sum = l.length * e :=
  Nat.le_antisymm (sum_le l e (fun x hx => Nat.le_of_eq (h x hx))) (sum_ge l e (fun x hx => Nat.le_of_eq (h x hx).symm))
end Biased

/-! v0+42 · an eigenvector tilts by at most the coupling over the gap (L146, L147). For [[λ₁, η], [η, λ₂]] with gap g = λ₁ − λ₂ > 0,
an eigenvector (1, t) satisfies η·t² + g·t = η (from the two rows: λ₁ + η t = λ and η + λ₂ t = λ t). With t = T/S, T, S ≥ 0, that is
η·T² + g·T·S = η·S², and then g·T ≤ η·S: the tilt t is at most η/g. So the eigenvector's error is the coupling DIVIDED BY THE GAP:
a small gap amplifies it, and a zero gap leaves it unbounded with no coupling at all (KnownBad43). In ℕ. -/
namespace Tilt
/-- L146: η·T² + g·T·S = η·S², S > 0 ⇒ g·T ≤ η·S (tilt T/S ≤ η/g) -/
theorem tilt_le (η g T S : Nat) (hS : 0 < S) (h : η * T * T + g * T * S = η * S * S) : g * T ≤ η * S := by
  have h1 : g * T * S ≤ η * S * S := h ▸ Nat.le_add_left (g * T * S) (η * T * T)
  exact Nat.le_of_mul_le_mul_right h1 hS
/-- L147: a worked instance, η 4, g 6, tilt 1/2: the equation holds and 1/2 ≤ η/g = 2/3 -/
theorem instance_4_6 : 4 * 1 * 1 + 6 * 1 * 2 = 4 * 2 * 2 ∧ 6 * 1 ≤ 4 * 2 := by decide
end Tilt

/-! v0+43 · the gap cancels in the propagator (L149, L150). A near pair with coupling η and gap g: the eigenvector tilts by at most
η/g (Tilt.tilt_le: g·T ≤ η·S, tilt T/S), and the two levels' phases over one step split by at most g·Δt (P ≤ g·D, split P, step D).
The propagator's error from the tilt is tilt × split, and the product is bounded by η·S·D, with NO g left: a small gap makes the arrow
tip more but the two phases differ less, by exactly the same factor. In ℕ. -/
namespace Cancel
/-- L149: g·T ≤ η·S and P ≤ g·D ⇒ T·P ≤ η·S·D -/
theorem tilt_times_split (η g T S P D : Nat) (h1 : g * T ≤ η * S) (h2 : P ≤ g * D) : T * P ≤ η * S * D :=
  calc T * P ≤ T * (g * D) := Nat.mul_le_mul_left T h2
    _ = g * T * D := by rw [← Nat.mul_assoc, Nat.mul_comm T g]
    _ ≤ η * S * D := Nat.mul_le_mul_right D h1
/-- L150: a tiny gap (g 1: tilt 3, split 1) and a big one (g 50: tilt 0, split 50) both land under the same η·S·D = 3·1·1 -/
theorem small_and_big_gap : (1 * 3 ≤ 3 * 1 ∧ 1 ≤ 1 * 1 ∧ 3 * 1 ≤ 3 * 1 * 1) ∧ (50 * 0 ≤ 3 * 1 ∧ 50 ≤ 50 * 1 ∧ 0 * 50 ≤ 3 * 1 * 1) := by decide
end Cancel

/-! v0+44 · a charge cut to 32 bits undercharges (L152, L153). A step budget charged `len as u32` for work of size n pays n mod 2³².
Past 2³² that is strictly less than the work done, and at n = 2³² + 3 the shortfall is exactly 2³². In ℕ. -/
namespace Fuel
/-- L152: n ≥ 2³² ⇒ n mod 2³² < n: the cut charge is strictly less than the work -/
theorem cut_undercharges (n : Nat) (h : 2^32 ≤ n) : n % 2^32 < n :=
  Nat.lt_of_lt_of_le (Nat.mod_lt n (by decide)) h
/-- L153: at 2³² + 3 the charge is 3 and the shortfall is exactly 2³² -/
theorem shortfall_at_wrap : (2^32 + 3) % 2^32 = 3 ∧ (2^32 + 3) - (2^32 + 3) % 2^32 = 2^32 := by decide
end Fuel

/-! v0+45 · the flip used by the gate's planted faults is an exact negation (L155, L156). For natural numbers, `a ≤ b` and `b < a`
(written `a > b`) are opposites at EVERY input, so a flipped comparison changes its own answer everywhere. Whether the SCRIPT's printed
answer changes is another matter: a changed comparison can be masked downstream, which is what a SILENT mutant is. In ℕ. -/
namespace Flip
/-- L155: decide (a ≤ b) = !decide (b < a), for every a, b -/
theorem flip_exact (a b : Nat) : decide (a ≤ b) = !decide (b < a) := by
  by_cases h : a ≤ b
  · simp [h, Nat.not_lt.mpr h]
  · simp [h, Nat.lt_of_not_le h]
/-- L156: so the flipped comparison differs from the original at every input -/
theorem flip_differs (a b : Nat) : decide (a ≤ b) ≠ decide (b < a) := by
  rw [flip_exact]; cases decide (b < a) <;> simp
/-- L156 instance: at (0, 0) the original says true and the flip says false -/
theorem at_zero : decide (0 ≤ 0) = true ∧ decide (0 < 0) = false := by decide
end Flip

/-! v0+46 · propagation: a count can't see a swap (L158, L159). A gate line that prints only HOW MANY of n cases were chosen maps the chosen
set and its complement to the same number whenever exactly half are chosen. `ones l` counts the chosen cases; `l.map not` is the swap.
This is why v0+45's flipped jump_sim selection reached the output unchanged: 6 of 12 either way. In ℕ, over lists of booleans. -/
namespace Count
def ones : List Bool → Nat
  | [] => 0
  | b :: l => (if b then 1 else 0) + ones l
/-- L158: ones in the swapped list + ones in the list = its length -/
theorem swap_plus (l : List Bool) : ones (l.map not) + ones l = l.length := by
  induction l with
  | nil => rfl
  | cons b l ih => cases b <;> simp [ones, List.length] at * <;> omega
/-- L159: exactly half chosen ⇒ the swap keeps the count -/
theorem half_hides_swap (l : List Bool) (h : 2 * ones l = l.length) : ones (l.map not) = ones l := by
  have := swap_plus l; omega
/-- L159: yet for a nonempty list the swapped list is a different list: the input changed -/
theorem swap_differs (b : Bool) (l : List Bool) : (b :: l).map not ≠ b :: l := by
  cases b <;> simp
/-- L159 instance: jump_sim's 12 law cases, six reached; the swap reaches the other six and the count is 6 both times -/
theorem jump_sim_six : ones ([true,true,true,true,true,true,false,false,false,false,false,false].map not) = 6
    ∧ ones [true,true,true,true,true,true,false,false,false,false,false,false] = 6 := by decide
end Count

/-! v0+47 · the converse (L161, L162): the swap keeps the count ONLY if exactly half are chosen, for every length. With L159 this is an iff,
so a count is blind to the swap exactly on the balanced lists, and on no other. In ℕ, over lists of booleans. -/
namespace Count
/-- L161: swap keeps the count ⇒ exactly half chosen -/
theorem keeps_only_if_half (l : List Bool) (h : ones (l.map not) = ones l) : 2 * ones l = l.length := by
  have := swap_plus l; omega
/-- L161: so it is an iff -/
theorem keeps_iff_half (l : List Bool) : ones (l.map not) = ones l ↔ 2 * ones l = l.length :=
  ⟨keeps_only_if_half l, half_hides_swap l⟩
/-- L162: on an odd-length list the swap always changes the count -/
theorem odd_always_moves (l : List Bool) (h : l.length % 2 = 1) : ones (l.map not) ≠ ones l := by
  intro e; have := keeps_only_if_half l e; omega
end Count

/-! v0+48 · the exit flip, `sys.exit(E)` → `sys.exit(int(not E))` (L164–L166). Two models.
(1) The rec's model: status 0 when E is 0 or None, else 1. There the flip always changes the status.
(2) Python's own rule, measured with real processes before writing this: None → 0; an int n (bools included) → n mod 256; anything else
(a str, a float, a list) → printed, status 1, however falsy. There the flip is a no-op EXACTLY for nonzero ints ≡ 0 mod 256 and for falsy
non-ints ("", 0.0, []). Every exit in the 16 gate scripts is the int 0 or 1, where it always changes the status. -/
namespace ExitFlip
/-- an exit argument: None, an int, or anything else, which carries only its truthiness -/
inductive Arg where
  | none
  | int (n : Int)
  | other (truthy : Bool)
deriving DecidableEq
def truthy : Arg → Bool
  | .none => false
  | .int n => n != 0
  | .other t => t
/-- the planted change: int(not E) -/
def flip (a : Arg) : Arg := .int (if truthy a then 0 else 1)
/-- (1) the rec's model -/
def statusRec (a : Arg) : Nat := if truthy a then 1 else 0
/-- (2) Python's rule -/
def status : Arg → Nat
  | .none => 0
  | .int n => (n % 256).toNat
  | .other _ => 1
/-- L164: in the rec's model the flip always changes the status -/
theorem rec_flip_moves (a : Arg) : statusRec (flip a) ≠ statusRec a := by
  cases a with
  | none => decide
  | int n => by_cases h : n = 0 <;> simp [statusRec, flip, truthy, h]
  | other t => cases t <;> decide
/-- L165: in Python's rule, the flip is a no-op on 256 and on a falsy non-int ("", 0.0, []) -/
theorem py_noop_256 : status (flip (.int 256)) = status (.int 256) := by decide
theorem py_noop_falsy : status (flip (.other false)) = status (.other false) := by decide
/-- L165: and on None, on every int that is 0 or not ≡ 0 mod 256, and on every truthy non-int, it moves -/
theorem py_flip_moves (a : Arg) (h : a ≠ .other false) (h2 : ∀ n : Int, a = .int n → n ≠ 0 → n % 256 ≠ 0) :
    status (flip a) ≠ status a := by
  cases a with
  | none => decide
  | other t => cases t with
    | false => exact absurd rfl h
    | true => decide
  | int n =>
    by_cases hz : n = 0
    · subst hz; decide
    · have hm := h2 n rfl hz
      have ht : truthy (Arg.int n) = true := by simp [truthy, hz]
      -- v0+48 fix: the earlier `simp only [flip, this, status]; … simpa` pulled in Classical.choice (the gate's 3b axiom check failed);
      -- explicit rewrites keep it on propext and Quot.sound
      have hf : ExitFlip.flip (Arg.int n) = Arg.int 0 := by unfold ExitFlip.flip; rw [ht]; rfl
      rw [hf]
      show (0 % 256 : Int).toNat ≠ (n % 256).toNat
      intro e
      have h0 : (n % 256).toNat = 0 := e.symm
      omega
/-- L165: the no-op holds for EVERY nonzero int ≡ 0 mod 256 (with py_flip_moves and py_noop_falsy, that is exactly the no-op set) -/
theorem py_noop_int (n : Int) (hz : n ≠ 0) (hm : n % 256 = 0) : status (flip (.int n)) = status (.int n) := by
  have : truthy (.int n) = true := by simp [truthy, hz]
  simp only [flip, this, status, hm]; decide
/-- L166: the gate scripts' exits are the ints 0 and 1; both move -/
theorem gate_exits_move : status (flip (.int 0)) ≠ status (.int 0) ∧ status (flip (.int 1)) ≠ status (.int 1) := by decide
end ExitFlip

/-! v0+49 · why a counted check list works, and why a chain doesn't (L168–L170). A self-test that prints "k of k checks" with k pinned
catches a dropped check: all pass ↔ the count of passes equals the length, and dropping one changes the length. A chain
`ok = A; ok = ok and B; ok = ok and C …` evaluates B, C … only while ok is True; flipped to `or`, it evaluates them only while ok is False,
so once the first check passes, nothing after it is evaluated at all. -/
namespace Checks
open Count
/-- L168: all checks pass ↔ the count of passing checks equals their number. Explicit steps: the simp route used Classical.choice (see 083) -/
theorem all_iff_count : ∀ l : List Bool, l.all id = true ↔ ones l = l.length
  | [] => Iff.intro (fun _ => rfl) (fun _ => rfl)
  | true :: l => by
    have ih := all_iff_count l
    show (true && l.all id) = true ↔ 1 + ones l = l.length + 1
    rw [Bool.true_and, ih]; constructor <;> intro h <;> omega
  | false :: l => by
    have := swap_plus l
    show (false && l.all id) = true ↔ 0 + ones l = l.length + 1
    rw [Bool.false_and]; constructor
    · intro h; cases h
    · intro h; omega
/-- L169: dropping any one check changes the number of checks, so a pinned "k of k" fails -/
theorem drop_changes_length (a b : List Bool) (x : Bool) : (a ++ b).length ≠ (a ++ x :: b).length := by
  rw [List.length_append, List.length_append, List.length_cons]; omega
/-- how many of the checks after the first a chain evaluates: `isAnd` true for `ok = ok and X`, false for `ok = ok or X`; `ok` is the running flag -/
def evaluated (isAnd : Bool) : Bool → List Bool → Nat
  | _, [] => 0
  | ok, x :: xs =>
    if isAnd then (if ok then 1 + evaluated isAnd x xs else evaluated isAnd false xs)
    else (if ok then evaluated isAnd true xs else 1 + evaluated isAnd x xs)
/-- L170: an `and` chain whose checks all pass evaluates every one of them -/
theorem and_all_pass_all_evaluated (l : List Bool) (h : l.all id = true) : evaluated true true l = l.length := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    have hx : x = true := by simp_all
    have hxs : xs.all id = true := by simp_all
    subst hx; simp [evaluated, ih hxs]; omega
/-- L170: flipped to `or`, once the first check passes, none of the rest is evaluated, whatever they are -/
theorem or_after_pass_none_evaluated (l : List Bool) : evaluated false true l = 0 := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp [evaluated, ih]
end Checks

/-! v0+50 · the floor that never binds (L172, L173). variant_verdict's S2 slack, for the values outside the band, is
max(max(s1/10 − o, o − 10·s1), 0). Over integers (a band [lo, hi] after scaling by a common positive denominator, which keeps order):
outside the band one of the two terms is positive, so a floor of 0 or of −1 gives the same answer, and the `0 → −1` mutant can't change
anything. The same claim in floats is brute-forced by scripts/equiv_check.py E6. Inside the band the floor does bind (a positive control:
the floor is not dead code everywhere, only where the code applies it). -/
namespace Floor
/-- L172: outside the band, the larger term is positive -/
theorem out_of_band_pos (lo hi o : Int) (h : o < lo ∨ hi < o) : 0 < max (lo - o) (o - hi) := by
  cases h with
  | inl h =>
    have h1 : 0 < lo - o := by omega
    exact Int.lt_of_lt_of_le h1 (Int.le_max_left (lo - o) (o - hi))
  | inr h =>
    have h1 : 0 < o - hi := by omega
    exact Int.lt_of_lt_of_le h1 (Int.le_max_right (lo - o) (o - hi))
/-- L173: so the floor never binds there: 0 and −1 give the same max -/
theorem floor_never_binds (lo hi o : Int) (h : o < lo ∨ hi < o) :
    max (max (lo - o) (o - hi)) 0 = max (max (lo - o) (o - hi)) (-1) := by
  have hp := out_of_band_pos lo hi o h
  have h2 : (-1 : Int) ≤ max (lo - o) (o - hi) := Int.le_of_lt (Int.lt_trans (by decide) hp)
  rw [Int.max_eq_left (Int.le_of_lt hp), Int.max_eq_left h2]
/-- L173 control: inside the band [1, 10], at o = 5, the floor binds (0 ≠ −1) -/
theorem floor_binds_in_band : max (max ((1 : Int) - 5) (5 - 10)) 0 ≠ max (max ((1 : Int) - 5) (5 - 10)) (-1) := by decide
end Floor

/-! v0+51 · the guarded pair. The gate passes only if the PASS word prints AND the exit code is 0
    (drift_screen L193/L194, E9 of v0+50). From a failing state where both are false, flipping
    either one alone leaves the gate failing; it takes both. -/
namespace Guard

def gate (word exitOk : Bool) : Bool := word && exitOk

/-- either single flip from (false, false) still fails -/
theorem one_flip_fails : gate (!false) false = false ∧ gate false (!false) = false := by decide

/-- the same, for every state with both false, stated over all Bools so no case is skipped -/
theorem one_flip_fails_all (w e : Bool) (hw : w = false) (he : e = false) :
    gate (!w) e = false ∧ gate w (!e) = false := by
  subst hw; subst he; decide

/-- control: flipping both does pass, so the gate is not simply constant false -/
theorem both_flips_pass : gate (!false) (!false) = true := by decide

/-- and a pass needs both: no state with either one false passes -/
theorem pass_needs_both : ∀ w e : Bool, gate w e = true → w = true ∧ e = true := by decide

end Guard

/-! v0+52 · the MC/DC half of the guarded pair. Modified condition/decision coverage asks, for each
    condition, for two cases that differ only in that condition and give different decisions.
    From (true, true) each single flip changes the gate, so each condition matters on its own.
    And `and`, `or` agree at (true, true): a passing run alone can never tell them apart, which is
    why `and → or` mutants survive until a (true, false) case is planted (E9, E17). -/
namespace MCDC

def gate (word exitOk : Bool) : Bool := word && exitOk

theorem word_matters : gate true true ≠ gate (!true) true := by decide
theorem exit_matters : gate true true ≠ gate true (!true) := by decide

/-- both conditions are independent: for each, some pair differing only there flips the decision -/
theorem each_condition_independent :
    (∃ e, gate true e ≠ gate false e) ∧ (∃ w, gate w true ≠ gate w false) :=
  ⟨⟨true, by decide⟩, ⟨true, by decide⟩⟩

theorem and_or_agree_at_TT : (true && true) = (true || true) := by decide
theorem and_or_differ_at_TF : (true && false) ≠ (true || false) := by decide

end MCDC

/-! v0+53 · why the machines window works: a newest-first listing that reaches past the pin holds every run since it. -/
namespace Window

/-- newest first: every later run is no newer than the one before it -/
def desc : List Nat → Prop
  | [] => True
  | a :: t => (∀ z, z ∈ t → z ≤ a) ∧ desc t

/-- if a prefix holds a run older than the pin, it holds every run at or after the pin -/
theorem prefix_holds_since_pin (p : Nat) :
    ∀ (l : List Nat) (k : Nat), desc l → ∀ x, x ∈ l.take k → x < p → ∀ y, y ∈ l → p ≤ y → y ∈ l.take k := by
  intro l
  induction l with
  | nil => intro k _ x hx; cases k <;> exact absurd hx (List.not_mem_nil)
  | cons a t ih =>
    intro k hd x hx hxp y hy hpy
    cases k with
    | zero => exact absurd hx (List.not_mem_nil)
    | succ k =>
      show y ∈ a :: t.take k
      cases List.mem_cons.mp hy with
      | inl hya => exact List.mem_cons.mpr (Or.inl hya)
      | inr hyt =>
        have hx' : x ∈ a :: t.take k := hx
        cases List.mem_cons.mp hx' with
        | inl hxa =>
          have : y ≤ a := hd.1 y hyt
          omega
        | inr hxt => exact List.mem_cons.mpr (Or.inr (ih k hd.2 x hxt hxp y hyt hpy))

/-- control: the whole listing needs no condition -/
theorem full_listing (l : List Nat) (y : Nat) (hy : y ∈ l) : y ∈ l.take l.length := by
  rw [List.take_length]; exact hy

/-- a concrete case: runs 9 7 5 3, pin 5; the first four reach past it -/
theorem example_reaches : (5 ∈ [9, 7, 5, 3].take 4) ∧ (3 ∈ [9, 7, 5, 3].take 4) := by decide

end Window


/-! v0+54 · why the baseline cannot drift: the untracked PASS lines must equal records/untracked-verdicts.txt as a multiset (check_clean exit 3). Adding a line, or dropping a named one, breaks the counts. -/
namespace Baseline

/-- the untracked lines u and the named list n agree on every count; then adding any line breaks that -/
theorem add_breaks {α : Type} [BEq α] [LawfulBEq α] (u n : List α) (h : ∀ x, u.count x = n.count x) (y : α) :
    ¬ (∀ x, (y :: u).count x = n.count x) := by
  intro h2
  have a := h2 y
  rw [List.count_cons_self, h y] at a
  omega

/-- erasing a member lowers its count by one (core's count_erase_self uses Classical.choice, so this is proved here by induction) -/
theorem count_erase_mem {α : Type} [BEq α] [LawfulBEq α] (y : α) :
    ∀ n : List α, y ∈ n → (n.erase y).count y + 1 = n.count y := by
  intro n
  induction n with
  | nil => intro hy; exact absurd hy List.not_mem_nil
  | cons b t ih =>
    intro hy
    rw [List.erase_cons, List.count_cons]
    by_cases hb : (b == y) = true
    · rw [ite_eq_left hb, ite_eq_left hb]
    · rw [ite_eq_right hb, ite_eq_right hb, List.count_cons, ite_eq_right hb]
      have ht : y ∈ t := by
        cases List.mem_cons.mp hy with
        | inl e => exact absurd (e ▸ beq_self_eq_true y) hb
        | inr m => exact m
      have := ih ht
      omega

/-- and dropping one copy of a named line breaks it too -/
theorem drop_breaks {α : Type} [BEq α] [LawfulBEq α] (u n : List α) (h : ∀ x, u.count x = n.count x) (y : α) (hy : y ∈ n) :
    ¬ (∀ x, u.count x = (n.erase y).count x) := by
  intro h2
  have a := h2 y
  have e := count_erase_mem y n hy
  rw [h y] at a
  omega

/-- control: order doesn't matter, the same lines in another order agree on every count -/
theorem order_free : ∀ x ∈ [1, 2, 3], [1, 2, 2].count x = [2, 1, 2].count x := by decide

end Baseline

/-! v0+55 · why 098 happened: an any-line check never turns from pass to fail when lines are added; an every-line check can. -/
namespace Substr

/-- an "any line" check: some line of the log passes p. Adding a line at the front never turns it from true to false -/
theorem any_monotone_cons {α : Type} (p : α → Bool) (x : α) (L : List α) (h : L.any p = true) : (x :: L).any p = true := by
  rw [List.any_cons, h, Bool.or_true]

/-- nor at the end -/
theorem any_monotone_append {α : Type} (p : α → Bool) (L M : List α) (h : L.any p = true) : (L ++ M).any p = true := by
  rw [List.any_append, h, Bool.true_or]

/-- an "every line" check: one added line that fails p turns it false, whatever the rest was -/
theorem all_breaks {α : Type} (p : α → Bool) (x : α) (L : List α) (hx : p x = false) : (x :: L).all p = false := by
  rw [List.all_cons, hx, Bool.false_and]

/-- control, the shape of 098: a log where one line already says "caught" stays passing for an any-check even when a FAIL line is added;
    the every-line check sees it -/
theorem the_098_shape :
    ([3, 7].any (· == 7) = true ∧ ([5, 3, 7]).any (· == 7) = true) ∧
    ([7, 7].all (· == 7) = true ∧ ([5, 7, 7]).all (· == 7) = false) := by decide

end Substr

/-! v0+56 · one-sided centring: why blind_sweep's fit_p centring mutants are equivalent. If Σ(a − m) = 0, then Σ(a − m)(b − c) is the same for every c. -/
namespace Centring

/-- Σ (a − m) over the pairs -/
def dev (m : Int) : List (Int × Int) → Int
  | [] => 0
  | p :: t => (p.1 - m) + dev m t

/-- the slope's numerator with the second column centred at c: Σ (a − m)(b − c) -/
def num (m c : Int) : List (Int × Int) → Int
  | [] => 0
  | p :: t => (p.1 - m) * (p.2 - c) + num m c t

/-- the numerator splits: Σ (a − m)(b − c) = Σ (a − m)·b − c · Σ (a − m) -/
theorem num_split (m c : Int) : ∀ L : List (Int × Int), num m c L = num m 0 L - c * dev m L := by
  intro L
  induction L with
  | nil => simp [num, dev]
  | cons p t ih =>
    simp only [num, dev, ih, Int.sub_zero]
    rw [Int.mul_sub, Int.mul_add, Int.mul_comm (p.1 - m) c]
    omega

/-- one-sided centring: if Σ (a − m) = 0, the centring constant c of the other column changes nothing -/
theorem numerator_indep (m c c' : Int) (L : List (Int × Int)) (h : dev m L = 0) : num m c L = num m c' L := by
  rw [num_split m c L, num_split m c' L, h, Int.mul_zero, Int.mul_zero]

/-- control: without Σ (a − m) = 0 the constant does matter. Pairs (1,5),(3,7), m = 0: Σ a = 4 ≠ 0 -/
theorem depends_without : num 0 0 [(1, 5), (3, 7)] ≠ num 0 1 [(1, 5), (3, 7)] := by decide

/-- and with it: m = 2 centres the first column of the same pairs, and c is free -/
theorem free_with : num 2 0 [(1, 5), (3, 7)] = num 2 1000 [(1, 5), (3, 7)] := by decide

end Centring

/-! v0+57 · Split: the first piece of a split doesn't depend on maxsplit, once maxsplit ≥ 1 (the fact behind E15) -/
namespace Split

/-- the first cut at separator `s`: the piece before it and the rest after it; none if `s` never appears -/
def cut (s : Char) : List Char → Option (List Char × List Char)
  | [] => none
  | c :: cs => if c = s then some ([], cs) else
      match cut s cs with
      | none => none
      | some (a, b) => some (c :: a, b)

/-- split at most `n` times at `s`, from the left, like Python's `str.split(s, n)` -/
def splitN (s : Char) : Nat → List Char → List (List Char)
  | 0, l => [l]
  | n + 1, l =>
      match cut s l with
      | none => [l]
      | some (a, b) => a :: splitN s n b

/-- for every n ≥ 1, the first piece is the first piece at n = 1 -/
theorem first_piece (s : Char) (n : Nat) (l : List Char) :
    (splitN s (n + 1) l).head? = (splitN s 1 l).head? := by
  cases h : cut s l with
  | none => simp only [splitN, h]
  | some p => obtain ⟨a, b⟩ := p; simp only [splitN, h, List.head?_cons]

/-- so any two maxsplits ≥ 1 agree on it -/
theorem first_piece_any (s : Char) (n m : Nat) (l : List Char) :
    (splitN s (n + 1) l).head? = (splitN s (m + 1) l).head? := by
  rw [first_piece s n l, first_piece s m l]

/-- control: at n = 0 nothing is cut, and the first piece can differ -/
theorem zero_differs : (splitN ';' 0 ['a', ';', 'b']).head? ≠ (splitN ';' 1 ['a', ';', 'b']).head? := by decide

/-- control: the real split does cut (so the theorem isn't about a split that never splits) -/
theorem it_cuts : splitN ';' 2 ['a', ';', 'b', ';', 'c'] = [['a'], ['b'], ['c']] := by decide

end Split

/-! v0+58 · Observe: a check sees only what it observes. If two programs look the same through the observation, no test of that
    observation can tell them apart (the propagation step of reach–infect–propagate). -/
namespace Observe

/-- two programs, one observation: if obs ∘ p = obs ∘ q pointwise, every test of the observation agrees on them -/
theorem indistinguishable {α β γ : Type} (p q : α → β) (obs : β → γ)
    (h : ∀ x, obs (p x) = obs (q x)) (t : γ → Bool) (x : α) : t (obs (p x)) = t (obs (q x)) := by
  rw [h x]

/-- a run's output: the verdict line and a failure message (a number standing for the text) -/
def verdict (o : Bool × Nat) : Bool := o.1

/-- two programs that agree on the verdict and differ only in the failure message -/
def progA (n : Nat) : Bool × Nat := (n == 0, n)
def progB (n : Nat) : Bool × Nat := (n == 0, n + 7)

/-- reading the verdict alone, no test can separate them -/
theorem verdict_blind (t : Bool → Bool) (n : Nat) : t (verdict (progA n)) = t (verdict (progB n)) :=
  indistinguishable progA progB verdict (fun _ => rfl) t n

/-- control: observing the message too, a test does separate them -/
theorem message_sees : (fun o : Bool × Nat => o.2 == 3) (progA 3) ≠ (fun o : Bool × Nat => o.2 == 3) (progB 3) := by decide

end Observe

/-! v0+59 · Refine: a finer observation never sees less. If obs₁ = f ∘ obs₂, a test that separates two programs through obs₁ is,
composed with f, a test that separates them through obs₂. The reverse fails: the full output (finer) separates progA and progB at 3, and no
test of the verdict (coarser) does. This is why the v0+59 self-tests read the rows a plant moved and not just its exit code. -/
namespace Refine
open Observe

/-- a finer observation never sees less -/
theorem finer_sees {α β γ δ : Type} (p q : α → β) (obs₂ : β → γ) (f : γ → δ) (x : α)
    (h : ∃ t : δ → Bool, t (f (obs₂ (p x))) ≠ t (f (obs₂ (q x)))) : ∃ t : γ → Bool, t (obs₂ (p x)) ≠ t (obs₂ (q x)) := by
  obtain ⟨t, ht⟩ := h
  exact ⟨fun c => t (f c), ht⟩

/-- control: the reverse fails. The verdict is a function of the full output (verdict = verdict ∘ id), the full output separates
progA and progB at 3, and no test of the verdict separates them there -/
theorem coarser_misses :
    (∃ t : Bool × Nat → Bool, t (progA 3) ≠ t (progB 3)) ∧ ¬ (∃ t : Bool → Bool, t (verdict (progA 3)) ≠ t (verdict (progB 3))) := by
  refine ⟨⟨fun o => o.2 == 3, by decide⟩, ?_⟩
  rintro ⟨t, ht⟩
  exact ht (verdict_blind t 3)

end Refine

/-! v0+60 · Chain: refinement composes. If v₁ = f ∘ v₂ and v₂ = g ∘ v₃, a test that separates two programs through v₁ gives one through
v₃. The self-tests' oracles form such a chain: an exit code is made from a count of the rows moved, and that count from the rows
themselves. The control is the case graveyard 113 records: two programs that remove different named lines (the last one, the second last)
move the same NUMBER of rows, so no test of the count separates them, while a test of the rows does. -/
namespace Chain

/-- refinement composes: the finest view sees whatever the coarsest one does -/
theorem finer_sees_trans {α β γ δ ε : Type} (p q : α → β) (v₃ : β → γ) (g : γ → δ) (f : δ → ε) (x : α)
    (h : ∃ t : ε → Bool, t (f (g (v₃ (p x)))) ≠ t (f (g (v₃ (q x))))) : ∃ t : γ → Bool, t (v₃ (p x)) ≠ t (v₃ (q x)) :=
  Refine.finer_sees p q v₃ (fun c => f (g c)) x h

/-- the rows a plant moved, as the list of named lines missing (lines named by number) -/
def removeLast (n : Nat) : List Nat := [n]          -- removed the last named line, n
def removeSecondLast (n : Nat) : List Nat := [n - 1] -- removed the one before it
def count (rows : List Nat) : Nat := rows.length

/-- control: the count can't tell them apart; any test of the count answers the same -/
theorem count_blind (t : Nat → Bool) (n : Nat) : t (count (removeLast n)) = t (count (removeSecondLast n)) := rfl

/-- and the rows can, for three named lines (the record's three) -/
theorem rows_see : (fun r : List Nat => r == [3]) (removeLast 3) ≠ (fun r : List Nat => r == [3]) (removeSecondLast 3) := by decide

end Chain

/-! v0+61 · Reach: a value the test never reads can't change its answer. Model a self-test's input as a pair (fixture 1, fixture 2) and a
test that reads only fixture 2. Changing fixture 1, however far, leaves the answer where it was. That's why v0+60's second fixture couldn't
catch the 74 survivors that change fixture 1's own values: the second fixture's check never reads them. The control: a test that does
read fixture 1 answers differently when fixture 1 changes. -/
namespace Reach

/-- a test of fixture 2 alone can't see a change to fixture 1 -/
theorem unread {α β : Type} (g : β → Bool) (f₁ f₁' : α) (f₂ : β) : (fun p : α × β => g p.2) (f₁, f₂) = (fun p : α × β => g p.2) (f₁', f₂) := rfl

/-- and the same for any test that factors through fixture 2 -/
theorem unread_any {α β γ : Type} (t : α × β → γ) (h : ∀ a a' b, t (a, b) = t (a', b)) (f₁ f₁' : α) (f₂ : β) : t (f₁, f₂) = t (f₁', f₂) := h f₁ f₁' f₂

/-- control: a test that reads fixture 1 sees it change (130 long lines made 131) -/
theorem read_sees : (fun p : Nat × Nat => p.1 == 130) (130, 6) ≠ (fun p : Nat × Nat => p.1 == 130) (131, 6) := by decide

end Reach

/-! v0+62 · AndOr: the fact behind the one-part faults. A conjunction's `and` and `or` give the same answer when both parts are true, and
different answers when exactly one is false. So a mutant that turns `and` into `or` can only be told apart on a run with exactly one part
false, which is what each fault in tests/conjuncts_v0p6x.py builds. The control: with both parts false they agree again, so a fault that
falsifies both parts at once can never kill it. That's the "falls together" claim on lines 83 and 85. -/
namespace AndOr

theorem agree_both_true : (true && true) = (true || true) := rfl

/-- exactly one part false: and and or differ -/
theorem differ_one_false (a b : Bool) (h : a ≠ b) : (a && b) ≠ (a || b) := by
  revert h; cases a <;> cases b <;> decide

/-- control: both parts false, they agree again -/
theorem agree_both_false : (false && false) = (false || false) := rfl

/-- so they agree exactly when the parts are equal -/
theorem agree_iff (a b : Bool) : (a && b) = (a || b) ↔ a = b := by
  cases a <;> cases b <;> decide

end AndOr

/-! v0+63 · Family: the limit of a fault family. Model a family by the (part a, part b) values each of its faults produces on one line.
If every fault changes the two parts together (a = b), then `a && b` and `a || b` agree on every member (AndOr.agree_iff), so nothing
in the family tells an `and` from an `or` on that line. That's graveyard 119: which@k put an extra row into every list, so every part it
touched went False together. The control: a family holding one fault that changes a single part has a member where they differ. -/
namespace Family

/-- a family whose every fault keeps the two parts equal can't tell and from or -/
theorem blind (fam : List (Bool × Bool)) (h : ∀ p ∈ fam, p.1 = p.2) : ∀ p ∈ fam, (p.1 && p.2) = (p.1 || p.2) := by
  intro p hp
  exact (AndOr.agree_iff p.1 p.2).mpr (h p hp)

/-- control: one fault with unequal parts is enough -/
theorem one_part_sees : ∃ p ∈ [(true, true), (true, false)], (p.1 && p.2) ≠ (p.1 || p.2) := by decide

end Family

/-! v0+64 · Locality: seen where it landed versus seen somewhere. A fault lands on run `r`; `seen` says which runs notice it. The strict
slot rule (v0+63) asks for `seen r`, the local form; the old rule asked only that some run in the list notice it, the global form.
Local gives global. The reverse fails: a fault landing on run 0 that only run 1 notices is seen globally and not locally, which is
exactly the kind of pair the old rule let through (12 of them, in v0+62's source). -/
namespace Locality

/-- seen on the run it landed on, so seen by some run in the list -/
theorem local_global : ∀ (runs : List Nat) (seen : Nat → Bool) (r : Nat), r ∈ runs → seen r = true → runs.any seen = true
  | _ :: as, seen, r, .head _, hs => by
      show (seen r || as.any seen) = true
      rw [hs]; rfl
  | b :: as, seen, r, .tail _ hm, hs => by
      show (seen b || as.any seen) = true
      rw [local_global as seen r hm hs]; cases seen b <;> rfl

/-- the reverse fails: runs 0 and 1, the fault lands on run 0, only run 1 notices it -/
theorem global_not_local : ¬ (∀ (runs : List Nat) (seen : Nat → Bool) (r : Nat), r ∈ runs → runs.any seen = true → seen r = true) := by
  intro h
  have h0 : ((0 : Nat) == 1) = true := h [0, 1] (fun n => n == 1) 0 (List.Mem.head _) rfl
  exact absurd h0 (by decide)

/-- control: the counterexample's two halves, each by decide -/
theorem witness_global : ([0, 1].any (fun n => n == 1)) = true := by decide
theorem witness_not_local : ((0 : Nat) == 1) = false := by decide

end Locality

/-! v0+65 · Denom: the denominator effect. A score of k caught out of n is lowered by adding m new mutants, a of them caught, when
(k + a)/(n + m) < k/n. Written without division (n > 0, n + m > 0): (k + a)·n < k·(n + m). Expanding both sides, that is
k·n + a·n < k·n + k·m, so exactly a·n < k·m: the new mutants are caught at a lower rate than the old ones were. v0+64's headline fell
from 716/913 on the shared mutants to 719/928 on all of them: 15 new, 3 caught, and 3·913 = 2739 < 716·15 = 10740. -/
namespace Denom

/-- adding m mutants, a of them caught, lowers k/n -/
def lowers (k n a m : Nat) : Prop := (k + a) * n < k * (n + m)

instance (k n a m : Nat) : Decidable (lowers k n a m) := inferInstanceAs (Decidable (_ < _))

/-- it lowers the score exactly when the new ones are caught at a lower rate -/
theorem lowers_iff (k n a m : Nat) : lowers k n a m ↔ a * n < k * m := by
  have e : (k + a) * n = k * n + a * n := by   -- Nat.add_mul uses propext; through mul_comm and mul_add it needs none
    rw [Nat.mul_comm, Nat.mul_add, Nat.mul_comm n k, Nat.mul_comm n a]
  unfold lowers
  rw [e, Nat.mul_add]
  exact ⟨Nat.lt_of_add_lt_add_left, fun h => Nat.add_lt_add_left h (k * n)⟩

/-- control: v0+64's numbers -/
theorem this_turn : lowers 716 913 3 15 := by decide
theorem this_turn_rate : 3 * 913 < 716 * 15 := by decide

/-- and the converse case: new mutants caught at least as often never lower it -/
theorem no_lower_of_rate (k n a m : Nat) (h : k * m ≤ a * n) : ¬ lowers k n a m := fun hl =>
  Nat.lt_irrefl _ (Nat.lt_of_lt_of_le ((lowers_iff k n a m).mp hl) h)

end Denom

/-! v0+66 · Corner: the tolerance-free class, formally. A class is abs = A/D and rel = R/D (naturals, D > 0, R < D). Its tolerance
at 10 is T/D with T = A + 10·R. With denominators cleared (checked against the rational statements by z3, tests/class_logic_v0p66.py),
the inside probe (a move of T/(2D)) is within exactly when T·D ≤ 2·T·D + R·T, and the outside probe (a move of 2T/(D − R)) is within
exactly when 2·T ≤ T. The original counts a class when it is inside and not outside; `and → or` counts it when it is inside or not
outside. They agree whenever T > 0 and differ at T = 0, the class with no tolerance (graveyard 123). -/
namespace Corner

def T (A R : Nat) : Nat := A + 10 * R
def inside (A R D : Nat) : Bool := decide (T A R * D ≤ 2 * T A R * D + R * T A R)
def outsideWithin (A R : Nat) : Bool := decide (2 * T A R ≤ T A R)
def original (A R D : Nat) : Bool := inside A R D && !outsideWithin A R
def mutantOr (A R D : Nat) : Bool := inside A R D || !outsideWithin A R

theorem inside_true (A R D : Nat) : inside A R D = true := by
  unfold inside
  apply decide_eq_true
  have e : 2 * T A R * D = T A R * D + T A R * D := by   -- Nat.mul_assoc uses propext; two_mul, mul_comm and mul_add need none
    rw [Nat.two_mul, Nat.mul_comm (T A R + T A R) D, Nat.mul_add, Nat.mul_comm D]
  rw [e]
  exact Nat.le_trans (Nat.le_add_right _ _) (Nat.le_add_right _ _)

theorem outside_false (A R : Nat) (h : 0 < T A R) : outsideWithin A R = false := by
  unfold outsideWithin
  apply decide_eq_false
  intro hle
  have e : 2 * T A R = T A R + T A R := Nat.two_mul _
  rw [e] at hle
  exact Nat.lt_irrefl _ (Nat.lt_of_lt_of_le (Nat.lt_add_of_pos_right h) hle)

/-- every class with a tolerance: the two agree -/
theorem agree (A R D : Nat) (h : 0 < T A R) : original A R D = mutantOr A R D := by
  unfold original mutantOr
  rw [inside_true, outside_false A R h]; rfl

/-- the class with no tolerance: they differ, for every D -/
theorem differ_at_zero (D : Nat) : original 0 0 D ≠ mutantOr 0 0 D := by
  unfold original mutantOr
  rw [inside_true]
  have : outsideWithin 0 0 = true := by unfold outsideWithin; apply decide_eq_true; exact Nat.le_refl _
  rw [this]; decide

/-- control: abs 1/200, rel 1/100 -/
theorem sample : original 1 2 200 = mutantOr 1 2 200 := by decide

end Corner

/-! v0+67 · Step: is a step and a half enough? In the broken check (the inside move made the whole tolerance), the margin probe takes
1.5·tol. With abs = A/D, rel = R/D (naturals, D > 0, R < D) and T = A + 10·R, that step is within exactly when T·D ≤ T·(3·R) (cleared
by hand; z3 checks it against the rational statement in tests/within_edge_v0p67.py). So it crosses the edge exactly when T > 0 and
3·R < D, which is rel < 1/3, and it stays inside whenever rel ≥ 1/3, as for the probe class (rel = 1/2). The broken check is still
caught there, by the classes with smaller rel. -/
namespace Step

def within (T R D : Nat) : Bool := decide (T * D ≤ T * (3 * R))

/-- rel ≥ 1/3: the step and a half stays inside -/
theorem inside (T R D : Nat) (h : D ≤ 3 * R) : within T R D = true :=
  decide_eq_true (Nat.mul_le_mul_left T h)

/-- rel < 1/3, with a tolerance: it crosses -/
theorem past (T R D : Nat) (hT : 0 < T) (h : 3 * R < D) : within T R D = false := by
  apply decide_eq_false
  intro hle
  exact Nat.lt_irrefl _ (Nat.lt_of_le_of_lt hle (Nat.mul_lt_mul_of_pos_left h hT))

/-- control: the probe class, rel = 1/2 -/
theorem probe_class : within 5 1 2 = true := by decide

end Step


/-! v0+68 · Loose: is the outside probe enough? `within` loosened by K = k/q (q > 0) at rel = R/D (D > 0, R < D), with T = A + 10·R.
The outside probe moves 1.25 × the edge, 5T / (4(D − R)). The loosened `within` holds there (so the probe, which must not be within,
sees the mutant) exactly when T·(5·q·D + 4·(k·R)) ≤ T·(4·k·D + k·R + 4·(k·R)) (denominators cleared by hand, and 5·k·R written as
k·R + 4·(k·R); z3 checks the form against the rational statement in tests/loose_v0p68.py). For T > 0 that is 5·q·D ≤ 4·k·D + k·R:
K·(1 − rel) ≥ 1.25·(1 − K·rel). -/
namespace Loose

def probeWithin (T k q R D : Nat) : Bool := decide (T * (5 * q * D + 4 * (k * R)) ≤ T * (4 * k * D + k * R + 4 * (k * R)))
def rule (k q R D : Nat) : Bool := decide (5 * q * D ≤ 4 * k * D + k * R)

/-- cancel an added c on both sides, by induction on c (Nat.le_of_add_le_add_right carries propext) -/
theorem cancel_add : ∀ (c : Nat) {a b : Nat}, a + c ≤ b + c → a ≤ b
  | 0, _, _, h => h
  | c + 1, _, _, h => cancel_add c (Nat.le_of_succ_le_succ h)

/-- with a tolerance, the probe sees the loosened within exactly when K·(1 − rel) ≥ 1.25·(1 − K·rel) -/
theorem caught_iff (T k q R D : Nat) (hT : 0 < T) : probeWithin T k q R D = rule k q R D := by
  unfold probeWithin rule   -- by cases on the rule (decide_eq_decide carries propext)
  by_cases h : 5 * q * D ≤ 4 * k * D + k * R
  · rw [decide_eq_true h, decide_eq_true (Nat.mul_le_mul_left T (Nat.add_le_add_right h (4 * (k * R))))]
  · rw [decide_eq_false h, decide_eq_false (fun h' => h (cancel_add (4 * (k * R)) (Nat.le_of_mul_le_mul_left h' hT)))]

/-- control: a quarter too loose, rel = 1/2, is caught; a tenth too loose there is not -/
theorem quarter_half : rule 5 4 1 2 = true := by decide
theorem tenth_half : rule 11 10 1 2 = false := by decide

end Loose

/-! v0+69 · Near: the probe at (1 + ε)·edge, ε = e/f. With K = k/q, rel = R/D and T = A + 10·R, the loosened within at
x = 10 + (1 + ε)·T/(D − R) holds exactly when T·((f + e)·q·D) ≤ T·(f·k·D + e·k·R) (cleared by hand: multiply by f·q·D·(D − R);
tests/near_v0p69.py checks it in z3). For T > 0 that is the rule (f + e)·q·D ≤ f·k·D + e·k·R, which is
K·(1 − rel) ≥ (1 + ε)·(1 − K·rel) with the denominators cleared. At e = 1, f = 4 it is Loose.rule. -/
namespace Near

def probeWithin (T e f k q R D : Nat) : Bool := decide (T * ((f + e) * q * D) ≤ T * (f * k * D + e * k * R))
def rule (e f k q R D : Nat) : Bool := decide ((f + e) * q * D ≤ f * k * D + e * k * R)

/-- for T > 0, the (1 + ε) probe sees the loosened within exactly when the rule holds -/
theorem caught_iff (T e f k q R D : Nat) (hT : 0 < T) : probeWithin T e f k q R D = rule e f k q R D := by
  unfold probeWithin rule   -- by cases, as Loose.caught_iff (decide_eq_decide carries propext)
  by_cases h : (f + e) * q * D ≤ f * k * D + e * k * R
  · rw [decide_eq_true h, decide_eq_true (Nat.mul_le_mul_left T h)]
  · rw [decide_eq_false h, decide_eq_false (fun h' => h (Nat.le_of_mul_le_mul_left h' hT))]

/-- at ε = 1/4 the rule is v0+68's -/
theorem quarter_is_loose (k q R D : Nat) : rule 1 4 k q R D = Loose.rule k q R D := by
  unfold rule Loose.rule; rw [Nat.one_mul]

/-- controls: ε = 1/5 catches a tenth too loose at rel = 1/2; ε = 2/9 catches it exactly, with equality -/
theorem fifth_tenth_half : rule 1 5 11 10 1 2 = true := by decide
theorem boundary_two_ninths : (9 + 2) * 10 * 2 = 9 * 11 * 2 + 2 * 11 * 1 ∧ rule 2 9 11 10 1 2 = true := ⟨by decide, by decide⟩

end Near

/-! v0+70 · Mono: a probe closer to the edge never catches less. With ε = e/f, P = q·D, Q = k·R, A = k·D, the rule is
f·P + e·P ≤ f·A + e·Q. If P ≤ Q, every ε catches (R < D gives Q ≤ A). Otherwise P = Q + B with B > 0, the rule forces P ≤ A, so
A = P + C, and the rule is e·B ≤ f·C, which a smaller e/f keeps. Proved without omega (propext, Quot.sound), Nat.mul_assoc or
Nat.right_distrib (propext): massoc and rdist are by induction and by commuting. The hypotheses are needed: KnownBad71 shows
R past D breaks it. -/
namespace Mono

theorem massoc (a b : Nat) : ∀ c : Nat, a * b * c = a * (b * c)
  | 0 => rfl
  | c + 1 => by
    show a * b * c + a * b = a * (b * c + b)
    rw [massoc a b c, Nat.left_distrib]

theorem rdist (a b c : Nat) : (a + b) * c = a * c + b * c := by
  rw [Nat.mul_comm (a + b) c, Nat.left_distrib, Nat.mul_comm c a, Nat.mul_comm c b]

theorem cancel_add : ∀ (c : Nat) {a b : Nat}, a + c ≤ b + c → a ≤ b
  | 0, _, _, h => h
  | c + 1, _, _, h => cancel_add c (Nat.le_of_succ_le_succ h)

theorem cancel_add_l (c : Nat) {a b : Nat} (h : c + a ≤ c + b) : a ≤ b := by
  rw [Nat.add_comm c a, Nat.add_comm c b] at h; exact cancel_add c h

/-- the core, in P = q·D, Q = k·R, A = k·D -/
theorem core (e f e' f' P Q A : Nat) (hf : 0 < f) (hQA : Q ≤ A) (he : e' * f ≤ e * f')
    (h : f * P + e * P ≤ f * A + e * Q) : f' * P + e' * P ≤ f' * A + e' * Q := by
  by_cases hPQ : P ≤ Q
  · exact Nat.add_le_add (Nat.mul_le_mul_left f' (Nat.le_trans hPQ hQA)) (Nat.mul_le_mul_left e' hPQ)
  · have hQP : Q ≤ P := Nat.le_of_lt (Nat.lt_of_not_le hPQ)
    obtain ⟨B, hB⟩ := Nat.le.dest hQP
    have hEP : e * P = e * Q + e * B := by rw [← hB, Nat.left_distrib]
    rw [hEP, Nat.add_comm (e * Q) (e * B), ← Nat.add_assoc] at h
    have h1 : f * P + e * B ≤ f * A := cancel_add (e * Q) h
    have hPA : P ≤ A := Nat.le_of_mul_le_mul_left (Nat.le_trans (Nat.le_add_right _ _) h1) hf
    obtain ⟨C, hC⟩ := Nat.le.dest hPA
    have hFA : f * A = f * P + f * C := by rw [← hC, Nat.left_distrib]
    rw [hFA] at h1
    have h2 : e * B ≤ f * C := cancel_add_l (f * P) h1
    have h3 : f * (e' * B) ≤ f * (f' * C) := by
      have a1 : f * (e' * B) = e' * f * B := by rw [← massoc f e' B, Nat.mul_comm f e']
      have a2 : e * f' * B = f' * (e * B) := by rw [Nat.mul_comm e f', massoc f' e B]
      have a3 : f' * (f * C) = f * (f' * C) := by rw [← massoc f' f C, Nat.mul_comm f' f, massoc f f' C]
      rw [a1, ← a3]
      exact Nat.le_trans (Nat.mul_le_mul_right B he) (a2 ▸ Nat.mul_le_mul_left f' h2)
    have h4 : e' * B ≤ f' * C := Nat.le_of_mul_le_mul_left h3 hf
    have hEP' : e' * P = e' * Q + e' * B := by rw [← hB, Nat.left_distrib]
    have hFA' : f' * A = f' * P + f' * C := by rw [← hC, Nat.left_distrib]
    calc f' * P + e' * P = f' * P + (e' * Q + e' * B) := by rw [hEP']
      _ = f' * P + e' * Q + e' * B := (Nat.add_assoc _ _ _).symm
      _ ≤ f' * P + e' * Q + f' * C := Nat.add_le_add_left h4 _
      _ = f' * P + f' * C + e' * Q := Nat.add_right_comm _ _ _
      _ = f' * A + e' * Q := by rw [hFA']

/-- smaller ε never catches less: for 0 < f and R < D -/
theorem smaller_catches (e f e' f' k q R D : Nat) (hf : 0 < f) (hR : R < D) (he : e' * f ≤ e * f')
    (h : Near.rule e f k q R D = true) : Near.rule e' f' k q R D = true := by
  unfold Near.rule at *
  have h0 := of_decide_eq_true h
  apply decide_eq_true
  have n1 : ∀ x : Nat, (x * q) * D = x * (q * D) := fun x => massoc x q D
  have n2 : ∀ x : Nat, x * k * D = x * (k * D) := fun x => massoc x k D
  have n3 : ∀ x : Nat, x * k * R = x * (k * R) := fun x => massoc x k R
  rw [n1, n2, n3, rdist] at h0
  rw [n1, n2, n3, rdist]
  exact core e f e' f' (q * D) (k * R) (k * D) hf (Nat.mul_le_mul_left k (Nat.le_of_lt hR)) he h0

/-- control: ε = 1/10 catches a tenth at rel = 1/2, from ε = 1/5 through the theorem (1·5 ≤ 1·10), not by decide on the goal -/
theorem tenth_tenth_half : Near.rule 1 10 11 10 1 2 = true :=
  smaller_catches 1 5 1 10 11 10 1 2 (by decide) (by decide) (by decide) Near.fifth_tenth_half

end Mono

/-! v0+71 · Closed: the rule in closed form. f·k·D + e·k·R = k·(f·D + e·R), so a probe at (1 + ε)·edge, ε = e/f, catches the
loosened within exactly when (f + e)·q·D ≤ k·(f·D + e·R): K ≥ (1 + ε)/(1 + ε·rel). Reuses Mono.massoc (Nat.mul_assoc pulls propext). -/
namespace Closed

theorem factor (e f k R D : Nat) : f * k * D + e * k * R = k * (f * D + e * R) := by
  rw [Nat.left_distrib, ← Mono.massoc k f D, ← Mono.massoc k e R, Nat.mul_comm k f, Nat.mul_comm k e]

theorem closed (e f k q R D : Nat) : Near.rule e f k q R D = decide ((f + e) * q * D ≤ k * (f * D + e * R)) := by
  unfold Near.rule; rw [factor]

/-- control: ε = 2/9 catches a tenth too loose at rel = 1/2 with equality, through the closed form: (9 + 2)·10·2 = 220 = 11·(9·2 + 2·1) -/
theorem boundary : (9 + 2) * 10 * 2 = 11 * (9 * 2 + 2 * 1) ∧ Near.rule 2 9 11 10 1 2 = true := ⟨by decide, by rw [closed]; decide⟩

end Closed

/-! v0+72 · RelMono: a larger rel never catches less. In closed form the rule is X·D ≤ k·(f·D + e·R) with X = (f + e)·q. Given
0 < D and R·D′ ≤ R′·D (rel′ ≥ rel): D·(X·D′) = D′·(X·D) ≤ D′·k·(f·D + e·R) = k·(f·D·D′ + e·R·D′) ≤ k·(f·D·D′ + e·R′·D) = D·k·(f·D′ + e·R′),
and D cancels. 0 < D is needed (KnownBad73); R′ < D′ is not. -/
namespace RelMono

/-- the core, closed form: X·D ≤ k·(f·D + e·R), 0 < D, R·D′ ≤ R′·D ⊢ X·D′ ≤ k·(f·D′ + e·R′) -/
theorem core (X k f e R D R' D' : Nat) (hD : 0 < D) (hr : R * D' ≤ R' * D)
    (h : X * D ≤ k * (f * D + e * R)) : X * D' ≤ k * (f * D' + e * R') := by
  -- D·(X·D′) = D′·(X·D) ≤ D′·(k·(f·D + e·R)) = k·(f·D·D′ + e·(R·D′)) ≤ k·(f·D·D′ + e·(R′·D)) = D·(k·(f·D′ + e·R′))
  have a1 : D * (X * D') = D' * (X * D) := by
    have l : D * (X * D') = X * D' * D := Nat.mul_comm D (X * D')
    have r : D' * (X * D) = X * D' * D := by rw [← Mono.massoc D' X D, Nat.mul_comm D' X]
    rw [l, r]
  have a2 : D' * (k * (f * D + e * R)) = k * (f * D * D' + e * (R * D')) := by
    rw [Nat.mul_comm D' _, Mono.massoc k _ D', Mono.rdist, Mono.massoc e R D']
  have a3 : k * (f * D * D' + e * (R' * D)) = D * (k * (f * D' + e * R')) := by
    have b1 : f * D * D' = f * D' * D := by rw [Mono.massoc f D D', Nat.mul_comm D D', ← Mono.massoc f D' D]
    have b2 : e * (R' * D) = e * R' * D := (Mono.massoc e R' D).symm
    rw [b1, b2, ← Mono.rdist, ← Mono.massoc k _ D, Nat.mul_comm (k * _) D]
  have h1 : D' * (X * D) ≤ D' * (k * (f * D + e * R)) := Nat.mul_le_mul_left D' h
  have h2 : k * (f * D * D' + e * (R * D')) ≤ k * (f * D * D' + e * (R' * D)) :=
    Nat.mul_le_mul_left k (Nat.add_le_add_left (Nat.mul_le_mul_left e hr) _)
  have h3 : D * (X * D') ≤ D * (k * (f * D' + e * R')) := by
    rw [a1, ← a3]; exact Nat.le_trans (a2 ▸ h1) h2
  exact Nat.le_of_mul_le_mul_left h3 hD

theorem larger_rel (e f k q R D R' D' : Nat) (hD : 0 < D) (hr : R * D' ≤ R' * D)
    (h : Near.rule e f k q R D = true) : Near.rule e f k q R' D' = true := by
  rw [Closed.closed] at h ⊢
  exact decide_eq_true (core ((f + e) * q) k f e R D R' D' hD hr (of_decide_eq_true h))

/-- controls: ε = 1/5 misses a tenth at rel 0 and catches it at rel 1/2 (decide); at rel 3/4 it is caught, through the theorem -/
theorem miss_zero : Near.rule 1 5 11 10 0 1 = false := by decide
theorem catch_half : Near.rule 1 5 11 10 1 2 = true := by decide
theorem catch_three_quarters : Near.rule 1 5 11 10 3 4 = true :=
  larger_rel 1 5 11 10 1 2 3 4 (by decide) (by decide) catch_half

end RelMono

/-! v0+73 · KMono: a looser check is never harder to catch. In closed form the rule is P·q·D ≤ k·S with P = f + e, S = f·D + e·R.
Given 0 < q and k·q′ ≤ k′·q (K′ ≥ K): q·(P·q′·D) = q′·(P·q·D) ≤ q′·(k·S) = (k·q′)·S ≤ (k′·q)·S = q·(k′·S), and q cancels.
0 < q is needed (KnownBad74). -/
namespace KMono

theorem core (P q q' D k k' S : Nat) (hq : 0 < q) (hk : k * q' ≤ k' * q)
    (h : P * q * D ≤ k * S) : P * q' * D ≤ k' * S := by
  have a1 : q * (P * q' * D) = q' * (P * q * D) := by
    rw [Mono.massoc P q' D, Mono.massoc P q D, ← Mono.massoc q P (q' * D), ← Mono.massoc q' P (q * D), Nat.mul_comm q P, Nat.mul_comm q' P,
        Mono.massoc P q (q' * D), Mono.massoc P q' (q * D), ← Mono.massoc q q' D, ← Mono.massoc q' q D, Nat.mul_comm q q']
  have a2 : q' * (k * S) = k * q' * S := by rw [← Mono.massoc q' k S, Nat.mul_comm q' k]
  have a3 : k' * q * S = q * (k' * S) := by rw [Nat.mul_comm k' q, Mono.massoc q k' S]
  have h1 : q' * (P * q * D) ≤ q' * (k * S) := Nat.mul_le_mul_left q' h
  have h2 : k * q' * S ≤ k' * q * S := Nat.mul_le_mul_right S hk
  have h3 : q * (P * q' * D) ≤ q * (k' * S) := by
    rw [a1, ← a3]; exact Nat.le_trans (a2 ▸ h1) h2
  exact Nat.le_of_mul_le_mul_left h3 hq
theorem looser (e f k q R D k' q' : Nat) (hq : 0 < q) (hk : k * q' ≤ k' * q)
    (h : Near.rule e f k q R D = true) : Near.rule e f k' q' R D = true := by
  rw [Closed.closed] at h ⊢
  exact decide_eq_true (core (f + e) q q' D k k' (f * D + e * R) hq hk (of_decide_eq_true h))

/-- control: a tenth too loose is caught at ε = 1/5, rel = 1/2, so a quarter too loose is too (11·4 ≤ 5·10), through the theorem -/
theorem quarter_caught : Near.rule 1 5 5 4 1 2 = true :=
  looser 1 5 11 10 1 2 5 4 (by decide) (by decide) RelMono.catch_half

end KMono

/-! v0+74 · Triple: the three monotonicities together. Caught at (ε, rel, K) ⇒ caught at every (ε′ ≤ ε, rel′ ≥ rel, K′ ≥ K).
Composed, in order: Mono (ε down; needs 0 < f and R < D), RelMono (rel up; needs 0 < D, which R < D gives), KMono (K up; needs 0 < q).
With rel above 1 a smaller ε can lose the catch (KnownBad75), so R < D stays a hypothesis. -/
namespace Triple

theorem caught (e f k q R D e' f' k' q' R' D' : Nat) (hf : 0 < f) (hR : R < D) (hq : 0 < q)
    (he : e' * f ≤ e * f') (hr : R * D' ≤ R' * D) (hk : k * q' ≤ k' * q)
    (h : Near.rule e f k q R D = true) : Near.rule e' f' k' q' R' D' = true :=
  KMono.looser e' f' k q R' D' k' q' hq hk
    (RelMono.larger_rel e' f' k q R D R' D' (Nat.lt_of_le_of_lt (Nat.zero_le R) hR) hr
      (Mono.smaller_catches e f e' f' k q R D hf hR he h))

/-- control: a quarter too loose is caught at ε = 1/10, rel = 3/4, from the tenth at ε = 1/5, rel = 1/2, through the theorem
(1·5 ≤ 1·10, 1·4 ≤ 3·2, 11·4 ≤ 5·10), not by decide on the goal -/
theorem quarter_tenth_three_quarters : Near.rule 1 10 5 4 3 4 = true :=
  caught 1 5 11 10 1 2 1 10 5 4 3 4 (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) RelMono.catch_half

end Triple

/-! v0+75 · MonoRev: the mirror of Mono. In P = q·D, Q = k·R, A = k·D the rule is f·P + e·P ≤ f·A + e·Q: P against a weighted mean
of A and Q, with Q's weight growing with ε. When rel > 1 (D < R), A ≤ Q, so a larger ε moves the mean up and never catches less:
a smaller ε never catches more. Mono.core does the work with the roles swapped (weights e′, f′ on Q, A); when e′ = 0 the rule at
ε′ reads P ≤ A directly. 0 < f′ is needed (KnownBad76). -/
namespace MonoRev

theorem larger_catches (e f e' f' k q R D : Nat) (hf' : 0 < f') (hR : D < R) (he : e' * f ≤ e * f')
    (h : Near.rule e' f' k q R D = true) : Near.rule e f k q R D = true := by
  unfold Near.rule at *
  have h0 := of_decide_eq_true h
  apply decide_eq_true
  have n1 : ∀ x : Nat, (x * q) * D = x * (q * D) := fun x => Mono.massoc x q D
  have n2 : ∀ x : Nat, x * k * D = x * (k * D) := fun x => Mono.massoc x k D
  have n3 : ∀ x : Nat, x * k * R = x * (k * R) := fun x => Mono.massoc x k R
  rw [n1, n2, n3, Mono.rdist] at h0
  rw [n1, n2, n3, Mono.rdist]
  have hAQ : k * D ≤ k * R := Nat.mul_le_mul_left k (Nat.le_of_lt hR)
  cases e' with
  | zero =>
    rw [Nat.zero_mul, Nat.zero_mul, Nat.add_zero, Nat.add_zero] at h0
    have hPA : q * D ≤ k * D := Nat.le_of_mul_le_mul_left h0 hf'
    exact Nat.add_le_add (Nat.mul_le_mul_left f hPA) (Nat.mul_le_mul_left e (Nat.le_trans hPA hAQ))
  | succ m =>
    have h1 : (m + 1) * (q * D) + f' * (q * D) ≤ (m + 1) * (k * R) + f' * (k * D) := by
      rw [Nat.add_comm ((m + 1) * (q * D)), Nat.add_comm ((m + 1) * (k * R))]; exact h0
    have he1 : f * (m + 1) ≤ f' * e := by rw [Nat.mul_comm f, Nat.mul_comm f']; exact he
    have h2 := Mono.core f' (m + 1) f e (q * D) (k * D) (k * R) (Nat.succ_pos m) hAQ he1 h1
    rw [Nat.add_comm (e * (q * D)), Nat.add_comm (e * (k * R))] at h2
    exact h2

/-- controls: at rel = 2, K = 3/4 is caught at ε = 1 and missed at ε = 0 (decide); caught at ε = 2 from ε = 1 through the theorem -/
theorem caught_one : Near.rule 1 1 3 4 2 1 = true := by decide
theorem missed_zero : Near.rule 0 1 3 4 2 1 = false := by decide
theorem caught_two : Near.rule 2 1 3 4 2 1 = true :=
  larger_catches 2 1 1 1 3 4 2 1 (by decide) (by decide) (by decide) caught_one

end MonoRev

/-! v0+76 · RelOne: at rel = 1 (R = D), ε doesn't matter. Both sides carry the factor (f + e)·R:
(f + e)·q·R ≤ f·k·R + e·k·R = (f + e)·(k·R), so for 0 < f + e and 0 < R the rule is exactly q ≤ k.
With f + e = 0 or R = 0 every side is 0 and the rule reads true whatever q and k are (KnownBad77). -/
namespace RelOne

theorem eq (e f k q R : Nat) (hfe : 0 < f + e) (hR : 0 < R) : Near.rule e f k q R R = decide (q ≤ k) := by
  unfold Near.rule
  have hl : (f + e) * q * R = (f + e) * (q * R) := Mono.massoc (f + e) q R
  have hr : f * k * R + e * k * R = (f + e) * (k * R) := by rw [Mono.massoc f k R, Mono.massoc e k R, Mono.rdist]
  rw [hl, hr]
  by_cases hqk : q ≤ k
  · rw [decide_eq_true hqk]
    exact decide_eq_true (Nat.mul_le_mul_left (f + e) (Nat.mul_le_mul_right R hqk))
  · rw [decide_eq_false hqk]
    apply decide_eq_false
    intro h
    have h1 : q * R ≤ k * R := Nat.le_of_mul_le_mul_left h hfe
    rw [Nat.mul_comm q R, Nat.mul_comm k R] at h1
    exact hqk (Nat.le_of_mul_le_mul_left h1 hR)

theorem eq_f (e f k q R : Nat) (hf : 0 < f) (hR : 0 < R) : Near.rule e f k q R R = decide (q ≤ k) :=
  eq e f k q R (Nat.lt_of_lt_of_le hf (Nat.le_add_right f e)) hR

/-- controls through the theorem, not by decide on the rule -/
theorem caught : Near.rule 1 5 5 4 3 3 = true := (eq_f 1 5 5 4 3 (by decide) (by decide)).trans (by decide)
theorem missed : Near.rule 1 5 4 5 3 3 = false := (eq_f 1 5 4 5 3 (by decide) (by decide)).trans (by decide)

end RelOne

/-! v0+77 · Hinge: rel = 1 is the hinge. For 0 < f and R ≤ D (equality allowed), a smaller ε never catches less.
R < D is Mono. R = D: with R = 0 every side is 0 and the rule is true; with 0 < R, RelOne turns the caught rule into q ≤ k,
and q ≤ k makes the rule true at any ε (`up`, which needs no positivity). Nothing is needed of f′. -/
namespace Hinge

theorem up (e f k q R : Nat) (hqk : q ≤ k) : Near.rule e f k q R R = true := by
  unfold Near.rule
  have hl : (f + e) * q * R = (f + e) * (q * R) := Mono.massoc (f + e) q R
  have hr : f * k * R + e * k * R = (f + e) * (k * R) := by rw [Mono.massoc f k R, Mono.massoc e k R, Mono.rdist]
  rw [hl, hr]
  exact decide_eq_true (Nat.mul_le_mul_left (f + e) (Nat.mul_le_mul_right R hqk))

theorem le (e f e' f' k q R D : Nat) (hf : 0 < f) (hRD : R ≤ D) (he : e' * f ≤ e * f')
    (h : Near.rule e f k q R D = true) : Near.rule e' f' k q R D = true := by
  cases Nat.lt_or_eq_of_le hRD with
  | inl hlt => exact Mono.smaller_catches e f e' f' k q R D hf hlt he h
  | inr heq =>
    subst heq
    cases Nat.eq_zero_or_pos R with
    | inl h0 =>
      subst h0
      unfold Near.rule
      rw [Nat.mul_zero]
      exact decide_eq_true (Nat.zero_le _)
    | inr hpos =>
      rw [RelOne.eq e f k q R (Nat.lt_of_lt_of_le hf (Nat.le_add_right f e)) hpos] at h
      exact up e' f' k q R (of_decide_eq_true h)

/-- controls at R = D = 3: K = 5/4 caught at ε = 1 and ε = 1/5, K = 4/5 missed at both (RelOne); and the hinge from ε = 1 to ε = 1/5 -/
theorem caught_one : Near.rule 1 1 5 4 3 3 = true := (RelOne.eq_f 1 1 5 4 3 (by decide) (by decide)).trans (by decide)
theorem missed_one : Near.rule 1 1 4 5 3 3 = false := (RelOne.eq_f 1 1 4 5 3 (by decide) (by decide)).trans (by decide)
theorem missed_fifth : Near.rule 1 5 4 5 3 3 = false := (RelOne.eq_f 1 5 4 5 3 (by decide) (by decide)).trans (by decide)
theorem caught_fifth : Near.rule 1 5 5 4 3 3 = true := le 1 1 1 5 5 4 3 3 (by decide) (by decide) (by decide) caught_one

end Hinge

/-! v0+78 · Triple2: the three monotonicities with the hinge. Triple (v0+74) needed R < D for the ε step; Hinge.le takes R ≤ D.
For 0 < f, R ≤ D, 0 < D, 0 < q: caught at (ε, rel, K) ⇒ caught at every (ε′ ≤ ε, rel′ ≥ rel, K′ ≥ K). 0 < D can't be dropped,
nor 0 < q (KnownBad79). -/
namespace Triple2

theorem caught (e f k q R D e' f' k' q' R' D' : Nat) (hf : 0 < f) (hRD : R ≤ D) (hD : 0 < D) (hq : 0 < q)
    (he : e' * f ≤ e * f') (hr : R * D' ≤ R' * D) (hk : k * q' ≤ k' * q)
    (h : Near.rule e f k q R D = true) : Near.rule e' f' k' q' R' D' = true :=
  KMono.looser e' f' k q R' D' k' q' hq hk
    (RelMono.larger_rel e' f' k q R D R' D' hD hr
      (Hinge.le e f e' f' k q R D hf hRD he h))

/-- control at R = D = 3: K = 5/4 caught at ε = 1 (RelOne), carried to ε = 1/5, rel = 1 (R′ = D′ = 1), K = 11/8 -/
theorem control : Near.rule 1 5 11 8 1 1 = true :=
  caught 1 1 5 4 3 3 1 5 11 8 1 1 (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) Hinge.caught_one


/-- v0+79 · the contrapositive: missed at the far point (ε′, rel′, K′) ⇒ missed at every near point (ε ≥ ε′, rel ≤ rel′, K ≤ K′),
under Triple2's conditions on the near point. If the near point were caught, `caught` would carry it to the far point. -/
theorem missed (e f k q R D e' f' k' q' R' D' : Nat) (hf : 0 < f) (hRD : R ≤ D) (hD : 0 < D) (hq : 0 < q)
    (he : e' * f ≤ e * f') (hr : R * D' ≤ R' * D) (hk : k * q' ≤ k' * q)
    (h : Near.rule e' f' k' q' R' D' = false) : Near.rule e f k q R D = false := by
  cases hc : Near.rule e f k q R D with
  | false => rfl
  | true =>
    have hcar := caught e f k q R D e' f' k' q' R' D' hf hRD hD hq he hr hk hc
    rw [h] at hcar
    exact absurd hcar (by decide)

/-- control at R = D = 3: K = 4/5 missed at ε = 1/5 carries to missed at ε = 1 -/
theorem missed_control : Near.rule 1 1 4 5 3 3 = false :=
  missed 1 1 4 5 3 3 1 5 4 5 3 3 (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) Hinge.missed_fifth

end Triple2

/-! v0+80 · Threshold: where the rule flips, exactly. With q·D ≤ k·R write k·R = q·D + B. If k ≤ q, q = k + d and the rule is
f·(d·D) ≤ e·B: catch exactly when ε = e/f reaches d·D / B. If q < k, the threshold's left side is 0 and the rule holds for every ε.
Without q·D ≤ k·R the floored k·R − q·D reads 0 and the form lies: KnownBad81. Proved without omega or propext, as Mono. -/
namespace Threshold
open Mono (massoc rdist cancel_add)

/-- floored subtraction, by induction (the core lemmas carry propext) -/
theorem add_sub_left : ∀ n m : Nat, n + m - n = m
  | 0, m => by rw [Nat.zero_add, Nat.sub_zero]
  | n + 1, m => by rw [Nat.succ_add, Nat.succ_sub_succ]; exact add_sub_left n m

theorem sub_zero_le : ∀ a b : Nat, a ≤ b → a - b = 0
  | 0, b, _ => Nat.zero_sub b
  | a + 1, 0, h => absurd h (Nat.not_succ_le_zero a)
  | a + 1, b + 1, h => by rw [Nat.succ_sub_succ]; exact sub_zero_le a b (Nat.le_of_succ_le_succ h)

theorem shuffle (a b x y : Nat) : (a + b + x ≤ a + (x + y)) ↔ b ≤ y := by
  rw [Nat.add_right_comm a b x, ← Nat.add_assoc a x y]
  refine ⟨fun h => cancel_add (a + x) ?_, fun h => Nat.add_le_add_left h _⟩
  rw [Nat.add_comm b, Nat.add_comm y]; exact h

theorem key (e f k q R D : Nat) (hQ : q * D ≤ k * R) :
    ((f + e) * q * D ≤ f * k * D + e * k * R) ↔ (f * ((q - k) * D) ≤ e * (k * R - q * D)) := by
  obtain ⟨B, hB⟩ := Nat.le.dest hQ
  rw [massoc (f + e) q D, rdist f e (q * D), massoc f k D, massoc e k R, ← hB, Nat.left_distrib e (q * D),
    add_sub_left]
  cases Nat.lt_or_ge q k with
  | inl hqk =>
    rw [sub_zero_le q k (Nat.le_of_lt hqk), Nat.zero_mul, Nat.mul_zero]
    refine ⟨fun _ => Nat.zero_le _, fun _ => ?_⟩
    exact Nat.add_le_add (Nat.mul_le_mul_left f (Nat.mul_le_mul_right D (Nat.le_of_lt hqk)))
      (Nat.le_add_right _ _)
  | inr hkq =>
    obtain ⟨d, rfl⟩ := Nat.le.dest hkq
    rw [add_sub_left, rdist k d D, Nat.left_distrib f (k * D) (d * D)]
    exact shuffle (f * (k * D)) (f * (d * D)) (e * (k * D + d * D)) (e * B)

theorem threshold (e f k q R D : Nat) (hQ : q * D ≤ k * R) :
    Near.rule e f k q R D = decide (f * ((q - k) * D) ≤ e * (k * R - q * D)) := by
  unfold Near.rule
  by_cases h : f * ((q - k) * D) ≤ e * (k * R - q * D)
  · rw [decide_eq_true h, decide_eq_true ((key e f k q R D hQ).2 h)]
  · rw [decide_eq_false h, decide_eq_false (fun h' => h ((key e f k q R D hQ).1 h'))]

/-- controls at R = 4, D = 3, K = 4/5: caught at ε = 3 with equality (60 = 60), missed at ε = 2, both through the theorem -/
theorem control_edge : Near.rule 3 1 4 5 4 3 = true := (threshold 3 1 4 5 4 3 (by decide)).trans (by decide)
theorem control_below : Near.rule 2 1 4 5 4 3 = false := (threshold 2 1 4 5 4 3 (by decide)).trans (by decide)

end Threshold

/-! v0+81 · Ceiling: the catch point as a ceiling. With B = k·R − q·D > 0 the rule catches exactly when
e ≥ ⌈f·(q − k)·D / B⌉ = (f·(q − k)·D + B − 1) / B. When q < k the floored q − k reads 0 and the ceiling is 0: caught at every e,
as Threshold says, so k ≤ q is not needed. These rest on propext: in this Lean (4.34) Nat division's own equation, Nat.div_eq,
does, so no statement about `/` proved here can avoid it. Threshold, which needs no division, stays axiom-free. -/
namespace Threshold
theorem add_sub_left_right (n : Nat) : n + 1 - 1 = n := by rw [Nat.add_comm n 1]; exact add_sub_left 1 n
end Threshold

namespace Ceiling

theorem ceil_iff (L B e : Nat) (hB : 0 < B) : L ≤ e * B ↔ (L + B - 1) / B ≤ e := by
  rw [Nat.div_le_iff_le_mul_add_pred hB, Nat.mul_comm B e]
  generalize e * B = m
  obtain ⟨b, rfl⟩ : ∃ b, B = b + 1 := ⟨B - 1, (Nat.succ_pred_eq_of_pos hB).symm⟩
  rw [← Nat.add_assoc, Threshold.add_sub_left_right (L + b), Nat.add_comm b 1, Threshold.add_sub_left 1 b]
  exact ⟨fun h => Nat.add_le_add_right h b, Mono.cancel_add b⟩

theorem catches (e f k q R D : Nat) (hlt : q * D < k * R) :
    Near.rule e f k q R D = decide ((f * ((q - k) * D) + (k * R - q * D) - 1) / (k * R - q * D) ≤ e) := by
  rw [Threshold.threshold e f k q R D (Nat.le_of_lt hlt)]
  have hB : 0 < k * R - q * D := Nat.sub_pos_of_lt hlt
  by_cases h : f * ((q - k) * D) ≤ e * (k * R - q * D)
  · rw [decide_eq_true h, decide_eq_true ((ceil_iff _ _ e hB).1 h)]
  · rw [decide_eq_false h, decide_eq_false (fun h' => h ((ceil_iff _ _ e hB).2 h'))]

/-- controls at f = 2, K = 4/5, R = 5, D = 3: B = 5, f·(q − k)·D = 6, ceiling 2: caught at e = 2, missed at e = 1 -/
theorem control_at : Near.rule 2 2 4 5 5 3 = true := (catches 2 2 4 5 5 3 (by decide)).trans (by decide)
theorem control_below : Near.rule 1 2 4 5 5 3 = false := (catches 1 2 4 5 5 3 (by decide)).trans (by decide)

end Ceiling

/-! v0+82 · Ceil: the ceiling without division, so it can be axiom-free. `search L B fuel c` returns c if L ≤ c·B, else searches
from c + 1 with one less fuel; the test is `Nat.ble` through `cond`, so no `if` and no Decidable rewriting. With B ≥ 1 the answer
is at most L, so `ceil L B = search L B L 0` has fuel enough. Ceiling (v0+81) states the same with `/` and rests on propext;
`agree` checks the two match on a range, by decide. -/
namespace Ceil

/-- the least c' ≥ c with L ≤ c'·B, looking at most `fuel` steps ahead -/
def search (L B : Nat) : Nat → Nat → Nat
  | 0, c => c
  | fuel + 1, c => cond (Nat.ble L (c * B)) c (search L B fuel (c + 1))

def ceil (L B : Nat) : Nat := search L B L 0

theorem search_spec (L B : Nat) : ∀ fuel c, L ≤ (c + fuel) * B →
    L ≤ search L B fuel c * B ∧ c ≤ search L B fuel c ∧
    ∀ c', c ≤ c' → c' < search L B fuel c → ¬ L ≤ c' * B
  | 0, c, h => ⟨h, Nat.le_refl c, fun _ h1 h2 => absurd (Nat.lt_of_le_of_lt h1 h2) (Nat.lt_irrefl c)⟩
  | fuel + 1, c, h => by
    cases hb : Nat.ble L (c * B) with
    | true =>
      have e : search L B (fuel + 1) c = c := by
        show cond (Nat.ble L (c * B)) c (search L B fuel (c + 1)) = c
        rw [hb]; rfl
      rw [e]
      exact ⟨Nat.le_of_ble_eq_true hb, Nat.le_refl c, fun _ h1 h2 => absurd (Nat.lt_of_le_of_lt h1 h2) (Nat.lt_irrefl c)⟩
    | false =>
      have e : search L B (fuel + 1) c = search L B fuel (c + 1) := by
        show cond (Nat.ble L (c * B)) c (search L B fuel (c + 1)) = search L B fuel (c + 1)
        rw [hb]; rfl
      have h' : L ≤ (c + 1 + fuel) * B := by rw [Nat.add_right_comm c 1 fuel]; exact h
      obtain ⟨h1, h2, h3⟩ := search_spec L B fuel (c + 1) h'
      rw [e]
      refine ⟨h1, Nat.le_of_succ_le h2, fun c' hc hlt => ?_⟩
      cases Nat.eq_or_lt_of_le hc with
      | inl heq =>
        rw [← heq]
        exact Nat.not_le_of_not_ble_eq_true (fun h0 => by rw [hb] at h0; exact Bool.noConfusion h0)
      | inr hlt' => exact h3 c' (Nat.succ_le_of_lt hlt') hlt

theorem ceil_iff (L B e : Nat) (hB : 0 < B) : L ≤ e * B ↔ ceil L B ≤ e := by
  have hfuel : L ≤ (0 + L) * B := by
    rw [Nat.zero_add]
    have h1 := Nat.mul_le_mul_left L hB
    rw [Nat.mul_one] at h1
    exact h1
  obtain ⟨h1, _, h3⟩ := search_spec L B L 0 hfuel
  constructor
  · intro h
    cases Nat.lt_or_ge e (ceil L B) with
    | inl hlt => exact absurd h (h3 e (Nat.zero_le e) hlt)
    | inr hge => exact hge
  · intro h
    exact Nat.le_trans h1 (Nat.mul_le_mul_right B h)

theorem catches (e f k q R D : Nat) (hlt : q * D < k * R) :
    Near.rule e f k q R D = decide (ceil (f * ((q - k) * D)) (k * R - q * D) ≤ e) := by
  rw [Threshold.threshold e f k q R D (Nat.le_of_lt hlt)]
  have hB : 0 < k * R - q * D := by
    obtain ⟨n, hn⟩ := Nat.le.dest hlt
    have hs : (q * D).succ + n = q * D + (1 + n) := by rw [Nat.succ_eq_add_one, Nat.add_assoc]
    rw [← hn, hs, Threshold.add_sub_left]
    exact Nat.le_add_right 1 n
  by_cases h : f * ((q - k) * D) ≤ e * (k * R - q * D)
  · rw [decide_eq_true h, decide_eq_true ((ceil_iff _ _ e hB).1 h)]
  · rw [decide_eq_false h, decide_eq_false (fun h' => h ((ceil_iff _ _ e hB).2 h'))]

/-- controls at f = 2, K = 4/5, R = 5, D = 3: B = 5, f·(q − k)·D = 6, ceiling 2 -/
theorem control_at : Near.rule 2 2 4 5 5 3 = true := (catches 2 2 4 5 5 3 (by decide)).trans (by decide)
theorem control_below : Near.rule 1 2 4 5 5 3 = false := (catches 1 2 4 5 5 3 (by decide)).trans (by decide)

/-- the division-free ceiling matches (L + B − 1) / B on a range, checked by evaluation -/
theorem agree : ∀ L, L < 60 → ∀ B, B < 12 → 0 < B → ceil L B = (L + B - 1) / B := by decide

end Ceil

/-! v0+83 · Ceil's order, from ceil_iff alone. A larger L never lowers the ceiling; a larger B never raises it. No axioms. -/
namespace Ceil   -- reopened: v0+82's block above is untouched

theorem mono_L (L L' B : Nat) (hB : 0 < B) (h : L ≤ L') : ceil L B ≤ ceil L' B := by
  have h1 : L' ≤ ceil L' B * B := (ceil_iff L' B (ceil L' B) hB).2 (Nat.le_refl _)
  exact (ceil_iff L B (ceil L' B) hB).1 (Nat.le_trans h h1)

theorem anti_B (L B B' : Nat) (hB : 0 < B) (h : B ≤ B') : ceil L B' ≤ ceil L B := by
  have h1 : L ≤ ceil L B * B := (ceil_iff L B (ceil L B) hB).2 (Nat.le_refl _)
  exact (ceil_iff L B' (ceil L B) (Nat.lt_of_lt_of_le hB h)).1 (Nat.le_trans h1 (Nat.mul_le_mul_left (ceil L B) h))

/-- controls: L from 3 to 4 at B = 2 keeps the ceiling at 2; B from 1 to 2 at L = 3 lowers it from 3 to 2 -/
theorem control_L : ceil 3 2 ≤ ceil 4 2 := mono_L 3 4 2 (by decide) (by decide)
theorem control_B : ceil 3 2 ≤ ceil 3 1 := anti_B 3 1 2 (by decide) (by decide)

end Ceil

/-! v0+84 · the ceiling of a sum, from ceil_iff alone: ceil (L + M) ≤ ceil L + ceil M ≤ ceil (L + M) + 1. No axioms. -/
namespace Ceil   -- reopened: the blocks above are untouched

theorem sum_le (L M B : Nat) (hB : 0 < B) : ceil (L + M) B ≤ ceil L B + ceil M B := by
  have h1 : L ≤ ceil L B * B := (ceil_iff L B _ hB).2 (Nat.le_refl _)
  have h2 : M ≤ ceil M B * B := (ceil_iff M B _ hB).2 (Nat.le_refl _)
  apply (ceil_iff (L + M) B _ hB).1
  rw [Mono.rdist]
  exact Nat.add_le_add h1 h2

theorem sum_ge (L M B : Nat) (hB : 0 < B) : ceil L B + ceil M B ≤ ceil (L + M) B + 1 := by
  have hc : L + M ≤ ceil (L + M) B * B := (ceil_iff _ B _ hB).2 (Nat.le_refl _)
  cases hL : ceil L B with
  | zero =>
    rw [Nat.zero_add]
    exact Nat.le_trans (mono_L M (L + M) B hB (Nat.le_add_left M L)) (Nat.le_succ _)
  | succ k =>
    have hk : ¬ L ≤ k * B := by
      intro h
      have h' := (ceil_iff L B k hB).1 h
      rw [hL] at h'
      exact Nat.not_succ_le_self k h'
    have hkB : k * B < L := Nat.lt_of_not_le hk
    have hkc : k < ceil (L + M) B := by
      cases Nat.lt_or_ge k (ceil (L + M) B) with
      | inl h => exact h
      | inr h => exact absurd (Nat.le_trans (Nat.le_add_right L M) (Nat.le_trans hc (Nat.mul_le_mul_right B h))) hk
    obtain ⟨j, hj⟩ := Nat.le.dest (Nat.le_of_lt hkc)
    have h3 : M + (k * B + 1) ≤ k * B + j * B := by
      rw [← Mono.rdist, hj]
      exact Nat.le_trans (Nat.add_le_add_left hkB M) (by rw [Nat.add_comm M L]; exact hc)
    have h4 : M + 1 ≤ j * B := by
      apply Mono.cancel_add (k * B)
      rw [Nat.add_comm (j * B) (k * B)]
      have e : M + 1 + k * B = M + (k * B + 1) := by rw [Nat.add_assoc, Nat.add_comm 1 (k * B)]
      rw [e]; exact h3
    have h6 : ceil M B ≤ j := (ceil_iff M B j hB).1 (Nat.le_of_succ_le h4)
    show k + 1 + ceil M B ≤ ceil (L + M) B + 1
    calc k + 1 + ceil M B ≤ k + 1 + j := Nat.add_le_add_left h6 _
      _ = k + j + 1 := Nat.add_right_comm k 1 j
      _ = ceil (L + M) B + 1 := by rw [hj]

/-- controls at B = 2: 1 + 1 has ceiling 1 and the parts 1 + 1 = 2, the lower bound's +1 used in full -/
theorem control_le : ceil (1 + 1) 2 ≤ ceil 1 2 + ceil 1 2 := sum_le 1 1 2 (by decide)
theorem control_ge : ceil 1 2 + ceil 1 2 ≤ ceil (1 + 1) 2 + 1 := sum_ge 1 1 2 (by decide)

end Ceil

/- v0+85 · scaling cancels. Both sides through ceil_iff: L ≤ c·B gives k·L ≤ c·(k·B), and back (k > 0 cancels). The upper bound
   multiplies L ≤ c·B by k. Nat.mul_assoc and Nat.mul_left_comm rest on propext here, so `assoc` and `swap` are proved again below. -/
namespace Ceil   -- reopened (v0+85): the blocks above are untouched

theorem assoc (a b c : Nat) : a * b * c = a * (b * c) := by
  induction c with
  | zero => rfl
  | succ c ih => rw [Nat.left_distrib, Nat.left_distrib, Nat.left_distrib, ih, Nat.mul_one, Nat.mul_one]

theorem swap (k c B : Nat) : k * (c * B) = c * (k * B) := by
  rw [← assoc, ← assoc, Nat.mul_comm k c]

theorem scale_cancel (k L B : Nat) (hk : 0 < k) (hB : 0 < B) : ceil (k * L) (k * B) = ceil L B := by
  have hkB : 0 < k * B := by
    have h := Nat.mul_le_mul_left k hB
    rw [Nat.mul_one] at h
    exact Nat.lt_of_lt_of_le hk h
  apply Nat.le_antisymm
  · apply (ceil_iff (k * L) (k * B) (ceil L B) hkB).mp
    have h := Nat.mul_le_mul_left k ((ceil_iff L B (ceil L B) hB).mpr (Nat.le_refl _))
    rw [swap] at h
    exact h
  · apply (ceil_iff L B _ hB).mp
    have h := (ceil_iff (k * L) (k * B) (ceil (k * L) (k * B)) hkB).mpr (Nat.le_refl _)
    rw [← swap] at h
    exact Nat.le_of_mul_le_mul_left h hk

theorem scale_le (k L B : Nat) (hB : 0 < B) : ceil (k * L) B ≤ k * ceil L B := by
  apply (ceil_iff (k * L) B (k * ceil L B) hB).mp
  have h := Nat.mul_le_mul_left k ((ceil_iff L B (ceil L B) hB).mpr (Nat.le_refl _))
  rw [← assoc] at h
  exact h

theorem control_cancel : ceil (2 * 3) (2 * 2) = ceil 3 2 := scale_cancel 2 3 2 (by decide) (by decide)
theorem control_scale : ceil (2 * 1) 2 ≤ 2 * ceil 1 2 := scale_le 2 1 2 (by decide)

end Ceil

/- v0+86 · the ceiling of a product. L ≤ a·B and M ≤ b·C multiply to L·M ≤ (a·B)(b·C), regrouped as (a·b)(B·C) with v0+85's assoc
   and swap, then ceil_iff. -/
namespace Ceil   -- reopened (v0+86): the blocks above are untouched

theorem regroup (a B b C : Nat) : a * B * (b * C) = a * b * (B * C) := by
  rw [assoc, swap B b C, ← assoc]

theorem mul_le (L M B C : Nat) (hB : 0 < B) (hC : 0 < C) : ceil (L * M) (B * C) ≤ ceil L B * ceil M C := by
  have hBC : 0 < B * C := by
    have h := Nat.mul_le_mul_left B hC
    rw [Nat.mul_one] at h
    exact Nat.lt_of_lt_of_le hB h
  apply (ceil_iff (L * M) (B * C) (ceil L B * ceil M C) hBC).mp
  have h := Nat.mul_le_mul ((ceil_iff L B (ceil L B) hB).mpr (Nat.le_refl _)) ((ceil_iff M C (ceil M C) hC).mpr (Nat.le_refl _))
  rw [regroup] at h
  exact h

theorem control_mul : ceil (3 * 3) (2 * 2) ≤ ceil 3 2 * ceil 3 2 := mul_le 3 3 2 2 (by decide) (by decide)

end Ceil
