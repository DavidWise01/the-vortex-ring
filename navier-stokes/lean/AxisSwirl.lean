/-!
# Axis swirl, v0 (2026-12-10)

The axis is the line x = 0, y = 0. Heights are z = 1, 2, 3, ... with no top.
The flow swirls around the axis (the toroidal direction) and moves in r and z
(the poloidal directions). Everything is discrete and in whole numbers:
radial index `i` is the distance from the axis (i = 0 is the axis itself),
height index `j` is the level (j ≥ 1).

Γ = r · u_θ is the circulation (per 2π) of the ring at radius r.
Γ² is the only way the swirl pushes on the up-and-down flow.

This file replaces three conditions that an earlier file left as `True`
(divergence-free, pressure-coupled, energy-bounded) with one condition that
can fail. It claims nothing about smooth solutions of the Navier–Stokes
equations. It is bookkeeping that any axisymmetric flow must obey.
-/

namespace AxisSwirl

/-- A field on the (radius, height) grid. -/
abbrev Field := Nat → Nat → Int

/-- Circulation of the ring at radius `r` with swirl speed `u`. -/
def circ (r u : Int) : Int := r * u

/-- Γ² at grid point (i, j): radius i, swirl from the field `uθ`. -/
def gammaSq (uθ : Field) (i j : Nat) : Int := circ i (uθ i j) * circ i (uθ i j)

/-! ## T1. On the axis there is no circulation, at every height. -/

theorem T1_axis_no_circulation (u : Int) : circ 0 u = 0 := by
  simp [circ]

theorem T1_axis_gammaSq_zero (uθ : Field) : ∀ j, 1 ≤ j → gammaSq uθ 0 j = 0 := by
  intro j _
  simp [gammaSq, circ]

/-! ## T2. Centrifugal identity, cross-multiplied.
Where r ≠ 0 this is u²/r = Γ²/r³: the outward push of the spin, written with Γ. -/

theorem T2_centrifugal (r u : Int) :
    circ r u * circ r u * r = (u * u) * (r * r * r) := by
  simp only [circ, Int.mul_comm, Int.mul_left_comm]

/-! ## T3. Continuity (divergence-free), r-weighted fluxes.
`Fr i j` is the radial flux through the inner face of cell (i, j) (already times r),
`Fz i j` is the vertical flux through its bottom face (already times r).
A cell is balanced when what comes in equals what goes out. -/

def cellDiv (Fr Fz : Field) (i j : Nat) : Int :=
  (Fr (i + 1) j - Fr i j) + (Fz i (j + 1) - Fz i j)

def DivFree (Fr Fz : Field) : Prop := ∀ i j, 1 ≤ j → cellDiv Fr Fz i j = 0

/-- Fluxes made from a stream function ψ. -/
def streamFr (ψ : Field) : Field := fun i j => -(ψ i (j + 1) - ψ i j)
def streamFz (ψ : Field) : Field := fun i j => ψ (i + 1) j - ψ i j

theorem T3_stream_flow_divergence_free (ψ : Field) : DivFree (streamFr ψ) (streamFz ψ) := by
  intro i j _
  simp only [cellDiv, streamFr, streamFz]
  omega

/-! ## T4. The condition is not vacuous: one flow fails it, one passes it. -/

/-- A flow that only rises, faster at every level: each cell gains fluid. -/
def risingFz : Field := fun _ j => (j : Int)
def zeroField : Field := fun _ _ => 0

theorem T4_refutable : ¬ DivFree zeroField risingFz := by
  intro h
  have := h 0 1 (Nat.le_refl 1)
  simp [cellDiv, zeroField, risingFz] at this

theorem T4_satisfiable : DivFree (streamFr zeroField) (streamFz zeroField) :=
  T3_stream_flow_divergence_free zeroField

/-! ## T5. Swirl does not enter continuity.
An axisymmetric flow is (radial flux, vertical flux, swirl). Changing the swirl
never changes whether the flow is divergence-free. -/

structure AxiFlow where
  Fr : Field
  Fz : Field
  uθ : Field

def AxiFlow.divFree (f : AxiFlow) : Prop := DivFree f.Fr f.Fz

theorem T5_swirl_free (f : AxiFlow) (g : Field) :
    f.divFree ↔ ({ f with uθ := g } : AxiFlow).divFree := Iff.rfl

/-! ## The swirl push.
S(i, j) = Γ²(i, j+1) − Γ²(i, j). In the real equations the push on the meridional
flow is ∂z(Γ²)/r⁴; this is its numerator on the grid. -/

