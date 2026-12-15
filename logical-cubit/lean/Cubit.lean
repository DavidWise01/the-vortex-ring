/-
  Logical cubit · v0 · 2026-12-15
  The 7-qubit code at the bit level. Qubit j has column j+1 in binary (3 bits).
  One table serves as the X-checks and the Z-checks.
  Everything is finite, so `decide` checks it case by case in the kernel.
-/
namespace Cubit

/-- column of qubit j = the number j+1, bits (b0, b1, b2) -/
def col (j : Fin 7) : Bool × Bool × Bool :=
  match j.val with
  | 0 => (true, false, false)
  | 1 => (false, true, false)
  | 2 => (true, true, false)
  | 3 => (false, false, true)
  | 4 => (true, false, true)
  | 5 => (false, true, true)
  | _ => (true, true, true)

/-- row a of the check table, read at qubit j -/
def row (a : Fin 3) (j : Fin 7) : Bool :=
  match a.val with
  | 0 => (col j).1
  | 1 => (col j).2.1
  | _ => (col j).2.2

/-- parity (xor) of 7 bits -/
def par (f : Fin 7 → Bool) : Bool :=
  Bool.xor (f 0) (Bool.xor (f 1) (Bool.xor (f 2) (Bool.xor (f 3) (Bool.xor (f 4) (Bool.xor (f 5) (f 6))))))

/-- syndrome of an error pattern e -/
def syn (e : Fin 7 → Bool) : Bool × Bool × Bool :=
  (par (fun j => e j && row 0 j), par (fun j => e j && row 1 j), par (fun j => e j && row 2 j))

/-- the lookup: a syndrome names the qubit whose column it is -/
def decode (s : Bool × Bool × Bool) : Option (Fin 7) :=
  match s with
  | (true, false, false) => some 0
  | (false, true, false) => some 1
  | (true, true, false) => some 2
  | (false, false, true) => some 3
  | (true, false, true) => some 4
  | (false, true, true) => some 5
  | (true, true, true) => some 6
  | _ => none

def unit (i : Fin 7) : Fin 7 → Bool := fun j => decide (j = i)
def pair (i k : Fin 7) : Fin 7 → Bool := fun j => Bool.xor (decide (j = i)) (decide (j = k))

/-- what is left after the lookup applies its one fix -/
def resid (e : Fin 7 → Bool) : Fin 7 → Bool :=
  match decode (syn e) with
  | some q => fun j => Bool.xor (e j) (decide (j = q))
  | none => e

/-- L1: any two rows overlap on an even number of qubits, so every X-check commutes with every Z-check -/
theorem rows_orthogonal : ∀ a b : Fin 3, par (fun j => row a j && row b j) = false := by decide

/-- logical X (X on all 7) commutes with each Z-check: every row has even weight -/
theorem logical_commutes : ∀ a : Fin 3, par (fun j => row a j) = false := by decide

/-- logical X and logical Z overlap on 7 qubits, an odd number: they anticommute, so it is a real qubit -/
theorem logical_anticommutes : par (fun _ => true) = true := by decide

/-- L2a: the lookup sends each single error back to its own qubit -/
theorem decodes_every_single : ∀ i : Fin 7, decode (syn (unit i)) = some i := by decide

/-- ... so the residual of a single error is nothing at all -/
theorem single_cleared : ∀ i j : Fin 7, resid (unit i) j = false := by decide

/-- L2b: every 2-qubit error leaves a zero-syndrome, odd-weight word: a logical flip -/
theorem every_pair_flips : ∀ i k : Fin 7, i ≠ k →
    syn (resid (pair i k)) = (false, false, false) := by decide

theorem every_pair_is_logical : ∀ i k : Fin 7, i ≠ k → par (resid (pair i k)) = true := by decide

/-- palm: 4 digits, one check over all 4. Every single error gives the same syndrome. -/
def psyn (e : Fin 4 → Bool) : Bool :=
  Bool.xor (e 0) (Bool.xor (e 1) (Bool.xor (e 2) (e 3)))

theorem palm_cannot_tell : ∀ i k : Fin 4, psyn (fun j => decide (j = i)) = psyn (fun j => decide (j = k)) := by decide

end Cubit