def push (uθ : Field) (i j : Nat) : Int := gammaSq uθ i (j + 1) - gammaSq uθ i j

/-! ## T6. The axis itself never pushes, at any height. -/

theorem T6_axis_never_pushes (uθ : Field) : ∀ j, 1 ≤ j → push uθ 0 j = 0 := by
  intro j _
  simp [push, gammaSq, circ]

/-! ## T7. Spin that does not change with height does not push. -/

theorem T7_uniform_spin_no_push (uθ : Field) (i : Nat)
    (h : ∀ j, uθ i (j + 1) = uθ i j) : ∀ j, 1 ≤ j → push uθ i j = 0 := by
  intro j _
  simp [push, gammaSq, h j]

/-! ## T8. The push is blind to the direction of spin (the ^2 at work). -/

theorem T8_direction_blind (uθ : Field) (i j : Nat) :
    push (fun a b => -(uθ a b)) i j = push uθ i j := by
  simp [push, gammaSq, circ, Int.mul_neg, Int.neg_mul, Int.neg_neg]

/-! A witness that the push is real: spin that grows with height pushes. -/

def spinUp : Field := fun _ j => (j : Int)

theorem witness_spin_up_pushes : push spinUp 1 1 = 3 := by decide

/-! ## T9. A ring of n equal samples around the axis carries n · Γ. -/

def ringSum (n : Nat) (r u : Int) : Int :=
  match n with
  | 0 => 0
  | k + 1 => circ r u + ringSum k r u

theorem T9_ring_circulation (n : Nat) (r u : Int) : ringSum n r u = n * circ r u := by
  induction n with
  | zero => simp [ringSum]
  | succ k ih =>
    simp only [ringSum, ih]
    push_cast
    simp [Int.add_mul, Int.add_comm]

end AxisSwirl

/-!
# v0+1 (2026-12-10): time, friction, and the periodic box
Appended. Nothing above this line was changed.

Time moves in ticks. Without friction, the water is lifted one cell per tick and
Γ goes with it (T10, T11). Friction is one step of the discrete heat rule along the
height, written times 4 so it stays in whole numbers: new = below + 2·here + above
(this is ν·Δt/Δz² = 1/4, the largest stable step). It never makes a new peak (T13),
leaves uniform spin alone (T14), and can only lower the Γ² energy (T12, T15).
The periodic box is the other "torus": every side wraps. On any integer grid,
the divergence of a curl is zero (T16), so flows made from a vector potential
always balance, periodic or not.
-/

namespace AxisSwirl

/-! ## T10. Without friction, Γ rides with the water. -/

/-- One tick: everything moves up one cell; nothing comes in at the bottom. -/
def lift (G : Field) : Field := fun i j =>
  match j with
  | 0 => 0
  | j + 1 => G i j

def evolve (G : Field) : Nat → Field
  | 0 => G
  | n + 1 => lift (evolve G n)

theorem T10_gamma_rides_with_the_water (G : Field) :
    ∀ n i j, evolve G n i (j + n) = G i j := by
  intro n
  induction n with
  | zero => intro i j; rfl
  | succ k ih =>
    intro i j
    show lift (evolve G k) i (j + k + 1) = G i j
    simp only [lift]
    exact ih i j

theorem T11_gamma_squared_rides_too (G : Field) (n i j : Nat) :
    evolve G n i (j + n) * evolve G n i (j + n) = G i j * G i j := by
  rw [T10_gamma_rides_with_the_water]

/-! ## Friction: one heat step along the height, written ×4. -/

def smooth (G : Field) (i j : Nat) : Int :=
  G i (j - 1) + G i j + G i j + G i (j + 1)

/-! ## T12. The leak identity, and why friction can only lose Γ² energy. -/

theorem T12_leak_identity (a b c : Int) :
    4 * (a*a + b*b + b*b + c*c) - (a + b + b + c) * (a + b + b + c)
      = 2 * ((a - b) * (a - b)) + 2 * ((b - c) * (b - c)) + (a - c) * (a - c) := by
  simp only [Int.add_mul, Int.mul_add, Int.sub_mul, Int.mul_sub,
    Int.mul_comm b a, Int.mul_comm c a, Int.mul_comm c b]
  omega

/-- A square is never negative (proved here; core Lean 4.34 has no lemma by this name). -/
theorem square_nonneg (t : Int) : 0 ≤ t * t := by
  rcases Int.le_total 0 t with h | h
  · exact Int.mul_nonneg h h
  · have := Int.mul_nonneg (Int.neg_nonneg_of_nonpos h) (Int.neg_nonneg_of_nonpos h)
    simpa [Int.neg_mul_neg] using this

theorem T12_leak_le (a b c : Int) :
    (a + b + b + c) * (a + b + b + c) ≤ 4 * (a*a + b*b + b*b + c*c) := by
  have h := T12_leak_identity a b c
  have h1 := square_nonneg (a - b)
  have h2 := square_nonneg (b - c)
  have h3 := square_nonneg (a - c)
  omega

/-! ## T13. Friction never makes a new peak or a new valley. -/

theorem T13_no_new_peak (G : Field) (i j : Nat) (M : Int)
    (h1 : G i (j - 1) ≤ M) (h2 : G i j ≤ M) (h3 : G i (j + 1) ≤ M) :
    smooth G i j ≤ 4 * M := by
  simp only [smooth]; omega

theorem T13_no_new_valley (G : Field) (i j : Nat) (m : Int)
    (h1 : m ≤ G i (j - 1)) (h2 : m ≤ G i j) (h3 : m ≤ G i (j + 1)) :
    4 * m ≤ smooth G i j := by
  simp only [smooth]; omega

/-! ## T14. Friction leaves uniform spin alone. -/

theorem T14_uniform_untouched (G : Field) (i j : Nat)
    (h1 : G i (j - 1) = G i j) (h3 : G i (j + 1) = G i j) :
    smooth G i j = 4 * G i j := by
  simp only [smooth]; omega

/-! ## T15. On a closed ring of 5 heights: friction keeps the total, loses energy. -/

def ring5 (a b c d e : Int) : List Int :=
  [e + a + a + b, a + b + b + c, b + c + c + d, c + d + d + e, d + e + e + a]

def sq (x : Int) : Int := x * x

theorem T15_total_kept (a b c d e : Int) :
    (ring5 a b c d e).foldl (· + ·) 0 = 4 * (a + b + c + d + e) := by
  simp only [ring5, List.foldl]; omega

theorem T15_energy_leaks (a b c d e : Int) :
    ((ring5 a b c d e).map sq).foldl (· + ·) 0
      ≤ 16 * (sq a + sq b + sq c + sq d + sq e) := by
  simp only [ring5, List.map, List.foldl, sq]
  have h1 := T12_leak_le e a b
  have h2 := T12_leak_le a b c
  have h3 := T12_leak_le b c d
  have h4 := T12_leak_le c d e
  have h5 := T12_leak_le d e a
  omega

/-- A spike leaks: peak 4 (×4 = 16) becomes 8, energy 16·16 = 256 becomes 96. -/
theorem T15_spike_witness :
    ring5 0 0 4 0 0 = [0, 4, 8, 4, 0] ∧
    ((ring5 0 0 4 0 0).map sq).foldl (· + ·) 0 = 96 := by decide

/-! ## T16. The periodic box: on any integer grid, div (curl A) = 0. -/

abbrev Grid3 := Int → Int → Int → Int

def dx (f : Grid3) : Grid3 := fun x y z => f (x + 1) y z - f x y z
def dy (f : Grid3) : Grid3 := fun x y z => f x (y + 1) z - f x y z
def dz (f : Grid3) : Grid3 := fun x y z => f x y (z + 1) - f x y z

def curlX (Ay Az : Grid3) : Grid3 := fun x y z => dy Az x y z - dz Ay x y z
def curlY (Ax Az : Grid3) : Grid3 := fun x y z => dz Ax x y z - dx Az x y z
def curlZ (Ax Ay : Grid3) : Grid3 := fun x y z => dx Ay x y z - dy Ax x y z

def div3 (F G H : Grid3) : Grid3 := fun x y z => dx F x y z + dy G x y z + dz H x y z

theorem T16_div_curl_zero (Ax Ay Az : Grid3) (x y z : Int) :
    div3 (curlX Ay Az) (curlY Ax Az) (curlZ Ax Ay) x y z = 0 := by
  simp only [div3, curlX, curlY, curlZ, dx, dy, dz]
  omega

/-- Periodic in x with period n stays periodic after taking a difference. -/
theorem T16_periodic_kept (f : Grid3) (n : Int) (hx : ∀ x y z, f (x + n) y z = f x y z) :
    ∀ x y z, dx f (x + n) y z = dx f x y z := by
  intro x y z
  simp only [dx]
  have h := hx (x + 1) y z
  rw [show x + n + 1 = x + 1 + n by omega, h, hx]

end AxisSwirl
