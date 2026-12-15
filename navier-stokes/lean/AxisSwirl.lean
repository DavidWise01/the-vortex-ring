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

/-!
# v0+2 (2026-12-10): friction across the radius, where 1/r lives
Appended. Nothing above this line was changed.

For the swirl Γ, friction across the radius is ν·(∂rr Γ − (1/r)·∂r Γ) = ν·r·∂r((1/r)·∂r Γ).
On a grid with radii i = 1, 2, 3, … and faces at i ± ½, one friction step at radius i is
  new = Γᵢ + κ·( wOut·(Γᵢ₊₁ − Γᵢ) − wIn·(Γᵢ − Γᵢ₋₁) ),   wIn = 2i/(2i−1),  wOut = 2i/(2i+1),
where κ = ν·Δt/Δr². The two pulls are NOT equal: the neighbour toward the axis pulls harder.
That inequality is the 1/r term, and it is why the axis is the hard place.
All statements are cross-multiplied so they stay in whole numbers.
-/

namespace AxisSwirl

/-! ## R1. Toward the axis pulls harder: wIn > 1 > wOut, at every radius i ≥ 1. -/

/-- Holds for every whole number i (the compiler flagged that `1 ≤ i` was never used);
the weights themselves only mean something for i ≥ 1. -/
theorem R1_inner_pulls_harder (i : Int) :
    (2*i - 1) < 2*i ∧ 2*i < (2*i + 1) := by
  constructor <;> omega

/-- wIn > wOut, cross-multiplied: 2i·(2i+1) > 2i·(2i−1). -/
theorem R1_in_beats_out (i : Int) (hi : 1 ≤ i) :
    (2*i) * (2*i - 1) < (2*i) * (2*i + 1) := by
  have h : 0 < 2*i := by omega
  exact Int.mul_lt_mul_of_pos_left (by omega) h

/-! ## R2. The largest safe step, κmax = 1/(wIn + wOut) = (4i² − 1)/(8i²),
is smallest right next to the axis (3/8 at i = 1) and stays below 1/2 everywhere. -/

theorem R2_safe_step_at_least_three_eighths (i : Int) (hi : 1 ≤ i) :
    3 * (8 * (i*i)) ≤ 8 * (4 * (i*i) - 1) := by
  have h : 1 ≤ i*i := by
    have := Int.mul_le_mul hi hi (by omega) (by omega); simpa using this
  omega

theorem R2_safe_step_below_one_half (i : Int) :
    2 * (4 * (i*i) - 1) < 8 * (i*i) := by
  omega

theorem R2_exactly_three_eighths_at_the_axis :
    (4 * (1*1) - 1 : Int) * 8 = 3 * (8 * (1*1)) := by decide

/-! ## R3. A friction step with non-negative weights that sum to at most 1 never makes a
new peak. Weights p/D (outer), q/D (inner), self (D − p − q)/D. -/

theorem R3_no_new_peak (p q D a b c M : Int) (hp : 0 ≤ p) (hq : 0 ≤ q) (hpq : p + q ≤ D)
    (ha : a ≤ M) (hb : b ≤ M) (hc : c ≤ M) :
    (D - p - q) * b + p * c + q * a ≤ D * M := by
  have h1 : (D - p - q) * b ≤ (D - p - q) * M := Int.mul_le_mul_of_nonneg_left hb (by omega)
  have h2 : p * c ≤ p * M := Int.mul_le_mul_of_nonneg_left hc hp
  have h3 : q * a ≤ q * M := Int.mul_le_mul_of_nonneg_left ha hq
  have e : (D - p - q) * M = D * M - p * M - q * M := by
    simp only [Int.sub_mul]
  omega

/-! ## R4. Witness: the step that is safe far from the axis (κ = 1/2) breaks next to it.
At i = 1, κ = 1/2 gives κ·wIn = 1, κ·wOut = 1/3, self weight −1/3. Times 3:
3·new = −Γ₁ + Γ₂ + 3·Γ₀. A lone bump (0, 1, 0) goes NEGATIVE: a new valley, positive swirl
turned negative, which real friction never does. With κ = 3/8 it stays put.
This is NOT a blow-up. Measured outside Lean (python, 3,000 steps): the scheme stays stable up
to κ ≈ 1/2, the same limit as plain heat diffusion. Next to the axis, κ between 3/8 and 1/2
is stable but loses the no-new-peak guarantee: that, not stability, is what 1/r costs here. -/

def stepHalf (g0 g1 g2 : Int) : Int := -g1 + g2 + 3*g0          -- 3 × new value, κ = 1/2
def stepSafe (g0 g1 g2 : Int) : Int := 3*g0 + 0*g1 + g2         -- 4 × new value, κ = 3/8

theorem R4_half_step_makes_a_new_valley : stepHalf 0 1 0 < 0 := by decide

theorem R4_safe_step_keeps_the_floor (g0 g1 g2 : Int) (h0 : 0 ≤ g0) (h2 : 0 ≤ g2) :
    0 ≤ stepSafe g0 g1 g2 := by
  simp only [stepSafe]; omega

end AxisSwirl

/-! ## v0+2 (2026-12-10) — `center_null`, with `S` defined
The page carried `axiom center_null : ∀ θ, S θ = 0 ↔ θ = 0` with `S` never defined,
under the comment "Center 000 is unique fixed point under 90° rotations".
Here `S` is defined as the quarter-turn's displacement on the integer grid,
and the line becomes a theorem — no axiom. -/
namespace CenterNull

/-- a quarter turn of the grid point (x, y) -/
def rot (p : Int × Int) : Int × Int := (-p.2, p.1)

/-- S p = how far the quarter turn moves p (zero means p does not move) -/
def S (p : Int × Int) : Int × Int := ((rot p).1 - p.1, (rot p).2 - p.2)

theorem center_null (p : Int × Int) : S p = (0, 0) ↔ p = (0, 0) := by
  obtain ⟨x, y⟩ := p
  show ((-y - x), (x - y)) = (0, 0) ↔ (x, y) = (0, 0)
  constructor
  · intro h
    have h1 : -y - x = 0 := congrArg Prod.fst h
    have h2 : x - y = 0 := congrArg Prod.snd h
    have hx : x = 0 := by omega
    have hy : y = 0 := by omega
    rw [hx, hy]
  · intro h
    have hx : x = 0 := congrArg Prod.fst h
    have hy : y = 0 := congrArg Prod.snd h
    rw [hx, hy]; rfl

/-- the same fact said as "the only fixed point of the quarter turn is the centre" -/
theorem center_is_the_only_fixed_point (p : Int × Int) : rot p = p ↔ p = (0, 0) := by
  obtain ⟨x, y⟩ := p
  show (-y, x) = (x, y) ↔ (x, y) = (0, 0)
  constructor
  · intro h
    have h1 : -y = x := congrArg Prod.fst h
    have h2 : x = y := congrArg Prod.snd h
    have hx : x = 0 := by omega
    have hy : y = 0 := by omega
    rw [hx, hy]
  · intro h
    have hx : x = 0 := congrArg Prod.fst h
    have hy : y = 0 := congrArg Prod.snd h
    rw [hx, hy]; rfl

end CenterNull

/-! ## v0+3 (2026-12-10) — friction across the radius AND up the height, together
Same grid step in r and z. Next to the axis the radial pulls are 2i/(2i−1) (inner) and 2i/(2i+1) (outer);
up and down each pull 1. A step κ makes no new peak exactly when the centre keeps a non-negative weight:
κ · (8i²/(4i²−1) + 2) ≤ 1, i.e. κ ≤ (4i²−1)/(16i²−2).
Measured, not proved here: the stability limit stays ≈ 1/4 (bounded at 0.2505, growing at 0.252).
The axis costs the no-new-peak guarantee between 3/14 and 1/4 — not stability. -/
namespace RadialAxial

/-- Q6: the two limits add like resistors in parallel, at every radius:
1/κ = 1/κ_radial + 1/κ_height, written over the common denominator 4i²−1 :
(16i² − 2) = 8i² + 2·(4i² − 1). -/
theorem parallel_rule (i : Int) : 16*(i*i) - 2 = 8*(i*i) + 2*(4*(i*i) - 1) := by omega

/-- Q1: at the first cell off the axis the safe step is exactly 3/14 -/
theorem three_fourteenths_at_the_axis : (4*1*1 - 1 : Int) * 14 = (16*1*1 - 2) * 3 := by decide

/-- Q3: 3/14 is safe at every radius (the axis is the tightest place) -/
theorem three_fourteenths_safe_everywhere (i : Int) (hi : 1 ≤ i) : 3*(16*(i*i) - 2) ≤ 14*(4*(i*i) - 1) := by
  have h : 1 ≤ i*i := by
    have := Int.mul_le_mul hi hi (by decide) (by omega); simpa using this
  omega

/-- Q2: the safe step is below 1/4 at every radius — the axis is felt everywhere, a little -/
theorem below_one_quarter (i : Int) : 4*(4*(i*i) - 1) < 1*(16*(i*i) - 2) := by omega

/-- one 2D step at the first cell (i = 1, axis value 0), scaled by 12, step 1/4:
12·new = −2c + 2·out + 3·up + 3·down -/
def stepQuarter (c out up dn : Int) : Int := -2*c + 2*out + 3*up + 3*dn
/-- the same at step 3/14, scaled by 42: the centre's weight is exactly 0 -/
def stepSafe (c out up dn : Int) : Int := 0*c + 6*out + 9*up + 9*dn

/-- Q5: the far-away step 1/4 next to the axis turns a spike into a dip below the floor -/
theorem quarter_step_makes_a_new_valley : stepQuarter 1 0 0 0 < 0 := by decide

/-- 3/14 keeps the floor: non-negative neighbours in, non-negative out.
No hypothesis on c is needed: at exactly 3/14 the centre's own weight is 0 (the compiler flagged it unused). -/
theorem safe_step_keeps_the_floor (c out up dn : Int) (h2 : 0 ≤ out) (h3 : 0 ≤ up) (h4 : 0 ≤ dn) :
    0 ≤ stepSafe c out up dn := by
  unfold stepSafe; omega

/-- 3/14 keeps the ceiling: neighbours ≤ M give ≤ 24·M. The weights are 18 (axis) + 6 + 9 + 9 = 42;
the axis is held at 0, so its 18 carry nothing, and 24·M ≤ 42·M for M ≥ 0. -/
theorem safe_step_keeps_the_ceiling (c out up dn M : Int) (h2 : out ≤ M) (h3 : up ≤ M) (h4 : dn ≤ M) :
    stepSafe c out up dn ≤ 24*M := by
  unfold stepSafe; omega

end RadialAxial

/-! ## v0+4 (2026-12-10) — uneven steps, and the water carrying itself
### Uneven steps. Δr across, Δz along, ρ = Δr/Δz = p/q, κ = νΔt/Δr². Each height neighbour pulls ρ².
At the first cell off the axis the safe step is κ = 3q²/(8q² + 6p²) = 3/(8 + 6ρ²). Scaled by D = 8q² + 6p²,
the step's weights are: axis 6q² (the axis holds 0), outward 2q², up 3p², down 3p², centre 0.
Measured, not proved: stability ≈ 1/(2 + 2ρ²), above the safe step for every ρ tried. -/
namespace Uneven

def D (p q : Int) : Int := 8*(q*q) + 6*(p*p)
/-- the scaled one-step update at the axis cell, at κ = 3q²/(8q² + 6p²) -/
def stepAxis (p q c out up dn : Int) : Int := 0*c + 2*(q*q)*out + 3*(p*p)*up + 3*(p*p)*dn

/-- U2/U1: the weights (axis included) add to exactly D, so the centre keeps weight D − D = 0 -/
theorem weights_fill_D (p q : Int) : 6*(q*q) + 2*(q*q) + 3*(p*p) + 3*(p*p) = D p q := by unfold D; omega

/-- no new dent: neighbours ≥ 0 give ≥ 0 -/
theorem keeps_the_floor (p q c out up dn : Int) (h2 : 0 ≤ out) (h3 : 0 ≤ up) (h4 : 0 ≤ dn) :
    0 ≤ stepAxis p q c out up dn := by
  have hq := AxisSwirl.square_nonneg q; have hp := AxisSwirl.square_nonneg p
  unfold stepAxis
  have a := Int.mul_nonneg (Int.mul_nonneg (by decide : (0:Int) ≤ 2) hq) h2
  have b := Int.mul_nonneg (Int.mul_nonneg (by decide : (0:Int) ≤ 3) hp) h3
  have c := Int.mul_nonneg (Int.mul_nonneg (by decide : (0:Int) ≤ 3) hp) h4
  omega

/-- no new peak: neighbours ≤ M (M ≥ 0) give ≤ D·M — the axis's 6q² share carries 0 -/
theorem keeps_the_ceiling (p q c out up dn M : Int) (hM : 0 ≤ M) (h2 : out ≤ M) (h3 : up ≤ M) (h4 : dn ≤ M) :
    stepAxis p q c out up dn ≤ D p q * M := by
  have hq := AxisSwirl.square_nonneg q; have hp := AxisSwirl.square_nonneg p
  unfold stepAxis D
  have a := Int.mul_le_mul_of_nonneg_left h2 (Int.mul_nonneg (by decide : (0:Int) ≤ 2) hq)
  have b := Int.mul_le_mul_of_nonneg_left h3 (Int.mul_nonneg (by decide : (0:Int) ≤ 3) hp)
  have c := Int.mul_le_mul_of_nonneg_left h4 (Int.mul_nonneg (by decide : (0:Int) ≤ 3) hp)
  have e := Int.mul_nonneg (Int.mul_nonneg (by decide : (0:Int) ≤ 6) hq) hM
  simp only [Int.add_mul, Int.mul_assoc] at *
  omega

/-- U3: tall cells (p = 0, no height pull) give back the radial-only 3/8: 3q²/(8q²) = 3/8 -/
theorem tall_cells_give_three_eighths (q : Int) : 3*(q*q) * 8 = 3 * D 0 q := by unfold D; omega

/-- ρ = 1 gives back 3/14 -/
theorem equal_steps_give_three_fourteenths : 3 * D 1 1 = 14 * 3 := by decide

end Uneven

/-! ### The water carrying itself — the nonlinear term u·∂u, on a ring (1D Burgers model).
Written the skew way, the energy it moves at cell i is u_i·(A_i + B_i) with
A_i = u_i(u_{i+1} − u_{i−1}) and B_i = u_{i+1}² − u_{i−1}². That equals F(u_i, u_{i+1}) − F(u_{i−1}, u_i)
with F(a, b) = a²b + ab², so around any closed ring it telescopes to exactly 0:
the carrying moves energy, it never makes or destroys any. Each piece alone does not. -/
namespace Carry

def F (a b : Int) : Int := a*a*b + a*b*b
/-- energy exchanged at one cell, skew form, between neighbours u (behind) and w (ahead) -/
def cell (u v w : Int) : Int := v*(v*(w-u)) + v*(w*w - u*u)
def plain (u v w : Int) : Int := v*(v*(w-u))

theorem cell_is_a_difference (u v w : Int) : cell u v w = F v w - F u v := by
  unfold cell F
  simp only [Int.mul_sub, Int.mul_comm, Int.mul_left_comm]
  omega

def tsum (f : Nat → Int) : Nat → Int
  | 0 => 0
  | n+1 => tsum f n + f n

theorem telescope (g : Nat → Int) (n : Nat) : tsum (fun i => g (i+1) - g i) n = g n - g 0 := by
  induction n with
  | zero => simp [tsum]
  | succ k ih => simp only [tsum, ih]; omega

theorem tsum_congr (f g : Nat → Int) (h : ∀ i, f i = g i) (n : Nat) : tsum f n = tsum g n := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [tsum, ih, h]

/-- N1: on ANY ring of n cells (u repeats every n), the skew carrying term makes no energy, exactly -/
theorem carrying_makes_no_energy (u : Nat → Int) (n : Nat) (hper : ∀ i, u (i + n) = u i) :
    tsum (fun i => cell (u i) (u (i+1)) (u (i+2))) n = 0 := by
  have h := tsum_congr (fun i => cell (u i) (u (i+1)) (u (i+2)))
    (fun i => F (u (i+1)) (u (i+1+1)) - F (u i) (u (i+1))) (fun i => cell_is_a_difference _ _ _) n
  rw [h, telescope (fun i => F (u i) (u (i+1))) n]
  have h0 := hper 0; have h1 := hper 1
  simp only [Nat.zero_add] at h0
  rw [show n + 1 = 1 + n by omega, h0, h1]; simp only [Nat.zero_add]; omega

/-- N2: the plain form alone is NOT energy-neutral: ring [1, 2, 0] gives −2 -/
theorem plain_form_leaks : plain 0 1 2 + plain 1 2 0 + plain 2 0 1 = -2 := by decide

end Carry

/-! ## v0+5 (2026-12-10) — the swirl carried around the axis, and shocks
### A given flow carries Γ inside the can, flux form.
ψ sits on cell corners. Radial face flux Fr i j = ψ i j − ψ i (j−1) (written ψ i (j+1) − ψ i j with a shift),
height face flux Fz i j = −(ψ i j − ψ (i−1) j). Then (1) no cell gains or loses volume — for ANY ψ —
and (2) the total swirl Σ (out − in) over every cell is 0 whenever the wall fluxes are 0, for ANY face values.
Measured, not proved here: upwind face values with dt·inflow ≤ cell volume make no new peak or dent. -/
namespace SwirlCarry
open Carry

theorem tsum_add (f g : Nat → Int) (n : Nat) : tsum (fun i => f i + g i) n = tsum f n + tsum g n := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [tsum, ih]; omega

theorem tsum_swap (f : Nat → Nat → Int) (n m : Nat) :
    tsum (fun j => tsum (fun i => f i j) n) m = tsum (fun i => tsum (fun j => f i j) m) n := by
  induction m with
  | zero =>
    simp only [tsum]
    induction n with
    | zero => rfl
    | succ k ih => simp only [tsum, ← ih]; omega
  | succ k ih =>
    simp only [tsum]
    rw [ih, ← tsum_add]

/-- S1: fluxes built from corner values of ψ leave every cell with zero net inflow, whatever ψ is -/
theorem nothing_piles_up (ψ : Nat → Nat → Int) (i j : Nat) :
    ((ψ (i+1) (j+1) - ψ (i+1) j) - (ψ i (j+1) - ψ i j))
      + ((-(ψ (i+1) (j+1) - ψ i (j+1))) - (-(ψ (i+1) j - ψ i j))) = 0 := by omega

/-- S2: flux form keeps the total, for ANY face values, when the four walls carry no flux.
Cell (i, j) changes by (Fr i j − Fr (i+1) j) + (Fz i j − Fz i (j+1)); summed over N × M cells: 0. -/
theorem flux_form_keeps_the_total (Fr Fz : Nat → Nat → Int) (N M : Nat)
    (hr0 : ∀ j, Fr 0 j = 0) (hrN : ∀ j, Fr N j = 0) (hz0 : ∀ i, Fz i 0 = 0) (hzM : ∀ i, Fz i M = 0) :
    tsum (fun j => tsum (fun i => (Fr i j - Fr (i+1) j) + (Fz i j - Fz i (j+1))) N) M = 0 := by
  have hx : ∀ j, tsum (fun i => Fr i j - Fr (i+1) j) N = 0 := by
    intro j
    have := telescope (fun i => - Fr i j) N
    have e := tsum_congr (fun i => Fr i j - Fr (i+1) j) (fun i => -Fr (i+1) j - -Fr i j) (by intro i; omega) N
    rw [e, this, hr0, hrN]; rfl
  have hz : ∀ i, tsum (fun j => Fz i j - Fz i (j+1)) M = 0 := by
    intro i
    have := telescope (fun j => - Fz i j) M
    have e := tsum_congr (fun j => Fz i j - Fz i (j+1)) (fun j => -Fz i (j+1) - -Fz i j) (by intro j; omega) M
    rw [e, this, hz0, hzM]; rfl
  have split : ∀ j, tsum (fun i => (Fr i j - Fr (i+1) j) + (Fz i j - Fz i (j+1))) N
      = tsum (fun i => Fr i j - Fr (i+1) j) N + tsum (fun i => Fz i j - Fz i (j+1)) N := fun j => tsum_add _ _ N
  rw [tsum_congr _ _ split M, tsum_add, tsum_congr _ _ hx M, tsum_swap (fun i j => Fz i j - Fz i (j+1)) N M,
      tsum_congr _ _ hz N]
  have z : ∀ k, tsum (fun _ => (0:Int)) k = 0 := by
    intro k; induction k with
    | zero => rfl
    | succ k ih => simp only [tsum, ih]; rfl
  rw [z, z]; rfl

/-- with ψ zero on every wall, the wall fluxes ARE zero, so the theorem above applies to the flow from ψ -/
theorem walls_carry_nothing (ψ : Nat → Nat → Int) (N : Nat) (h0 : ∀ j, ψ 0 j = 0) (hN : ∀ j, ψ N j = 0) :
    (∀ j, ψ 0 (j+1) - ψ 0 j = 0) ∧ (∀ j, ψ N (j+1) - ψ N j = 0) := by
  constructor <;> intro j <;> simp [h0, hN]

end SwirlCarry

/-! ### Shocks. Flux form on a ring keeps the total for ANY face fluxes (telescoping, as for the carrying term).
The non-flux upwind form u·Δu leaves a 1 → 0 step frozen: the cell ahead of the step never changes. -/
namespace Shock
open Carry

/-- any flux-form update on a ring of n cells keeps the total: Σ (F i − F (i+1)) = 0 when F n = F 0 -/
theorem ring_flux_form_keeps_the_total (F : Nat → Int) (n : Nat) (hper : F n = F 0) :
    tsum (fun i => F i - F (i+1)) n = 0 := by
  have e := tsum_congr (fun i => F i - F (i+1)) (fun i => -F (i+1) - -F i) (by intro i; omega) n
  rw [e, telescope (fun i => -F i) n, hper]; omega

/-- non-flux upwind step, scaled by 1/λ: new = u − u·(u − u_behind). Ahead of a 1 → 0 step (u = 0): stays 0 -/
def nonflux (behind u : Int) : Int := u - u*(u - behind)
theorem nonflux_freezes_the_step : nonflux 1 0 = 0 := by decide

/-- the flux form moves it: the cell ahead receives the face flux f(1)/... > 0 (scaled ×4: face flux 3, out 0) -/
def capture4 (a b : Int) : Int := (a*a + b*b) - 2*(max (if a < 0 then -a else a) (if b < 0 then -b else b))*(b - a)
theorem flux_form_moves_the_step : 0 < capture4 1 0 - capture4 0 0 := by decide

end Shock

/-! ## v0+6 (2026-12-10) — the 2D box result, proved for EVERY n×n wrapped box
The averaged carrying term J = J1 + J2 + J3 (×12h², integers) keeps enstrophy Σω·J = 0 and energy Σψ·J = 0.
Each cell's ω·J (and ψ·J) expands to 24 three-way products; slid to a standard position they fall into
12 shapes whose signs cancel. Sliding a sum around a wrapped box changes nothing, so the box total is 0.
The proof text below the infrastructure is GENERATED by scripts/gen_box_lean.py, not hand-written. -/
namespace Box2D
open Carry

/-- f wraps around an n×n box -/
def Per (n : Nat) (f : Nat → Nat → Int) : Prop := ∀ x y, f (x+n) y = f x y ∧ f x (y+n) = f x y

theorem tsum_sub (f g : Nat → Int) (n : Nat) : tsum (fun i => f i - g i) n = tsum f n - tsum g n := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [tsum, ih]; omega

/-- sliding a wrapped sum by one place changes nothing -/
theorem shift1 (g : Nat → Int) (n : Nat) (h : ∀ x, g (x+n) = g x) : tsum (fun i => g (i+1)) n = tsum g n := by
  have t := telescope g n
  rw [tsum_sub] at t
  have h0 := h 0; rw [Nat.zero_add] at h0
  omega

theorem shift (g : Nat → Int) (n : Nat) (h : ∀ x, g (x+n) = g x) (a : Nat) :
    tsum (fun i => g (i+a)) n = tsum g n := by
  induction a with
  | zero => rfl
  | succ k ih =>
    have s := shift1 (fun x => g (x+k)) n (by intro x; show g (x+n+k) = g (x+k); rw [Nat.add_right_comm]; exact h _)
    rw [← ih, ← s]
    exact tsum_congr _ _ (fun i => by rw [Nat.add_right_comm, Nat.add_assoc]) n

def tsum2 (n : Nat) (f : Nat → Nat → Int) : Int := tsum (fun j => tsum (fun i => f i j) n) n

theorem tsum2_congr {n : Nat} {f g : Nat → Nat → Int} (h : ∀ i j, f i j = g i j) : tsum2 n f = tsum2 n g := by
  unfold tsum2; exact tsum_congr _ _ (fun j => tsum_congr _ _ (fun i => h i j) n) n

theorem tsum2_add (n : Nat) (f g : Nat → Nat → Int) : tsum2 n (fun i j => f i j + g i j) = tsum2 n f + tsum2 n g := by
  unfold tsum2
  rw [tsum_congr _ _ (fun j => SwirlCarry.tsum_add (fun i => f i j) (fun i => g i j) n) n, SwirlCarry.tsum_add]

theorem tsum2_sub (n : Nat) (f g : Nat → Nat → Int) : tsum2 n (fun i j => f i j - g i j) = tsum2 n f - tsum2 n g := by
  unfold tsum2
  rw [tsum_congr _ _ (fun j => tsum_sub (fun i => f i j) (fun i => g i j) n) n, tsum_sub]

theorem shift2 (f : Nat → Nat → Int) (n : Nat) (hf : Per n f) (a b : Nat) :
    tsum2 n (fun i j => f (i+a) (j+b)) = tsum2 n f := by
  unfold tsum2
  rw [tsum_congr _ _ (fun j => shift (fun x => f x (j+b)) n (fun x => (hf x _).1) a) n]
  exact shift (fun y => tsum (fun i => f i y) n) n
    (fun y => tsum_congr _ _ (fun i => (hf i y).2) n) b

/-- a three-way product of fields read at fixed offsets -/
def T (f g h : Nat → Nat → Int) (q1 r1 q2 r2 q3 r3 : Nat) (x y : Nat) : Int :=
  f (x+q1) (y+r1) * (g (x+q2) (y+r2) * h (x+q3) (y+r3))

theorem per_T {n : Nat} {f g h : Nat → Nat → Int} (hf : Per n f) (hg : Per n g) (hh : Per n h)
    (q1 r1 q2 r2 q3 r3 : Nat) : Per n (T f g h q1 r1 q2 r2 q3 r3) := by
  intro x y; constructor
  · simp only [T]; rw [Nat.add_right_comm x n q1, Nat.add_right_comm x n q2, Nat.add_right_comm x n q3,
      (hf _ _).1, (hg _ _).1, (hh _ _).1]
  · simp only [T]; rw [Nat.add_right_comm y n r1, Nat.add_right_comm y n r2, Nat.add_right_comm y n r3,
      (hf _ _).2, (hg _ _).2, (hh _ _).2]

theorem shift2_T {n : Nat} {f g h : Nat → Nat → Int} (hf : Per n f) (hg : Per n g) (hh : Per n h)
    (q1 r1 q2 r2 q3 r3 a b : Nat) :
    tsum2 n (fun i j => T f g h q1 r1 q2 r2 q3 r3 (i+a) (j+b)) = tsum2 n (T f g h q1 r1 q2 r2 q3 r3) :=
  shift2 _ n (per_T hf hg hh _ _ _ _ _ _) a b

def EZ (w p : Nat → Nat → Int) (i j : Nat) : Int := w (i+1) (j+1) * (((p (i+2) (j+1) - p i (j+1)) * (w (i+1) (j+2) - w (i+1) j) - (p (i+1) (j+2) - p (i+1) j) * (w (i+2) (j+1) - w i (j+1))) + (p (i+2) (j+1) * (w (i+2) (j+2) - w (i+2) j) - p i (j+1) * (w i (j+2) - w i j) - p (i+1) (j+2) * (w (i+2) (j+2) - w i (j+2)) + p (i+1) j * (w (i+2) j - w i j)) + (w (i+1) (j+2) * (p (i+2) (j+2) - p i (j+2)) - w (i+1) j * (p (i+2) j - p i j) - w (i+2) (j+1) * (p (i+2) (j+2) - p (i+2) j) + w i (j+1) * (p i (j+2) - p i j)))

theorem EZ_expand (w p : Nat → Nat → Int) (i j : Nat) :
    EZ w p i j = T w p w 0 0 1 0 0 1 (i+1) (j+1) - T w p w 0 1 1 1 0 0 (i+1) (j+0) - T w p w 1 0 0 0 1 1 (i+0) (j+1) + T w p w 1 1 0 1 1 0 (i+0) (j+0) - T w p w 0 0 0 1 1 0 (i+1) (j+1) + T w p w 1 0 1 1 0 0 (i+0) (j+1) + T w p w 0 1 0 0 1 1 (i+1) (j+0) - T w p w 1 1 1 0 0 1 (i+0) (j+0) + T w p w 0 0 1 0 1 1 (i+1) (j+1) - T w p w 0 1 1 1 1 0 (i+1) (j+0) - T w p w 1 0 0 0 0 1 (i+0) (j+1) + T w p w 1 1 0 1 0 0 (i+0) (j+0) - T w p w 0 0 0 1 1 1 (i+1) (j+1) + T w p w 1 0 1 1 0 1 (i+0) (j+1) + T w p w 0 1 0 0 1 0 (i+1) (j+0) - T w p w 1 1 1 0 0 0 (i+0) (j+0) + T w w p 0 0 0 1 1 1 (i+1) (j+1) - T w w p 1 0 1 1 0 1 (i+0) (j+1) - T w w p 0 1 0 0 1 0 (i+1) (j+0) + T w w p 1 1 1 0 0 0 (i+0) (j+0) - T w w p 0 0 1 0 1 1 (i+1) (j+1) + T w w p 0 1 1 1 1 0 (i+1) (j+0) + T w w p 1 0 0 0 0 1 (i+0) (j+1) - T w w p 1 1 0 1 0 0 (i+0) (j+0) := by
  simp only [EZ, T, Int.mul_sub, Int.sub_mul, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero]
  omega

theorem EZ_box_total_is_zero (w p : Nat → Nat → Int) (n : Nat) (hw : Per n w) (hp : Per n p) :
    tsum2 n (EZ w p) = 0 := by
  rw [tsum2_congr (fun i j => EZ_expand w p i j)]
  simp only [tsum2_add, tsum2_sub, shift2_T hw hp hw, shift2_T hw hw hp]
  have c1 : tsum2 n (T w p w 0 0 0 1 1 1) = tsum2 n (T w p w 1 1 0 1 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c2 : tsum2 n (T w p w 1 0 1 1 0 1) = tsum2 n (T w p w 0 1 1 1 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c3 : tsum2 n (T w p w 0 1 0 0 1 0) = tsum2 n (T w p w 1 0 0 0 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c4 : tsum2 n (T w p w 1 1 1 0 0 0) = tsum2 n (T w p w 0 0 1 0 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c5 : tsum2 n (T w w p 0 0 0 1 1 1) = tsum2 n (T w p w 0 1 1 1 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c6 : tsum2 n (T w w p 1 0 1 1 0 1) = tsum2 n (T w p w 1 1 0 1 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c7 : tsum2 n (T w w p 0 1 0 0 1 0) = tsum2 n (T w p w 0 0 1 0 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c8 : tsum2 n (T w w p 1 1 1 0 0 0) = tsum2 n (T w p w 1 0 0 0 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c9 : tsum2 n (T w w p 0 0 1 0 1 1) = tsum2 n (T w p w 1 0 1 1 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c10 : tsum2 n (T w w p 0 1 1 1 1 0) = tsum2 n (T w p w 1 1 1 0 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c11 : tsum2 n (T w w p 1 0 0 0 0 1) = tsum2 n (T w p w 0 0 0 1 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c12 : tsum2 n (T w w p 1 1 0 1 0 0) = tsum2 n (T w p w 0 1 0 0 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  rw [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12]
  omega

def EK (w p : Nat → Nat → Int) (i j : Nat) : Int := p (i+1) (j+1) * (((p (i+2) (j+1) - p i (j+1)) * (w (i+1) (j+2) - w (i+1) j) - (p (i+1) (j+2) - p (i+1) j) * (w (i+2) (j+1) - w i (j+1))) + (p (i+2) (j+1) * (w (i+2) (j+2) - w (i+2) j) - p i (j+1) * (w i (j+2) - w i j) - p (i+1) (j+2) * (w (i+2) (j+2) - w i (j+2)) + p (i+1) j * (w (i+2) j - w i j)) + (w (i+1) (j+2) * (p (i+2) (j+2) - p i (j+2)) - w (i+1) j * (p (i+2) j - p i j) - w (i+2) (j+1) * (p (i+2) (j+2) - p (i+2) j) + w i (j+1) * (p i (j+2) - p i j)))

theorem EK_expand (w p : Nat → Nat → Int) (i j : Nat) :
    EK w p i j = T p p w 0 0 1 0 0 1 (i+1) (j+1) - T p p w 0 1 1 1 0 0 (i+1) (j+0) - T p p w 1 0 0 0 1 1 (i+0) (j+1) + T p p w 1 1 0 1 1 0 (i+0) (j+0) - T p p w 0 0 0 1 1 0 (i+1) (j+1) + T p p w 1 0 1 1 0 0 (i+0) (j+1) + T p p w 0 1 0 0 1 1 (i+1) (j+0) - T p p w 1 1 1 0 0 1 (i+0) (j+0) + T p p w 0 0 1 0 1 1 (i+1) (j+1) - T p p w 0 1 1 1 1 0 (i+1) (j+0) - T p p w 1 0 0 0 0 1 (i+0) (j+1) + T p p w 1 1 0 1 0 0 (i+0) (j+0) - T p p w 0 0 0 1 1 1 (i+1) (j+1) + T p p w 1 0 1 1 0 1 (i+0) (j+1) + T p p w 0 1 0 0 1 0 (i+1) (j+0) - T p p w 1 1 1 0 0 0 (i+0) (j+0) + T p w p 0 0 0 1 1 1 (i+1) (j+1) - T p w p 1 0 1 1 0 1 (i+0) (j+1) - T p w p 0 1 0 0 1 0 (i+1) (j+0) + T p w p 1 1 1 0 0 0 (i+0) (j+0) - T p w p 0 0 1 0 1 1 (i+1) (j+1) + T p w p 0 1 1 1 1 0 (i+1) (j+0) + T p w p 1 0 0 0 0 1 (i+0) (j+1) - T p w p 1 1 0 1 0 0 (i+0) (j+0) := by
  simp only [EK, T, Int.mul_sub, Int.sub_mul, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero]
  omega

theorem EK_box_total_is_zero (w p : Nat → Nat → Int) (n : Nat) (hw : Per n w) (hp : Per n p) :
    tsum2 n (EK w p) = 0 := by
  rw [tsum2_congr (fun i j => EK_expand w p i j)]
  simp only [tsum2_add, tsum2_sub, shift2_T hp hp hw, shift2_T hp hw hp]
  have c1 : tsum2 n (T p p w 0 0 1 0 1 1) = tsum2 n (T p p w 1 0 0 0 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c2 : tsum2 n (T p p w 0 1 1 1 1 0) = tsum2 n (T p p w 1 1 0 1 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c3 : tsum2 n (T p p w 1 0 0 0 0 1) = tsum2 n (T p p w 0 0 1 0 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c4 : tsum2 n (T p p w 1 1 0 1 0 0) = tsum2 n (T p p w 0 1 1 1 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c5 : tsum2 n (T p p w 0 0 0 1 1 1) = tsum2 n (T p p w 0 1 0 0 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c6 : tsum2 n (T p p w 1 0 1 1 0 1) = tsum2 n (T p p w 1 1 1 0 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c7 : tsum2 n (T p p w 0 1 0 0 1 0) = tsum2 n (T p p w 0 0 0 1 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c8 : tsum2 n (T p p w 1 1 1 0 0 0) = tsum2 n (T p p w 1 0 1 1 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c9 : tsum2 n (T p w p 0 0 1 0 1 1) = tsum2 n (T p w p 1 1 1 0 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c10 : tsum2 n (T p w p 0 1 1 1 1 0) = tsum2 n (T p w p 1 0 1 1 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c11 : tsum2 n (T p w p 1 0 0 0 0 1) = tsum2 n (T p w p 0 1 0 0 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c12 : tsum2 n (T p w p 1 1 0 1 0 0) = tsum2 n (T p w p 0 0 0 1 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  rw [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12]
  omega

def EZ2 (w p : Nat → Nat → Int) (i j : Nat) : Int := w (i+1) (j+1) * (p (i+2) (j+1) * (w (i+2) (j+2) - w (i+2) j) - p i (j+1) * (w i (j+2) - w i j) - p (i+1) (j+2) * (w (i+2) (j+2) - w i (j+2)) + p (i+1) j * (w (i+2) j - w i j))

theorem EZ2_expand (w p : Nat → Nat → Int) (i j : Nat) :
    EZ2 w p i j = T w p w 0 0 1 0 1 1 (i+1) (j+1) - T w p w 0 1 1 1 1 0 (i+1) (j+0) - T w p w 1 0 0 0 0 1 (i+0) (j+1) + T w p w 1 1 0 1 0 0 (i+0) (j+0) - T w p w 0 0 0 1 1 1 (i+1) (j+1) + T w p w 1 0 1 1 0 1 (i+0) (j+1) + T w p w 0 1 0 0 1 0 (i+1) (j+0) - T w p w 1 1 1 0 0 0 (i+0) (j+0) := by
  simp only [EZ2, T, Int.mul_sub, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero]
  omega

theorem EZ2_box_total_is_zero (w p : Nat → Nat → Int) (n : Nat) (hw : Per n w) (hp : Per n p) :
    tsum2 n (EZ2 w p) = 0 := by
  rw [tsum2_congr (fun i j => EZ2_expand w p i j)]
  simp only [tsum2_add, tsum2_sub, shift2_T hw hp hw]
  have c1 : tsum2 n (T w p w 0 0 0 1 1 1) = tsum2 n (T w p w 1 1 0 1 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c2 : tsum2 n (T w p w 1 0 1 1 0 1) = tsum2 n (T w p w 0 1 1 1 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c3 : tsum2 n (T w p w 0 1 0 0 1 0) = tsum2 n (T w p w 1 0 0 0 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c4 : tsum2 n (T w p w 1 1 1 0 0 0) = tsum2 n (T w p w 0 0 1 0 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  rw [c1, c2, c3, c4]
  omega

def EK3 (w p : Nat → Nat → Int) (i j : Nat) : Int := p (i+1) (j+1) * (w (i+1) (j+2) * (p (i+2) (j+2) - p i (j+2)) - w (i+1) j * (p (i+2) j - p i j) - w (i+2) (j+1) * (p (i+2) (j+2) - p (i+2) j) + w i (j+1) * (p i (j+2) - p i j))

theorem EK3_expand (w p : Nat → Nat → Int) (i j : Nat) :
    EK3 w p i j = T p w p 0 0 0 1 1 1 (i+1) (j+1) - T p w p 1 0 1 1 0 1 (i+0) (j+1) - T p w p 0 1 0 0 1 0 (i+1) (j+0) + T p w p 1 1 1 0 0 0 (i+0) (j+0) - T p w p 0 0 1 0 1 1 (i+1) (j+1) + T p w p 0 1 1 1 1 0 (i+1) (j+0) + T p w p 1 0 0 0 0 1 (i+0) (j+1) - T p w p 1 1 0 1 0 0 (i+0) (j+0) := by
  simp only [EK3, T, Int.mul_sub, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero]
  omega

theorem EK3_box_total_is_zero (w p : Nat → Nat → Int) (n : Nat) (hw : Per n w) (hp : Per n p) :
    tsum2 n (EK3 w p) = 0 := by
  rw [tsum2_congr (fun i j => EK3_expand w p i j)]
  simp only [tsum2_add, tsum2_sub, shift2_T hp hw hp]
  have c1 : tsum2 n (T p w p 0 0 1 0 1 1) = tsum2 n (T p w p 1 1 1 0 0 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c2 : tsum2 n (T p w p 0 1 1 1 1 0) = tsum2 n (T p w p 1 0 1 1 0 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c3 : tsum2 n (T p w p 1 0 0 0 0 1) = tsum2 n (T p w p 0 1 0 0 1 0) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  have c4 : tsum2 n (T p w p 1 1 0 1 0 0) = tsum2 n (T p w p 0 0 0 1 1 1) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)
  rw [c1, c2, c3, c4]
  omega

end Box2D

/-! ## v0+9 (2026-12-10) — a regrid keeps the total, for ANY grids
Old cell i sends w j i parts (out of D) of what it holds into new cell j. If every old cell sends out all D parts
(Σ_j w j i = D), the new total is D times the old total — exactly, whatever the two grids are. Integers scaled by D
stand in for fractions. Energy is NOT promised by this (it is a sum of squares); measured in tests/inside_peak.py. -/
namespace Regrid
open Carry

theorem tsum_mul_right (f : Nat → Int) (c : Int) (n : Nat) : tsum (fun i => f i * c) n = tsum f n * c := by
  induction n with
  | zero => simp [tsum]
  | succ k ih => simp only [tsum, ih, Int.add_mul]

theorem tsum_mul_left (f : Nat → Int) (c : Int) (n : Nat) : tsum (fun i => c * f i) n = c * tsum f n := by
  induction n with
  | zero => simp [tsum]
  | succ k ih => simp only [tsum, ih, Int.mul_add]

/-- R1: every old cell sends out exactly what it held ⇒ the regrid keeps the total -/
theorem regrid_keeps_the_total (w : Nat → Nat → Int) (m : Nat → Int) (nOld nNew : Nat) (D : Int)
    (h : ∀ i, tsum (fun j => w j i) nNew = D) :
    tsum (fun j => tsum (fun i => w j i * m i) nOld) nNew = D * tsum m nOld := by
  rw [SwirlCarry.tsum_swap (fun i j => w j i * m i) nOld nNew]
  rw [tsum_congr _ _ (fun i => by rw [tsum_mul_right (fun j => w j i) (m i) nNew, h i]) nOld]
  exact tsum_mul_left m D nOld

end Regrid

/-! ## v0+19 (2026-12-11) — a steady rate never collapses; a grid with a smallest cell always does
The sheet's width shrinks by the same fraction each step (factor a/b, a < b). Kept EXACTLY (numerator and
denominator apart), the numerator w·aⁿ is never 0: no finite step ends it. Kept on a grid with a smallest unit
(whole-number floor division), the same steady rate reaches 0 in at most w steps. Measured: 13.14 cells at t = 0.70
on 1024 (1314 hundredths), factor 935/1000 per step of 0.025 ≈ exp(−2.7·0.025): below 3 cells after 22 steps,
t = 1.25. Claims nothing about the flow itself — only what "steady exponential" can and can't do. -/
namespace SteadyRate

/-- the exact width's numerator after n steps (denominator bⁿ kept apart) -/
def exact (w a : Nat) : Nat → Nat
  | 0 => w
  | n + 1 => exact w a n * a

/-- S1: kept exactly, a steady shrink never reaches zero -/
theorem exact_never_zero (w a n : Nat) (hw : 0 < w) (ha : 0 < a) : 0 < exact w a n := by
  induction n with
  | zero => exact hw
  | succ k ih => exact Nat.mul_pos ih ha

/-- the same shrink on a grid with a smallest unit: floor after every step -/
def onGrid (a b : Nat) : Nat → Nat → Nat
  | 0, w => w
  | n + 1, w => onGrid a b n (w * a / b)

/-- S2: one floored step of a true shrink (a < b) strictly lowers any positive width -/
theorem floor_step_lt (a b w : Nat) (hab : a < b) (hw : 0 < w) : w * a / b < w := by
  have hb : 0 < b := Nat.lt_of_le_of_lt (Nat.zero_le a) hab
  rw [Nat.div_lt_iff_lt_mul hb]
  exact Nat.mul_lt_mul_of_pos_left hab hw

/-- S3: on a grid, a width of w units is gone (0) after at most w steps -/
theorem on_grid_reaches_zero (a b : Nat) (hab : a < b) : ∀ n w, w ≤ n → onGrid a b n w = 0 := by
  intro n
  induction n with
  | zero => intro w hw; simp [onGrid]; omega
  | succ k ih =>
    intro w hw
    simp only [onGrid]
    apply ih
    cases Nat.eq_zero_or_pos w with
    | inl h0 => subst h0; simp
    | inr hp => have := floor_step_lt a b w hab hp; omega

/-- S4: the measured case — 1314 hundredths of a cell at t = 0.70, ×935/1000 per 0.025: still ≥ 3 cells after
21 steps, below 3 cells after 22 (t = 1.25) -/
theorem measured_1024_runs_out : 300 ≤ onGrid 935 1000 21 1314 ∧ onGrid 935 1000 22 1314 < 300 := by decide

end SteadyRate

/-! ## v0+20 (2026-12-11) — what a fixed fit window can see
A SIMPLIFIED model of the T* rules' blind spot, not the rules themselves (they compare least-squares fits): the
window's per-step thinning rates d i are summed; the window reads "fast regime" when their mean reaches θ.
If the rate jumps by Δ for the last k of m + k steps, the window total rises by EXACTLY kΔ — so the mean moves only
k/(m+k) of the jump. Measured (rates ×2 to stay whole): 13 steps from 0.375 to 0.70 near rate 4 (8), late steps near
11 (22), threshold halfway 7.5 (15): the window needs k ≥ 13 late steps (to t ≈ 1.03) to cross. Resolution ran out
after k = 4. The fixed window could not have seen the speed-up in time, whether or not it is real. -/
namespace FitWindow
open Carry

/-- the rates after a jump of Δ at step m -/
def jumped (d : Nat → Int) (Δ : Int) (m : Nat) (i : Nat) : Int := if m ≤ i then d i + Δ else d i

/-- W1: before the jump the window total is untouched -/
theorem before_jump (d : Nat → Int) (Δ : Int) (m : Nat) : ∀ n, n ≤ m → tsum (jumped d Δ m) n = tsum d n := by
  intro n
  induction n with
  | zero => intro _; rfl
  | succ k ih =>
    intro h
    have hk : ¬ m ≤ k := by omega
    simp only [tsum, jumped, hk, ite_false]
    rw [ih (by omega)]

/-- W2: k steps after the jump, the window total has risen by exactly k·Δ -/
theorem total_rises_by (d : Nat → Int) (Δ : Int) (m : Nat) : ∀ k, tsum (jumped d Δ m) (m + k) = tsum d (m + k) + k * Δ := by
  intro k
  induction k with
  | zero => simp only [Nat.add_zero]; rw [before_jump d Δ m m (Nat.le_refl m)]; simp
  | succ j ih =>
    have e : m + (j + 1) = (m + j) + 1 := by omega
    rw [e]; simp only [tsum]; rw [ih]
    have hm : m ≤ m + j := Nat.le_add_right m j
    simp only [jumped, hm, ite_true]
    push_cast; rw [Int.add_mul, Int.one_mul]; omega

/-- W3: the measured case. 13 early steps at 8, k late at 22, threshold 15 (all ×2): below for every k < 13 -/
theorem measured_blind_for_12 : ∀ k, k < 13 → 13 * 8 + k * 22 < (13 + k) * 15 := by decide

/-- W4: and it does cross at k = 13 -/
theorem measured_crosses_at_13 : 13 * 8 + 13 * 22 ≥ (13 + 13) * 15 := by decide

end FitWindow

/-! ## v0+21 (2026-12-11) — one sharp last drop decides a straight-line end time
A SIMPLE MODEL of "a fit chasing a drop" (not the power-law fit itself): the end time extrapolated in a straight
line from the last two widths is t_n + w_n·Δ/(w_{n−1} − w_n). Whatever the earlier samples were, if the last drop
d = w_{n−1} − w_n is at least k·w_n, that end time lies at most Δ/k past the last sample. Kept in whole numbers:
the gap past t_n, times d, is w_n·Δ. Measured (old meter, 1536, widths in micro-units): 2629 → 1685 at t = 0.775 →
0.80, Δ = 25 (thousandths): gap·944 = 1685·25, i.e. the straight line ends ≈ 0.0446 past 0.80. The same two
samples read AT THE PEAK (2663 → 2318, drop 345) put it ≈ 0.168 past: the end time moves ~4× when the last reading
moves. -/
namespace LastDrop

/-- D1: the gap past the last sample is pinned by the last drop alone: if k·w ≤ d then (w·Δ)·k ≤ d·Δ,
i.e. gap = w·Δ/d ≤ Δ/k — no earlier sample appears anywhere in it -/
theorem gap_bounded_by_last_drop (w d Δ k : Nat) (h : k * w ≤ d) : (w * Δ) * k ≤ d * Δ := by
  rw [Nat.mul_right_comm, Nat.mul_comm w k]
  exact Nat.mul_le_mul_right Δ h

/-- the last two samples of a series (earlier → later) -/
def lastTwo (l : List Nat) : Nat × Nat :=
  match l.reverse with
  | b :: a :: _ => (a, b)
  | _ => (0, 0)

/-- D2: whatever came before, the last two samples (and so the straight-line end time) are the same -/
theorem end_time_ignores_history (early : List Nat) (a b : Nat) : lastTwo (early ++ [a, b]) = (a, b) := by
  simp [lastTwo, List.reverse_append]

/-- D3: the measured case: old-meter pair puts the line's end 1685·25/944 ≈ 44.6 (×0.001) past 0.80; the peak-meter
pair puts it 2318·25/345 ≈ 168.0 past — the last reading alone moves the end time by more than a factor of 3 -/
theorem measured_end_moves : 1685 * 25 * 345 * 3 < 2318 * 25 * 944 := by decide

end LastDrop

/-! ## v0+22 (2026-12-11) — how many strips can sit side by side
Strips as intervals laid side by side along one line: strip i starts at s i, is at least w long, and the next starts
no earlier than where this one ends. If the last one ends by L, then n·w ≤ L. In whole cells: 1536's finest radial band
(r 0.672-0.745) is 426 cells; a strip needs ≥ 5 cells to be resolved, so at most 85 resolvable strips fit across it.
Measured at t = 0.82: ONE strip above half depth there (v0+22: the "8 maxima" of v0+21 were beads on one crest). -/
namespace StripCount

/-- K1: side-by-side strips: the i-th starts no earlier than i·w -/
theorem start_bound (s : Nat → Nat) (w n : Nat) (h : ∀ i, i + 1 < n → s i + w ≤ s (i + 1)) :
    ∀ i, i < n → i * w ≤ s i := by
  intro i
  induction i with
  | zero => intro _; simp
  | succ k ih =>
    intro hk
    have h1 := ih (by omega)
    have h2 := h k hk
    rw [Nat.succ_mul]; omega

/-- K2: so n strips of width ≥ w ending by L need n·w ≤ L -/
theorem count_cap (s : Nat → Nat) (w n L : Nat) (hn : 0 < n)
    (h : ∀ i, i + 1 < n → s i + w ≤ s (i + 1)) (hend : s (n - 1) + w ≤ L) : n * w ≤ L := by
  have := start_bound s w n h (n - 1) (by omega)
  have e : n * w = (n - 1) * w + w := by
    cases n with
    | zero => omega
    | succ m => simp [Nat.succ_mul]
  omega

/-- K3: measured band: 85 strips of 5 cells fit in 426 cells; 86 do not -/
theorem measured_1536_cap : 85 * 5 ≤ 426 ∧ ¬ (86 * 5 ≤ 426) := by decide

end StripCount

/-! ## v0+23 (2026-12-11) — falling growth rates cannot be a finite-time blow-up of power-law form
Model: a blow-up D = A·(T* − t)^(−β) has log-growth rate β/(T* − t) at time t, so the rate times the time left is the
same constant β at every t. Kept in whole numbers (times ×1000, rates ×10): if two windows' rates s₁, s₂ at centres
c₁ < c₂ < T* both fit the same law (s·(T* − c) = β), then s₁ ≤ s₂ — the later rate is never smaller. Measured depth
growth at the peak: 74 (centre 437), 44 (600), 32 (760): FALLING. So no single power-law blow-up, with any T* past
0.76 and any β, matches even two of these windows exactly. A model statement: exact fits, centre-point rates, one law. -/
namespace NoBlowupFit

/-- B1: one law, two windows: the later window's rate is at least the earlier one's -/
theorem later_rate_not_smaller (s₁ s₂ c₁ c₂ T β : Nat) (hc : c₁ < c₂) (hT : c₂ < T)
    (h₁ : s₁ * (T - c₁) = β) (h₂ : s₂ * (T - c₂) = β) : s₁ ≤ s₂ := by
  apply Nat.le_of_not_lt
  intro hlt
  have hpos : 0 < T - c₂ := by omega
  have hgap : T - c₂ ≤ T - c₁ := by omega
  have a : s₂ * (T - c₂) < s₁ * (T - c₂) := Nat.mul_lt_mul_of_pos_right hlt hpos
  have b : s₁ * (T - c₂) ≤ s₁ * (T - c₁) := Nat.mul_le_mul_left s₁ hgap
  omega

/-- B2: so a strictly falling pair of rates fits no blow-up law of this form, for any T* and β -/
theorem falling_pair_fits_no_law (s₁ s₂ c₁ c₂ : Nat) (hc : c₁ < c₂) (hfall : s₂ < s₁) :
    ∀ T β, c₂ < T → ¬ (s₁ * (T - c₁) = β ∧ s₂ * (T - c₂) = β) := by
  intro T β hT h
  have := later_rate_not_smaller s₁ s₂ c₁ c₂ T β hc hT h.1 h.2
  omega

/-- B3: the measured depth rates (×10) at window centres (×1000): 74 @ 437, 44 @ 600, 32 @ 760 — every consecutive pair
falls, so no law of this form fits any two of them -/
theorem measured_rates_fit_no_law :
    (∀ T β, 600 < T → ¬ (74 * (T - 437) = β ∧ 44 * (T - 600) = β)) ∧
    (∀ T β, 760 < T → ¬ (44 * (T - 600) = β ∧ 32 * (T - 760) = β)) :=
  ⟨falling_pair_fits_no_law 74 44 437 600 (by decide) (by decide),
   falling_pair_fits_no_law 44 32 600 760 (by decide) (by decide)⟩

end NoBlowupFit

/-! ## v0+24 · LabBounds — the two guards inside the new lab page, proved.
L1: the clamped sampler can never return a value outside the four neighbours' range (no new extremes from interpolation).
L2: a recorded frame stored as q ∈ [0,127] and decoded as q²·mx/127² never exceeds the true maximum mx. -/
namespace LabBounds

/-- L1: clamping v to [lo, hi] lands inside [lo, hi], whatever v the interpolation produced -/
theorem clamp_in_range (lo hi v : Nat) (h : lo ≤ hi) :
    lo ≤ max lo (min v hi) ∧ max lo (min v hi) ≤ hi := by
  constructor
  · exact Nat.le_max_left _ _
  · exact Nat.max_le.mpr ⟨h, Nat.min_le_right _ _⟩

/-- L1': and it changes nothing when v was already in range -/
theorem clamp_id (lo hi v : Nat) (h1 : lo ≤ v) (h2 : v ≤ hi) : max lo (min v hi) = v := by
  rw [Nat.min_eq_left h2, Nat.max_eq_right h1]

/-- L2: q ≤ 127 ⇒ q²·mx ≤ 127²·mx, so the decoded magnitude never beats the stored true peak -/
theorem decode_le_peak (q mx : Nat) (hq : q ≤ 127) : q * q * mx ≤ 127 * 127 * mx :=
  Nat.mul_le_mul_right mx (Nat.mul_le_mul hq hq)

/-- L2': and it equals the peak exactly at q = 127 -/
theorem decode_top (mx : Nat) : 127 * 127 * mx = 16129 * mx := by
  rfl

end LabBounds

/-! ## v0+25 · Conserve — a flux-form step keeps the total, proved on a whole n×m grid.
Cells (i, j), i < n, j < m. F i j = flux through the r-face at the low side of column i (faces 0..n),
H i j = flux through the z-face at the low side of row j (faces 0..m). Walls carry zero: F 0 j = F n j = 0,
H i 0 = H i m = 0. A step sets Q' i j = Q i j − ((F (i+1) j − F i j) + (H i (j+1) − H i j)).
Integers stand in for the fixed-point totals; the lab's floats add only round-off (gate 29 measures that). -/
namespace Conserve

/-- running sum over 0..n-1 -/
def S : Nat → (Nat → Int) → Int
  | 0, _ => 0
  | k + 1, g => S k g + g k

/-- whole-grid sum -/
def S2 (n m : Nat) (g : Nat → Nat → Int) : Int := S n (fun i => S m (fun j => g i j))

theorem S_add (n : Nat) (a b : Nat → Int) : S n (fun i => a i + b i) = S n a + S n b := by
  induction n with
  | zero => simp [S]
  | succ k ih => simp only [S, ih]; omega

theorem S_sub (n : Nat) (a b : Nat → Int) : S n (fun i => a i - b i) = S n a - S n b := by
  induction n with
  | zero => simp [S]
  | succ k ih => simp only [S, ih]; omega

theorem S_zero (n : Nat) : S n (fun _ => 0) = 0 := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [S, ih]; omega

theorem S_congr (n : Nat) (a b : Nat → Int) (h : ∀ i, i < n → a i = b i) : S n a = S n b := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [S]
    rw [ih (fun i hi => h i (by omega)), h k (by omega)]

/-- C1: telescoping — the faces inside cancel, only the two walls remain -/
theorem tele (f : Nat → Int) : ∀ n, S n (fun i => f (i + 1) - f i) = f n - f 0
  | 0 => by simp [S]
  | k + 1 => by simp only [S, tele f k]; omega

/-- sums can be taken in either order -/
theorem S_swap (n m : Nat) (g : Nat → Nat → Int) :
    S n (fun i => S m (fun j => g i j)) = S m (fun j => S n (fun i => g i j)) := by
  induction n with
  | zero => simp only [S]; exact (S_zero m).symm
  | succ k ih =>
    simp only [S]; rw [ih, ← S_add]

/-- C2: the net flux summed over the whole grid is zero when every wall face carries zero -/
theorem net_flux_zero (n m : Nat) (F H : Nat → Nat → Int)
    (hF0 : ∀ j, F 0 j = 0) (hFn : ∀ j, F n j = 0) (hH0 : ∀ i, H i 0 = 0) (hHm : ∀ i, H i m = 0) :
    S2 n m (fun i j => (F (i + 1) j - F i j) + (H i (j + 1) - H i j)) = 0 := by
  unfold S2
  have e1 : ∀ i, S m (fun j => (F (i + 1) j - F i j) + (H i (j + 1) - H i j))
      = S m (fun j => F (i + 1) j - F i j) + S m (fun j => H i (j + 1) - H i j) := fun i => S_add m _ _
  have e2 : ∀ i, S m (fun j => H i (j + 1) - H i j) = 0 := by
    intro i; rw [tele (fun j => H i j) m, hHm, hH0]; rfl
  simp only [e1, e2, Int.add_zero]
  rw [S_swap n m (fun i j => F (i + 1) j - F i j)]
  have e3 : ∀ j, S n (fun i => F (i + 1) j - F i j) = 0 := by
    intro j; rw [tele (fun i => F i j) n, hFn, hF0]; rfl
  simp only [e3]; exact S_zero m

/-- C3: so one flux-form step leaves the grid total unchanged -/
theorem step_conserves (n m : Nat) (Q F H : Nat → Nat → Int)
    (hF0 : ∀ j, F 0 j = 0) (hFn : ∀ j, F n j = 0) (hH0 : ∀ i, H i 0 = 0) (hHm : ∀ i, H i m = 0) :
    S2 n m (fun i j => Q i j - ((F (i + 1) j - F i j) + (H i (j + 1) - H i j))) = S2 n m Q := by
  have h := net_flux_zero n m F H hF0 hFn hH0 hHm
  unfold S2 at *
  have e : ∀ i, S m (fun j => Q i j - ((F (i + 1) j - F i j) + (H i (j + 1) - H i j)))
      = S m (fun j => Q i j) - S m (fun j => (F (i + 1) j - F i j) + (H i (j + 1) - H i j)) := fun i => S_sub m _ _
  simp only [e]; rw [S_sub, h, Int.sub_zero]

/-- C4: a hole in one wall face breaks it — with F n 0 = 1 on a 1×1 grid the total drops by exactly 1 -/
theorem hole_leaks : S2 1 1 (fun i _j => (0 : Int) - (((if i + 1 = 1 then 1 else 0) - 0) + (0 - 0))) = -1 := by
  decide

end Conserve

/-! ## v0+26 · LimiterCap — why the limiter needed a geometric cap on a stretched grid.
Integer model. A cell holds b, its neighbour across a face holds c ≥ b. The reconstructed face value is b + o,
o = the offset (slope × half the cell width). Doubled units throughout: p = 2·o, d = this cell's width,
d' = the neighbour's width, g = c − b. The OLD cap limited the slope by twice the slope between CENTRES, which in
these units reads p·(d + d') ≤ 4·d·g. The NEW cap limits the offset itself: p ≤ 2·g. -/
namespace LimiterCap

/-- K1: the new cap keeps the face value between the two cell values -/
theorem new_cap_between (b c p : Int) (_hbc : b ≤ c) (hp0 : 0 ≤ p) (hp : p ≤ 2 * (c - b)) :
    2 * b ≤ 2 * b + p ∧ 2 * b + p ≤ 2 * c :=
  ⟨by omega, by omega⟩

/-- K2: the old cap is safe when this cell is no wider than its neighbour -/
theorem old_cap_safe_if_not_wider (d d' p g : Int) (hd : 0 < d) (hdd : d ≤ d') (hp0 : 0 ≤ p)
    (hold : p * (d + d') ≤ 4 * d * g) : p ≤ 2 * g := by
  have h1 : p * (d + d) ≤ p * (d + d') := Int.mul_le_mul_of_nonneg_left (by omega) hp0
  have h2 : d * (2 * p) ≤ d * (2 * (2 * g)) := by
    have e1 : p * (d + d) = d * (2 * p) := by rw [Int.mul_comm p (d + d), Int.add_mul, ← Int.two_mul, Int.mul_left_comm]
    have e2 : 4 * d * g = d * (2 * (2 * g)) := by
      rw [Int.mul_comm 4 d, Int.mul_assoc, ← Int.mul_assoc 2 2 g]; rfl
    rw [← e1, ← e2]; exact Int.le_trans h1 hold
  have h3 : 2 * p ≤ 2 * (2 * g) := Int.le_of_mul_le_mul_left h2 hd
  omega

/-- K3: and it overshoots when this cell is wider: widths 3 and 1, step 1 — the old cap allows p = 3 > 2 -/
theorem old_cap_overshoots : ∃ d d' p : Int, 0 < d ∧ 0 < d' ∧ p * (d + d') ≤ 4 * d * 1 ∧ 2 * 1 < p :=
  ⟨3, 1, 3, by decide⟩

end LimiterCap

/-! ## v0+27 · Exchange — the push term pays out exactly what the swirl faces hand over.
One column of corners j = 0..m with ψ = p j (p 0 = p m = 0: the walls). Between corners j and j+1 sits a swirl face
carrying flux p (j+1) − p j and exchange h j (the face's share of swirl energy). The lab builds the push at corner j
from the faces that meet there: D j = h (j−1) − h j, where corner m's lower face is m−1 and nothing sits past
the walls. X1 is the energy the faces move: Σ_faces (flux × h). X2 is what the corners are paid: Σ_corners p j × D j.
Abel summation (summation by parts) makes them equal when ψ vanishes at both walls. That is the regrouping gate 31
checks on the live state, here proved for every column, every ψ, and every h. -/
namespace Exchange
open Conserve

/-- E1: summation by parts (Abel) -/
theorem abel (p h : Nat → Int) : ∀ m,
    S m (fun j => (p (j + 1) - p j) * h j) = p m * h m - p 0 * h 0 - S m (fun j => p (j + 1) * (h (j + 1) - h j))
  | 0 => by simp [S]
  | m + 1 => by
    simp only [S]
    rw [abel p h m]
    simp only [Int.sub_mul, Int.mul_sub]
    omega

/-- E2: with ψ zero at both walls, the faces' total equals minus the corners' total — the push term pays out exactly
what the swirl faces hand over -/
theorem faces_eq_corners (p h : Nat → Int) (m : Nat) (h0 : p 0 = 0) (hm : p m = 0) :
    S m (fun j => (p (j + 1) - p j) * h j) = - S m (fun j => p (j + 1) * (h (j + 1) - h j)) := by
  rw [abel p h m, h0, hm]; simp

/-- E3: a ψ left nonzero at a wall breaks it — one face, ψ = (0, 1), h = (0, 1): the faces move 0, the corners pay −1 -/
theorem wall_leak_breaks :
    S 1 (fun j => ((if j + 1 = 1 then (1 : Int) else 0) - (if j = 1 then 1 else 0)) * (if j = 1 then 1 else 0))
      ≠ - S 1 (fun j => (if j + 1 = 1 then (1 : Int) else 0) * ((if j + 1 = 1 then 1 else 0) - (if j = 1 then 1 else 0))) := by
  decide

end Exchange

/-! ## v0+28 · Arakawa — why the new carrying makes no energy, and why the old step did.
The energy that carrying adds is Σ_k ψ_k·J_k. For Arakawa's averaged Jacobian that sum is a quadratic form
Σ_k Σ_l ψ_k ψ_l c(k,l) whose coefficients c (built from η) are SKEW: c(k,l) = −c(l,k). A1/R1: a skew quadratic form is zero,
on any finite grid, whatever ψ. (Gate 32 measures that the lab's coded Jacobian has this property: Σψ·J ≈ 1e-17 of Σ|ψ·J|
on random fields, uniform and focused.) T1/T2: the time step. On a pure carrying (rotation) mode, one step multiplies
the squared size by |R(iy)|². RK2: (2 − y²)² + 4y² over 4. RK3: (6 − 3y²)² + (6y − y³)² over 36. At y = 1, RK2 gives 5/4
(grows) and RK3 gives 34/36 (shrinks). -/
namespace Arakawa
open Conserve

theorem S_neg (n : Nat) (a : Nat → Int) : S n (fun i => - a i) = - S n a := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [S, ih]; omega

/-- R1: a skew quadratic form vanishes -/
theorem skew_form_zero (n : Nat) (x : Nat → Int) (c : Nat → Nat → Int) (hc : ∀ k l, c k l = - c l k) :
    S n (fun k => S n (fun l => x k * x l * c k l)) = 0 := by
  have h1 : S n (fun k => S n (fun l => x k * x l * c k l)) = S n (fun l => S n (fun k => x k * x l * c k l)) :=
    S_swap n n (fun k l => x k * x l * c k l)
  have h2 : (fun l => S n (fun k => x k * x l * c k l)) = (fun l => - S n (fun k => x l * x k * c l k)) := by
    funext l
    rw [← S_neg]
    congr 1; funext k
    rw [hc k l, Int.mul_neg, Int.mul_comm (x k) (x l)]
  rw [h2, S_neg] at h1
  omega

/-- T1: RK2 grows a carrying mode — at y = 1 the squared size goes ×5/4 -/
theorem rk2_grows : (2 - 1 * 1 : Int) ^ 2 + 4 * (1 * 1) > 4 := by decide

/-- T2: RK3 shrinks it — at y = 1 the squared size goes ×34/36 -/
theorem rk3_shrinks : (6 - 3 * (1 * 1) : Int) ^ 2 + (6 * 1 - 1 * 1 * 1) ^ 2 < 36 := by decide

end Arakawa

/-! ## v0+29 · Smoothing — the ρ-form smoothing can only remove energy.
The lab's smoothing is ρ_t = κ·Lρ with L the stream-function operator, and ρ = −Lψ. The energy it moves is
Σ_k ψ_k·(Lρ)_k. If L is symmetric (the solver's L is, in the area/r weighting: v0+26 check), swap the order of summing and
the sum becomes Σ_l ρ_l·(Lψ)_l = −Σ ρ_l², which is never positive. V1 is the identity; V2 is the sign. -/
namespace Smoothing
open Conserve

theorem S_mul_left (a : Int) (f : Nat → Int) : ∀ n, a * S n f = S n (fun l => a * f l)
  | 0 => by simp [S]
  | k + 1 => by simp only [S]; rw [Int.mul_add, S_mul_left a f k]

theorem S_sq_nonneg (f : Nat → Int) : ∀ n, 0 ≤ S n (fun k => f k * f k)
  | 0 => by simp [S]
  | k + 1 => by
    simp only [S]; have h1 := S_sq_nonneg f k
    have h2 : 0 ≤ f k * f k := by
      rcases Int.le_total 0 (f k) with h | h
      · exact Int.mul_nonneg h h
      · exact Int.mul_nonneg_of_nonpos_of_nonpos h h
    omega

/-- V1: with L symmetric and ρ = −Lψ, the energy the smoothing moves is exactly −Σρ² -/
theorem smoothing_identity (n : Nat) (L : Nat → Nat → Int) (hs : ∀ k l, L k l = L l k) (ψ ρ : Nat → Int)
    (hρ : ∀ k, ρ k = - S n (fun l => L k l * ψ l)) :
    S n (fun k => ψ k * S n (fun l => L k l * ρ l)) = - S n (fun k => ρ k * ρ k) := by
  have e1 : S n (fun k => ψ k * S n (fun l => L k l * ρ l)) = S n (fun k => S n (fun l => ψ k * (L k l * ρ l))) := by
    congr 1; funext k; exact S_mul_left (ψ k) _ n
  have e2 : S n (fun l => S n (fun k => ψ k * (L k l * ρ l))) = S n (fun l => ρ l * S n (fun k => L l k * ψ k)) := by
    congr 1; funext l; rw [S_mul_left]; congr 1; funext k; rw [hs k l]
    simp only [Int.mul_comm, Int.mul_left_comm]
  have e3 : ∀ l, S n (fun k => L l k * ψ k) = - ρ l := by intro l; rw [hρ l, Int.neg_neg]
  rw [e1, S_swap, e2]
  simp only [e3, Int.mul_neg]
  exact Arakawa.S_neg n (fun k => ρ k * ρ k)

/-- V2: so it never adds energy -/
theorem smoothing_never_adds (n : Nat) (L : Nat → Nat → Int) (hs : ∀ k l, L k l = L l k) (ψ ρ : Nat → Int)
    (hρ : ∀ k, ρ k = - S n (fun l => L k l * ψ l)) :
    S n (fun k => ψ k * S n (fun l => L k l * ρ l)) ≤ 0 := by
  rw [smoothing_identity n L hs ψ ρ hρ]; have := S_sq_nonneg ρ n; omega

end Smoothing

/-! ## v0+30 · Symmetric — the hypothesis Smoothing.V1 needed: the solver's L is symmetric in the area/r weighting.
Corner positions x i (integers here: any spacing, scaled). The solver writes the r-part of L in conservative form
r ∂r(ψ_r / r). Its east coefficient at corner i is r_i / (r_{i+½}·h⁺·h̄_i) and its west coefficient at corner j is
r_j / (r_{j−½}·h⁻·h̄_j), with r_{i+½} = (x i + x (i+1))/2. The weight is w_i = h̄_i·k/r_i. Symmetry means east(i)·w(i) = west(i+1)·w(i+1).
Both sides cancel to 2k / ((x i + x (i+1))·h). They are equal because corner i+1's WEST midpoint and spacing ARE corner i's EAST ones (Y1),
and the rest is reordering a product (Y2). The two coefficients are fractions, so we compare numerator × other denominator.
Known-bad 20: the point form the v0+24 solver used, 1/h² ∓ 1/(2rh), fails it: on unit spacing at r = 1, 2 it gives 1/2 against 5/8. -/
namespace Symmetric

def eastMid (x : Nat → Int) (i : Nat) : Int := x i + x (i + 1)
def westMid (x : Nat → Int) (j : Nat) : Int := x (j - 1) + x j
def eastH (x : Nat → Int) (i : Nat) : Int := x (i + 1) - x i
def westH (x : Nat → Int) (j : Nat) : Int := x j - x (j - 1)

/-- Y1: the faces are shared — corner i+1 looks west through exactly the face corner i looks east through -/
theorem shared_face (x : Nat → Int) (i : Nat) : westMid x (i + 1) = eastMid x i ∧ westH x (i + 1) = eastH x i := by
  simp [westMid, eastMid, westH, eastH]

/-- Y2: so east(i)·w(i) = west(i+1)·w(i+1), cross-multiplied.
    east·w = (2·r_i·h̄_i·k) / (eastMid·eastH·h̄_i·r_i); west·w = (2·r_{i+1}·h̄_{i+1}·k) / (westMid·westH·h̄_{i+1}·r_{i+1}). -/
theorem symmetric_r (x r hb : Nat → Int) (k : Int) (i : Nat) :
    (2 * r i * hb i * k) * (westMid x (i + 1) * westH x (i + 1) * hb (i + 1) * r (i + 1))
      = (2 * r (i + 1) * hb (i + 1) * k) * (eastMid x i * eastH x i * hb i * r i) := by
  rw [(shared_face x i).1, (shared_face x i).2]
  ac_rfl

end Symmetric

/-! ## v0+31 · SymmetricZ — the z-part, and so the whole 5-point L.
The z-part of the solver's L is ψ_zz with north coefficient 1/(k⁺·k̄_j) and south coefficient 1/(k⁻·k̄_j). In the weighting
w = h̄·k̄/r (h̄ is the corner's r-width, the same along a column), north(j)·w(j) and south(j+1)·w(j+1) both cancel to
h̄ / (k⁺·r): corner j+1's south face IS corner j's north face (Symmetric.shared_face, reused). Z1 is the cross-multiplied
identity. Z2 packages both directions. The 5-point L has off-diagonal entries only between east–west and north–south
neighbours, and each such pair is symmetric (Y2, Z1), so L is symmetric. That is exactly the hypothesis Smoothing.V1 used. -/
namespace SymmetricZ
open Symmetric

/-- Z1: north(j)·w(j) = south(j+1)·w(j+1), cross-multiplied, for any z-spacing (column at radius r, r-width hb) -/
theorem symmetric_z (z kb : Nat → Int) (hb r : Int) (j : Nat) :
    (hb * kb j) * (westH z (j + 1) * kb (j + 1) * r) = (hb * kb (j + 1)) * (eastH z j * kb j * r) := by
  rw [(shared_face z j).2]
  ac_rfl

/-- Z2: every off-diagonal pair of the 5-point L — east–west and north–south — is symmetric, at every corner -/
theorem five_point_symmetric (x r hb z kb : Nat → Int) (k : Int) :
    (∀ i, (2 * r i * hb i * k) * (westMid x (i + 1) * westH x (i + 1) * hb (i + 1) * r (i + 1))
          = (2 * r (i + 1) * hb (i + 1) * k) * (eastMid x i * eastH x i * hb i * r i)) ∧
    (∀ i j, (hb i * kb j) * (westH z (j + 1) * kb (j + 1) * r i) = (hb i * kb (j + 1)) * (eastH z j * kb j * r i)) :=
  ⟨fun i => symmetric_r x r hb k i, fun i j => symmetric_z z kb (hb i) (r i) j⟩

end SymmetricZ

/-! ## v0+32 · NSD — a symmetric operator with non-negative off-diagonals and non-positive row sums never adds energy.
For any x: 2·Σ_k Σ_l A k l·x_k·x_l = 2·Σ_k r_k·x_k² − Σ_k Σ_l A k l·(x_k − x_l)²  with r_k = Σ_l A k l  (D1, using symmetry).
The first sum is ≤ 0 because every r_k ≤ 0. The second is ≥ 0 because diagonal terms vanish and off-diagonal A ≥ 0 (D2).
So xᵀAx ≤ 0 (D3). The off-diagonal condition is needed: without it the claim is false (KnownBad22). The solver's weighted L
meets all three conditions, and gate 34 checks that on the coefficients the lab actually uses. -/
namespace NSD
open Conserve Smoothing Arakawa

theorem S_mul_right (c : Int) (f : Nat → Int) : ∀ n, S n f * c = S n (fun l => f l * c)
  | 0 => by simp [S]
  | k + 1 => by simp only [S]; rw [Int.add_mul, S_mul_right c f k]

theorem S_nonneg (f : Nat → Int) : ∀ n, (∀ i, i < n → 0 ≤ f i) → 0 ≤ S n f
  | 0, _ => by simp [S]
  | k + 1, h => by
    simp only [S]; have h1 := S_nonneg f k (fun i hi => h i (by omega)); have h2 := h k (by omega); omega

theorem S_nonpos (f : Nat → Int) : ∀ n, (∀ i, i < n → f i ≤ 0) → S n f ≤ 0
  | 0, _ => by simp [S]
  | k + 1, h => by
    simp only [S]; have h1 := S_nonpos f k (fun i hi => h i (by omega)); have h2 := h k (by omega); omega

theorem sq_nonneg' (a : Int) : 0 ≤ a * a := by
  rcases Int.le_total 0 a with h | h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h

/-- pointwise expansion of A·(a − b)² -/
theorem expand (A a b : Int) : A * ((a - b) * (a - b)) = A * (a * a) - 2 * (A * (a * b)) + A * (b * b) := by
  simp only [Int.sub_mul, Int.mul_sub, Int.two_mul]
  rw [Int.mul_comm b a]; omega

/-- D1: the identity -/
theorem identity (n : Nat) (A : Nat → Nat → Int) (hs : ∀ k l, A k l = A l k) (x : Nat → Int) :
    S n (fun k => S n (fun l => A k l * ((x k - x l) * (x k - x l))))
      = 2 * S n (fun k => S n (fun l => A k l) * (x k * x k)) - 2 * S n (fun k => S n (fun l => A k l * (x k * x l))) := by
  have e0 : ∀ k, S n (fun l => A k l * ((x k - x l) * (x k - x l)))
      = S n (fun l => A k l * (x k * x k)) - 2 * S n (fun l => A k l * (x k * x l)) + S n (fun l => A k l * (x l * x l)) := by
    intro k
    rw [S_mul_left 2, ← S_sub, ← S_add]
    congr 1; funext l; exact expand _ _ _
  have e1 : ∀ k, S n (fun l => A k l * (x k * x k)) = S n (fun l => A k l) * (x k * x k) := by
    intro k; rw [S_mul_right]
  have e3 : S n (fun k => S n (fun l => A k l * (x l * x l))) = S n (fun k => S n (fun l => A k l) * (x k * x k)) := by
    rw [S_swap]; congr 1; funext l; rw [S_mul_right]; congr 1; funext k; rw [hs k l]
  simp only [e0]
  rw [S_add, S_sub, ← S_mul_left 2, e3]
  simp only [e1]
  omega

/-- D2: the squared-difference sum is ≥ 0 when every off-diagonal entry is ≥ 0 -/
theorem sqdiff_nonneg (n : Nat) (A : Nat → Nat → Int) (hoff : ∀ k l, k ≠ l → 0 ≤ A k l) (x : Nat → Int) :
    0 ≤ S n (fun k => S n (fun l => A k l * ((x k - x l) * (x k - x l)))) := by
  apply S_nonneg; intro k _; apply S_nonneg; intro l _
  by_cases h : k = l
  · subst h; simp
  · exact Int.mul_nonneg (hoff k l h) (sq_nonneg' _)

/-- D3: negative semi-definite -/
theorem nsd (n : Nat) (A : Nat → Nat → Int) (hs : ∀ k l, A k l = A l k) (hoff : ∀ k l, k ≠ l → 0 ≤ A k l)
    (hrow : ∀ k, S n (fun l => A k l) ≤ 0) (x : Nat → Int) :
    S n (fun k => S n (fun l => A k l * (x k * x l))) ≤ 0 := by
  have h1 := identity n A hs x
  have h2 := sqdiff_nonneg n A hoff x
  have h3 : S n (fun k => S n (fun l => A k l) * (x k * x k)) ≤ 0 := by
    apply S_nonpos; intro k _
    have := sq_nonneg' (x k); have := hrow k
    exact Int.mul_nonpos_of_nonpos_of_nonneg (hrow k) (sq_nonneg' (x k))
  omega

end NSD

/-! ## v0+33 · StencilSigns — the solver's real stencil has positive off-diagonals, so NSD applies to the actual grid.
Corner positions x : Nat → Int with x 0 = 0 (the axis) and strictly increasing (any stretching). Doubled units: the east
coefficient cE_i = r_i / (r_{i+½} h⁺ h̄_i) becomes 4·x_i over (x_i + x_{i+1})·h⁺·(h⁺ + h⁻). The west coefficient is the same with
the west face, and the z-coefficients are 2 over k^±·(k⁺ + k⁻). P1: every interior corner sits at r > 0. P2–P4: every numerator
and denominator is positive, so every off-diagonal coefficient is positive. NSD's hypothesis "off-diagonals ≥ 0" then holds for
the grid the lab builds; gate 34 checks the same thing numerically. -/
namespace StencilSigns

/-- P1: strictly increasing from 0 ⇒ every corner after the axis is at positive radius -/
theorem pos_after_axis (x : Nat → Int) (h0 : x 0 = 0) (hs : ∀ i, x i < x (i + 1)) : ∀ i, 0 < i → 0 < x i
  | 0, h => absurd h (Nat.lt_irrefl 0)
  | k + 1, _ => by
    rcases Nat.eq_zero_or_pos k with hk | hk
    · subst hk; have := hs 0; omega
    · have := pos_after_axis x h0 hs k hk; have := hs k; omega

/-- P2: east coefficient: numerator and denominator positive -/
theorem east_pos (x : Nat → Int) (h0 : x 0 = 0) (hs : ∀ i, x i < x (i + 1)) (i : Nat) (hi : 0 < i) :
    0 < 4 * x i ∧ 0 < (x i + x (i + 1)) * (x (i + 1) - x i) * ((x (i + 1) - x i) + (x i - x (i - 1))) := by
  have p := pos_after_axis x h0 hs i hi
  have a := hs i
  have b : x (i - 1) < x i := by have := hs (i - 1); rwa [Nat.sub_add_cancel hi] at this
  refine ⟨by omega, Int.mul_pos (Int.mul_pos (by omega) (by omega)) (by omega)⟩

/-- P3: west coefficient: numerator and denominator positive (the west midpoint is > 0 even at the first corner, x 0 = 0) -/
theorem west_pos (x : Nat → Int) (h0 : x 0 = 0) (hs : ∀ i, x i < x (i + 1)) (i : Nat) (hi : 0 < i) :
    0 < 4 * x i ∧ 0 < (x (i - 1) + x i) * (x i - x (i - 1)) * ((x (i + 1) - x i) + (x i - x (i - 1))) := by
  have p := pos_after_axis x h0 hs i hi
  have a := hs i
  have b : x (i - 1) < x i := by have := hs (i - 1); rwa [Nat.sub_add_cancel hi] at this
  have c : 0 ≤ x (i - 1) := by
    rcases Nat.eq_zero_or_pos (i - 1) with h | h
    · rw [h, h0]; exact Int.le_refl 0
    · exact Int.le_of_lt (pos_after_axis x h0 hs (i - 1) h)
  refine ⟨by omega, Int.mul_pos (Int.mul_pos (by omega) (by omega)) (by omega)⟩

/-- P4: north and south coefficients: denominators positive for any strictly increasing z -/
theorem z_pos (z : Nat → Int) (hs : ∀ j, z j < z (j + 1)) (j : Nat) (hj : 0 < j) :
    0 < (z (j + 1) - z j) * ((z (j + 1) - z j) + (z j - z (j - 1))) ∧
    0 < (z j - z (j - 1)) * ((z (j + 1) - z j) + (z j - z (j - 1))) := by
  have a := hs j
  have b : z (j - 1) < z j := by have := hs (j - 1); rwa [Nat.sub_add_cancel hj] at this
  exact ⟨Int.mul_pos (by omega) (by omega), Int.mul_pos (by omega) (by omega)⟩

end StencilSigns

/-! ## v0+34 · WenoExact — what WENO5 reproduces, and what breaks on a stretched grid.
Uniform unit cells centred at i = −2…2. The face is x = ½, the right edge of cell 0. Scaled cell averages of a polynomial:
×12 for a quadratic a·x² + b·x + c, so A(i) = a(12i² + 1) + 12b·i + 12c and the face value is F = 3a + 6b + 12c.
×240 for a quartic Σ aₖxᵏ. The three candidate formulas are p0 = (2A₋₂ − 7A₋₁ + 11A₀)/6, p1 = (−A₋₁ + 5A₀ + 2A₁)/6 and
p2 = (2A₀ + 5A₁ − A₂)/6. Q1: each is exact for every quadratic (third order). Q2: the linear-weight blend 1/10, 6/10, 3/10 is
exact for every quartic (fifth order). The weights are the linear ones that WENO-Z reduces to wherever the field is smooth.
Q3: on cells of widths 1, 1, 2, 1, 1 the uniform p1 gives 2/3 for x² where the face value is 1. -/
namespace WenoExact

/-- Q1a–c: every candidate reproduces every quadratic's face value (scaled ×12, times 6) -/
theorem p0_quadratic (a b c : Int) :
    2 * (49 * a - 24 * b + 12 * c) - 7 * (13 * a - 12 * b + 12 * c) + 11 * (a + 12 * c) = 6 * (3 * a + 6 * b + 12 * c) := by omega
theorem p1_quadratic (a b c : Int) :
    - (13 * a - 12 * b + 12 * c) + 5 * (a + 12 * c) + 2 * (13 * a + 12 * b + 12 * c) = 6 * (3 * a + 6 * b + 12 * c) := by omega
theorem p2_quadratic (a b c : Int) :
    2 * (a + 12 * c) + 5 * (13 * a + 12 * b + 12 * c) - (49 * a + 24 * b + 12 * c) = 6 * (3 * a + 6 * b + 12 * c) := by omega

/-- Q2: the linear-weight blend, 2A₋₂ − 13A₋₁ + 47A₀ + 27A₁ − 3A₂ = 60·F, reproduces every quartic (×240 scaling) -/
theorem blend_quartic (a4 a3 a2 a1 a0 : Int) :
    2 * (4323 * a4 - 2040 * a3 + 980 * a2 - 480 * a1 + 240 * a0)
    - 13 * (363 * a4 - 300 * a3 + 260 * a2 - 240 * a1 + 240 * a0)
    + 47 * (3 * a4 + 20 * a2 + 240 * a0)
    + 27 * (363 * a4 + 300 * a3 + 260 * a2 + 240 * a1 + 240 * a0)
    - 3 * (4323 * a4 + 2040 * a3 + 980 * a2 + 480 * a1 + 240 * a0)
    = 60 * (15 * a4 + 30 * a3 + 60 * a2 + 120 * a1 + 240 * a0) := by omega

/-- the blend is p0, p1, p2 weighted 1 : 6 : 3 (so the weights 1/10, 6/10, 3/10 sum to 1 and give exactly that blend) -/
theorem blend_is_weights (A2 A1 A0 B1 B2 : Int) :
    1 * (2 * A2 - 7 * A1 + 11 * A0) + 6 * (- A1 + 5 * A0 + 2 * B1) + 3 * (2 * A0 + 5 * B1 - B2)
      = 2 * A2 - 13 * A1 + 47 * A0 + 27 * B1 - 3 * B2 ∧ (1 : Int) + 6 + 3 = 10 := by
  constructor <;> omega

/-- Q3: what breaks. Cells [−3,−2], [−2,−1], [−1,1], [1,2], [2,3] (widths 1, 1, 2, 1, 1). The averages of x² are 19/3, 7/3, 1/3, 7/3, 19/3,
    and the face at x = 1 has value 1. The uniform p1 = (−7/3 + 5/3 + 14/3)/6 = 2/3 ≠ 1. Scaled ×18: 3·(−7 + 5 + 14) ≠ 18. -/
theorem stretched_breaks : 3 * (-7 + 5 * 1 + 2 * 7 : Int) ≠ 18 * 1 := by decide

end WenoExact

/-! ## v0+35 · WidthAware — the repair for what WenoExact.Q3 broke.
Cells [−p−q, −q], [−q, 0], [0, s] of ANY widths p, q, s, face at 0 (any face is moved to 0 by a shift, and a shifted
quadratic is still a quadratic). The width-aware middle candidate: face ≈ (−nm·Ā₋₁ + n0·Ā₀ + np·Ā₊₁)/den with
nm = qs(q+s), n0 = s(p² + 3pq + ps + 3q² + 2qs), np = q(p+q)², den = (p+q)(q+s)(p+q+s). It comes from interpolating
the running integral through the four edges and differentiating at the face. Every numeral inside a product is written
as a repeated sum, so that after expansion every monomial is a product of variables and omega can match them. -/
namespace WidthAware
/-- six times the cell average of a·x² + b·x + c over [−p−q, −q], [−q, 0], [0, s] (numerals as repeated sums) -/
def A6m (a b c p q : Int) : Int := (a+a)*(p*p + (p*q+p*q+p*q) + (q*q+q*q+q*q)) - (b+b+b)*(p+q+q) + (c+c+c+c+c+c)
def A60 (a b c q : Int) : Int := (a+a)*(q*q) - (b+b+b)*q + (c+c+c+c+c+c)
def A6p (a b c s : Int) : Int := (a+a)*(s*s) + (b+b+b)*s + (c+c+c+c+c+c)
/-- the width-aware middle candidate's numerators (−nm, n0, np); the common denominator is (p+q)(q+s)(p+q+s) -/
def nm (_p q s : Int) : Int := q*s*(q+s)   -- enters with a MINUS sign
def n0 (p q s : Int) : Int := s*(p*p + (p*q+p*q+p*q) + p*s + (q*q+q*q+q*q) + (q*s+q*s))
def np (p q _s : Int) : Int := q*((p+q)*(p+q))
def den (p q s : Int) : Int := (p+q)*(q+s)*(p+q+s)
/-- W1: on ANY widths p, q, s the width-aware candidate reproduces every quadratic's face value (the minus-signed
    term moved across, scaled by 6 and by the common denominator) -/
theorem exact_quadratic (a b c p q s : Int) :
    n0 p q s * A60 a b c q + np p q s * A6p a b c s = (c+c+c+c+c+c) * den p q s + nm p q s * A6m a b c p q := by
  simp only [nm, n0, np, den, A6m, A60, A6p, Int.mul_add, Int.mul_sub, Int.mul_comm, Int.mul_left_comm]
  omega
/-- W2: equal widths give back the uniform p1, (−1, 5, 2)/6: numerators −2, 10, 4 over 12 -/
theorem uniform_reduces : nm 1 1 1 = 2 ∧ n0 1 1 1 = 10 ∧ np 1 1 1 = 4 ∧ den 1 1 1 = 12 := by decide
/-- the common denominator is positive whenever the widths are, so dividing by it is legal -/
theorem den_pos (p q s : Int) (hp : 0 < p) (hq : 0 < q) (hs : 0 < s) : 0 < den p q s :=
  Int.mul_pos (Int.mul_pos (by omega) (by omega)) (by omega)
/-- Q3 repaired: the v0+34 stretched cells (widths 1, 2, 1 round the face) and x² shifted so the face sits at 0,
    i.e. a = 1, b = 2, c = 1. The width-aware weights give the face value 1 exactly (Q3's uniform p1 gave 2/3). -/
theorem q3_repaired : n0 1 2 1 * A60 1 2 1 2 + np 1 2 1 * A6p 1 2 1 1 = (1+1+1+1+1+1) * den 1 2 1 + nm 1 2 1 * A6m 1 2 1 1 2 := by decide
end WidthAware

/-! ## v0+36 · WenoZ — the nonlinear weights the solver actually uses.
WENO-Z: α_k = d_k (1 + (τ/(β_k+ε))²), ω_k = α_k / Σα, with β_k ≥ 0 the smoothness of candidate k, τ = |β₀ − β₂|, ε > 0
and the linear weights d_k > 0 (0.1, 0.6, 0.3 on equal cells; the width-aware ones, all > 0 on the lab's grids, gate 39).
Over the integers with every denominator (β_k+ε)² cleared. Z1: positive, sum positive, each ≤ the sum. Z2: τ = 0 gives
back exactly the linear weights. -/
namespace WenoZ
/-- squares are never negative (core Lean, by cases on the sign) -/
theorem sq_nonneg (x : Int) : 0 ≤ x * x := by
  rcases Int.le_total 0 x with h | h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h
/-- the WENO-Z weight before normalising, with denominators cleared:
    α_k = d_k (1 + (τ/(β_k+ε))²)  ↦  A_k = d_k ((β_k+ε)² + τ²) · Π_{j≠k} (β_j+ε)² -/
def sq (x : Int) : Int := x * x
def A0 (d0 b0 b1 b2 e t : Int) : Int := d0 * (sq (b0 + e) + sq t) * (sq (b1 + e) * sq (b2 + e))
def A1 (d1 b0 b1 b2 e t : Int) : Int := d1 * (sq (b1 + e) + sq t) * (sq (b0 + e) * sq (b2 + e))
def A2 (d2 b0 b1 b2 e t : Int) : Int := d2 * (sq (b2 + e) + sq t) * (sq (b0 + e) * sq (b1 + e))
theorem sq_pos (x : Int) (h : 0 < x) : 0 < sq x := Int.mul_pos h h
theorem part_pos (d b e t c1 c2 : Int) (hd : 0 < d) (hb : 0 ≤ b) (he : 0 < e) (h1 : 0 < c1) (h2 : 0 < c2) :
    0 < d * (sq (b + e) + sq t) * (sq c1 * sq c2) := by
  have hs : 0 < sq (b + e) := sq_pos _ (by omega)
  have ht : 0 ≤ sq t := sq_nonneg t
  exact Int.mul_pos (Int.mul_pos hd (by omega)) (Int.mul_pos (sq_pos _ h1) (sq_pos _ h2))
/-- Z1: for ANY smoothness values β ≥ 0, any τ, any ε > 0 and positive linear weights, every weight is positive (so ≥ 0),
    the sum is positive (the division is legal) and each weight is at most the sum (so ω_k = A_k / ΣA lies in [0, 1]).
    The three ω_k = A_k / ΣA then sum to ΣA / ΣA = 1. -/
theorem weights_ok (d0 d1 d2 b0 b1 b2 e t : Int) (h0 : 0 < d0) (h1 : 0 < d1) (h2 : 0 < d2)
    (g0 : 0 ≤ b0) (g1 : 0 ≤ b1) (g2 : 0 ≤ b2) (he : 0 < e) :
    0 < A0 d0 b0 b1 b2 e t ∧ 0 < A1 d1 b0 b1 b2 e t ∧ 0 < A2 d2 b0 b1 b2 e t ∧
    0 < A0 d0 b0 b1 b2 e t + A1 d1 b0 b1 b2 e t + A2 d2 b0 b1 b2 e t ∧
    A0 d0 b0 b1 b2 e t ≤ A0 d0 b0 b1 b2 e t + A1 d1 b0 b1 b2 e t + A2 d2 b0 b1 b2 e t ∧
    A1 d1 b0 b1 b2 e t ≤ A0 d0 b0 b1 b2 e t + A1 d1 b0 b1 b2 e t + A2 d2 b0 b1 b2 e t ∧
    A2 d2 b0 b1 b2 e t ≤ A0 d0 b0 b1 b2 e t + A1 d1 b0 b1 b2 e t + A2 d2 b0 b1 b2 e t := by
  have p0 : 0 < A0 d0 b0 b1 b2 e t := part_pos d0 b0 e t _ _ h0 g0 he (by omega) (by omega)
  have p1 : 0 < A1 d1 b0 b1 b2 e t := part_pos d1 b1 e t _ _ h1 g1 he (by omega) (by omega)
  have p2 : 0 < A2 d2 b0 b1 b2 e t := part_pos d2 b2 e t _ _ h2 g2 he (by omega) (by omega)
  exact ⟨p0, p1, p2, by omega, by omega, by omega, by omega⟩
/-- Z2: on smooth data (τ = 0) every weight is its linear weight times ONE common factor, so ω_k = d_k / (d0 + d1 + d2) -/
theorem smooth_is_linear (d0 d1 d2 b0 b1 b2 e : Int) :
    let P := sq (b0 + e) * sq (b1 + e) * sq (b2 + e)
    A0 d0 b0 b1 b2 e 0 = d0 * P ∧ A1 d1 b0 b1 b2 e 0 = d1 * P ∧ A2 d2 b0 b1 b2 e 0 = d2 * P := by
  simp only [A0, A1, A2, sq, Int.mul_zero, Int.add_zero]
  refine ⟨?_, ?_, ?_⟩ <;> ac_rfl
end WenoZ

/-! ## v0+37 · WenoBlend — connecting W1 (exact candidates) to Z1 (WENO-Z weights).
Five cells of ANY widths w1…w5, face between the 3rd and 4th. p0 (cells 1–3) and p2 (cells 3–5) get their width-aware
numerators here (the middle one is WidthAware). Then: candidates that are each exact, blended with ANY weights over a
common denominator, give the face value back; with the WenoZ weights the denominators are all positive. -/
namespace WenoBlend
open WidthAware
/-- six times the average of a·x² + b·x + c over a left cell [−(X+w), −X] and a right cell [Y, Y+w] (numerals as sums) -/
def L6 (a b c X w : Int) : Int := (a+a)*(X*X + X*(X+w) + (X+w)*(X+w)) - (b+b+b)*(X+X+w) + (c+c+c+c+c+c)
def R6 (a b c Y w : Int) : Int := (a+a)*(Y*Y + Y*(Y+w) + (Y+w)*(Y+w)) + (b+b+b)*(Y+Y+w) + (c+c+c+c+c+c)
/-- p0: cells of widths w1, w2, w3 ending at the face; numerators k1, −k2, k3 over D0 -/
def k1 (_w1 w2 w3 : Int) : Int := w3*((w2+w3)*(w2+w3))
def k2 (w1 w2 w3 : Int) : Int := w3*(w1*w1 + (w1*w2+w1*w2+w1*w2) + (w1*w3+w1*w3) + (w2*w2+w2*w2+w2*w2) + (w2*w3+w2*w3+w2*w3+w2*w3) + w3*w3)
def k3 (w1 w2 w3 : Int) : Int := (w1*w2 + (w1*w3+w1*w3) + w2*w2 + (w2*w3+w2*w3+w2*w3+w2*w3) + (w3*w3+w3*w3+w3*w3))*(w1+w2)
def D0 (w1 w2 w3 : Int) : Int := (w1+w2)*(w2+w3)*(w1+w2+w3)
/-- p2: cells of widths w3, w4, w5 starting one cell left of the face; numerators m1, m2, −m3 over D2 -/
def m1 (_w3 w4 w5 : Int) : Int := w4*((w4+w5)*(w4+w5))
def m2 (w3 w4 w5 : Int) : Int := w3*((w3*w4+w3*w4) + w3*w5 + (w4*w4+w4*w4+w4*w4) + (w4*w5+w4*w5+w4*w5) + w5*w5)
def m3 (w3 w4 _w5 : Int) : Int := w3*w4*(w3+w4)
def D2 (w3 w4 w5 : Int) : Int := (w3+w4)*(w4+w5)*(w3+w4+w5)
/-- L1a: the width-aware p0 reproduces every quadratic's face value on ANY widths -/
theorem p0_exact (a b c w1 w2 w3 : Int) :
    k1 w1 w2 w3 * L6 a b c (w2+w3) w1 + k3 w1 w2 w3 * A60 a b c w3 = (c+c+c+c+c+c) * D0 w1 w2 w3 + k2 w1 w2 w3 * L6 a b c w3 w2 := by
  simp only [k1, k2, k3, D0, L6, A60, Int.mul_add, Int.mul_sub, Int.mul_comm, Int.mul_left_comm]
  omega
/-- L1b: the width-aware p2 reproduces every quadratic's face value on ANY widths -/
theorem p2_exact (a b c w3 w4 w5 : Int) :
    m1 w3 w4 w5 * A60 a b c w3 + m2 w3 w4 w5 * A6p a b c w4 = (c+c+c+c+c+c) * D2 w3 w4 w5 + m3 w3 w4 w5 * R6 a b c w4 w5 := by
  simp only [m1, m2, m3, D2, R6, A60, A6p, Int.mul_add, Int.mul_sub, Int.mul_comm, Int.mul_left_comm]
  omega
/-- the abstract step: candidates that are each exact (n_k = d_k·G), blended with ANY weights A_k over the common denominator,
    give G back — weights that sum to their own total do not care what the candidates' denominators were -/
theorem blend (A0 A1 A2 n0 n1 n2 d0 d1 d2 G : Int) (h0 : n0 = d0 * G) (h1 : n1 = d1 * G) (h2 : n2 = d2 * G) :
    A0 * n0 * (d1 * d2) + A1 * n1 * (d0 * d2) + A2 * n2 * (d0 * d1) = (A0 + A1 + A2) * G * (d0 * d1 * d2) := by
  subst h0 h1 h2
  simp only [Int.mul_add, Int.mul_comm, Int.mul_left_comm]
/-- L2: five cells of ANY positive widths w1…w5 (face between the 3rd and 4th), ANY quadratic, and the WENO-Z weights for ANY
    smoothness values β ≥ 0, any τ, ε > 0, linear weights > 0. Writing each candidate's scaled face value as n_k (exact numerator
    over D_k), the WENO-Z blend over the common denominator equals 6c — the face value, scaled — and every denominator in it
    is positive, so the blend IS the face value. -/
theorem blend_exact (a b c w1 w2 w3 w4 w5 d0 d1 d2 b0 b1 b2 e t : Int)
    (hw1 : 0 < w1) (hw2 : 0 < w2) (hw3 : 0 < w3) (hw4 : 0 < w4) (hw5 : 0 < w5)
    (h0 : 0 < d0) (h1 : 0 < d1) (h2 : 0 < d2) (g0 : 0 ≤ b0) (g1 : 0 ≤ b1) (g2 : 0 ≤ b2) (he : 0 < e) :
    let q0 := k1 w1 w2 w3 * L6 a b c (w2+w3) w1 + k3 w1 w2 w3 * A60 a b c w3 - k2 w1 w2 w3 * L6 a b c w3 w2
    let q1 := n0 w2 w3 w4 * A60 a b c w3 + np w2 w3 w4 * A6p a b c w4 - nm w2 w3 w4 * A6m a b c w2 w3
    let q2 := m1 w3 w4 w5 * A60 a b c w3 + m2 w3 w4 w5 * A6p a b c w4 - m3 w3 w4 w5 * R6 a b c w4 w5
    let Z0 := WenoZ.A0 d0 b0 b1 b2 e t
    let Z1 := WenoZ.A1 d1 b0 b1 b2 e t
    let Z2 := WenoZ.A2 d2 b0 b1 b2 e t
    Z0 * q0 * (den w2 w3 w4 * D2 w3 w4 w5) + Z1 * q1 * (D0 w1 w2 w3 * D2 w3 w4 w5) + Z2 * q2 * (D0 w1 w2 w3 * den w2 w3 w4)
      = (Z0 + Z1 + Z2) * (c+c+c+c+c+c) * (D0 w1 w2 w3 * den w2 w3 w4 * D2 w3 w4 w5)
    ∧ 0 < Z0 + Z1 + Z2 ∧ 0 < D0 w1 w2 w3 ∧ 0 < den w2 w3 w4 ∧ 0 < D2 w3 w4 w5 := by
  intro q0 q1 q2 Z0 Z1 Z2
  have e0 : q0 = D0 w1 w2 w3 * (c+c+c+c+c+c) := by have := p0_exact a b c w1 w2 w3; rw [Int.mul_comm (D0 w1 w2 w3)]; simp only [q0]; omega
  have e1 : q1 = den w2 w3 w4 * (c+c+c+c+c+c) := by have := exact_quadratic a b c w2 w3 w4; rw [Int.mul_comm (den w2 w3 w4)]; simp only [q1]; omega
  have e2 : q2 = D2 w3 w4 w5 * (c+c+c+c+c+c) := by have := p2_exact a b c w3 w4 w5; rw [Int.mul_comm (D2 w3 w4 w5)]; simp only [q2]; omega
  have hz := WenoZ.weights_ok d0 d1 d2 b0 b1 b2 e t h0 h1 h2 g0 g1 g2 he
  refine ⟨blend Z0 Z1 Z2 q0 q1 q2 _ _ _ _ e0 e1 e2, by omega,
    by unfold D0; exact Int.mul_pos (Int.mul_pos (by omega) (by omega)) (by omega), den_pos _ _ _ hw2 hw3 hw4,
    by unfold D2; exact Int.mul_pos (Int.mul_pos (by omega) (by omega)) (by omega)⟩
end WenoBlend

/-! ## v0+38 · EqualOnStretched — what the default face rebuild gives up.
The default (v0+37) uses the equal-spacing candidates on stretched cells. They are NOT exact for straight lines there (the v0+37
recommendation said they were; the flag in calls-v0p38 caught it on paper). Exact: constants, on any widths (E1). The line error,
×12, is exactly b times a width combination (E2): middle p − 3q + 2s, left −2w1 + 3w2 − w3, right −2w3 + 3w4 − w5. Exact for
every line iff p + 2s = 3q (E3). On a smoothly stretched grid that combination is about the width's rate of change times a
width, so the error is still second order there. -/
namespace EqualOnStretched
/-! Twice the cell average of the line b·x + c over [l, r] is b(l + r) + 2c. Cells of ANY widths, face at 0. -/
/-- E1: the three equal-spacing candidates' coefficients each sum to 6 (= 1 after the /6): constants come out exact on any widths -/
theorem const_exact : (2:Int) - 7 + 11 = 6 ∧ (-1:Int) + 5 + 2 = 6 ∧ (2:Int) + 5 - 1 = 6 := by decide
/-- E2 (middle): cells [−(p+q), −q], [−q, 0], [0, s]; the uniform (−1, 5, 2) candidate on a line, ×12, is 12c + b(p − 3q + 2s) -/
theorem p1_line (b c p q s : Int) :
    -(-(b*(p+q+q)) + (c+c)) + 5*(-(b*q) + (c+c)) + 2*(b*s + (c+c)) + b*(q+q+q) = 12*c + b*(p+s+s) := by
  simp only [Int.mul_add]
  omega
/-- E2 (left): cells of widths w1, w2, w3 ending at the face; the uniform (2, −7, 11) candidate gives 12c + b(−2w1 + 3w2 − w3) -/
theorem p0_line (b c w1 w2 w3 : Int) :
    2*(-(b*(w1+w2+w2+w3+w3)) + (c+c)) - 7*(-(b*(w2+w3+w3)) + (c+c)) + 11*(-(b*w3) + (c+c)) + b*(w1+w1+w3)
      = 12*c + b*(w2+w2+w2) := by
  simp only [Int.mul_add]
  omega
/-- E2 (right): cells of widths w3, w4, w5 from one cell left of the face; the uniform (2, 5, −1) candidate gives 12c + b(−2w3 + 3w4 − w5) -/
theorem p2_line (b c w3 w4 w5 : Int) :
    2*(-(b*w3) + (c+c)) + 5*(b*w4 + (c+c)) - (b*(w4+w4+w5) + (c+c)) + b*(w3+w3+w5) = 12*c + b*(w4+w4+w4) := by
  simp only [Int.mul_add]
  omega
/-- E3: the middle candidate is exact for EVERY line on widths p, q, s exactly when p + 2s = 3q -/
theorem p1_line_iff (p q s : Int) :
    (∀ b c : Int, -(-(b*(p+q+q)) + (c+c)) + 5*(-(b*q) + (c+c)) + 2*(b*s + (c+c)) = 12*c) ↔ p + s + s = q + q + q := by
  constructor
  · intro h; have h1 := h 1 0; simp only [Int.one_mul] at h1; omega
  · intro h b c; have := p1_line b c p q s
    have e : b*(p+s+s) = b*(q+q+q) := by rw [h]
    omega
/-- E3 (the Q3 cells): widths 1, 2, 1 fail it — the line x is off by −3/12 -/
theorem q3_line_fails : ¬ ((1:Int) + 1 + 1 = 2 + 2 + 2) := by decide
end EqualOnStretched

/-! ## v0+39 · FluxForms — what the v0+38 budget measured, in the smallest setting.
FLAG kept with the proof: the recommendation asked for "the centred flux form is not energy-neutral on a stretched 1D mesh". In the
width-weighted energy Σ hᵢuᵢ² with a divergence-free flux that is FALSE: the widths cancel (K1). The leak needs a second
ingredient, which is the solver's real one: its energy is Σψη, ψ from a symmetric solve (a weight K), not Σhη². K2: equal widths,
still neutral for every symmetric circulant K. K3: stretch one cell and the same carrying makes energy in the K-energy. -/
namespace FluxForms
/-! A 1D periodic ring of three cells, widths h₀ h₁ h₂, a constant (divergence-free) carrying flux c, values u₀ u₁ u₂.
Centred flux form: hᵢ·u̇ᵢ = −c·(uᵢ₊₁ − uᵢ₋₁)/2, which is a skew-symmetric operator on the plain values. -/
/-- K1: in the width-weighted energy Σ hᵢuᵢ² the rate is Σ uᵢ·(hᵢu̇ᵢ)·2 = −c·Σ uᵢ(uᵢ₊₁ − uᵢ₋₁): the widths cancel, and the sum
    is zero for ANY values — the skew-symmetric form is energy-neutral on any widths -/
theorem plain_neutral (u0 u1 u2 : Int) : u0 * (u1 - u2) + u1 * (u2 - u0) + u2 * (u0 - u1) = 0 := by
  simp only [Int.mul_sub]
  rw [Int.mul_comm u1 u0, Int.mul_comm u2 u0, Int.mul_comm u2 u1]
  omega
/-- the solver's energy is not Σhu² but Σψη with ψ from a symmetric solve — here a symmetric circulant weight K = (a, b, b).
    K2: on EQUAL widths the same carrying is still neutral in that energy, for every a, b and every u -/
theorem weighted_uniform (a b u0 u1 u2 : Int) :
    (a*u0 + b*u1 + b*u2) * (u1 - u2) + (b*u0 + a*u1 + b*u2) * (u2 - u0) + (b*u0 + b*u1 + a*u2) * (u0 - u1) = 0 := by
  simp only [Int.mul_add, Int.mul_sub, Int.mul_comm, Int.mul_left_comm]
  omega
/-- K3: STRETCH one cell (widths 1, 1, 2) and the weighted rate, Σ (Ku)ᵢ (uᵢ₊₁ − uᵢ₋₁)/hᵢ (×2), is NOT zero:
    a = 3, b = −1 (K positive definite: eigenvalues 1, 4, 4), u = (1, 2, 0) gives 2·2 + 2·(−5) + 3 = −3 -/
theorem weighted_stretched_leaks :
    2 * ((3*1 + (-1)*2 + (-1)*0) * (2 - 0)) + 2 * (((-1)*1 + 3*2 + (-1)*0) * (0 - 1)) + ((-1)*1 + (-1)*2 + 3*0) * (1 - 2) ≠ (0:Int) := by
  decide
/-- the same numbers on EQUAL widths (all ×2): 4 − 10 + 6 = 0, as K2 says -/
theorem weighted_equal_check :
    2 * ((3*1 + (-1)*2 + (-1)*0) * (2 - 0)) + 2 * (((-1)*1 + 3*2 + (-1)*0) * (0 - 1)) + 2 * (((-1)*1 + (-1)*2 + 3*0) * (1 - 2)) = (0:Int) := by
  decide
end FluxForms

/-! ## v0+40 · ArakawaSkew — why the v0+39 budget closes, on the solver's own Jacobian.
The η carrying in arakawa+ is M_t·(corner area) = −J/12 with J the 3-form Arakawa sum in INDEX form. J1: Σψ·J = 0 and Σ η·J = 0
for any values (a 5×5 corner grid, ψ = η = 0 on the wall ring — the smallest grid with a full interior 3×3). J2: the corner area
cancels between the division in M_t and the weight in the energy Σψ·M·area, so the rolling energy is untouched by the carrying on
ANY tensor grid, stretched or not. (The general-N statement is the same telescoping; it is not proved here.) -/
namespace ArakawaSkew
/-! The solver's Arakawa Jacobian ×12 (index form, J⁺⁺ + J⁺ˣ + Jˣ⁺ exactly as coded) at each interior corner of a 5×5 corner
grid (N = 4) with ψ = η = 0 on the wall ring. Interior values p_ij (ψ), e_ij (η), i, j ∈ 1..3. -/
def J11 (p12 p21 p22 e12 e21 e22 : Int) : Int := (((p21 - 0) * (e12 - 0) - (p12 - 0) * (e21 - 0)) + (p21 * (e22 - 0) - 0 * (0 - 0) - p12 * (e22 - 0) + 0 * (0 - 0)) + (e12 * (p22 - 0) - 0 * (0 - 0) - e21 * (p22 - 0) + 0 * (0 - 0)))
def J12 (p11 p13 p21 p22 p23 e11 e13 e21 e22 e23 : Int) : Int := (((p22 - 0) * (e13 - e11) - (p13 - p11) * (e22 - 0)) + (p22 * (e23 - e21) - 0 * (0 - 0) - p13 * (e23 - 0) + p11 * (e21 - 0)) + (e13 * (p23 - 0) - e11 * (p21 - 0) - e22 * (p23 - p21) + 0 * (0 - 0)))
def J13 (p12 p22 p23 e12 e22 e23 : Int) : Int := (((p23 - 0) * (0 - e12) - (0 - p12) * (e23 - 0)) + (p23 * (0 - e22) - 0 * (0 - 0) - 0 * (0 - 0) + p12 * (e22 - 0)) + (0 * (0 - 0) - e12 * (p22 - 0) - e23 * (0 - p22) + 0 * (0 - 0)))
def J21 (p11 p12 p22 p31 p32 e11 e12 e22 e31 e32 : Int) : Int := (((p31 - p11) * (e22 - 0) - (p22 - 0) * (e31 - e11)) + (p31 * (e32 - 0) - p11 * (e12 - 0) - p22 * (e32 - e12) + 0 * (0 - 0)) + (e22 * (p32 - p12) - 0 * (0 - 0) - e31 * (p32 - 0) + e11 * (p12 - 0)))
def J22 (p11 p12 p13 p21 p23 p31 p32 p33 e11 e12 e13 e21 e23 e31 e32 e33 : Int) : Int := (((p32 - p12) * (e23 - e21) - (p23 - p21) * (e32 - e12)) + (p32 * (e33 - e31) - p12 * (e13 - e11) - p23 * (e33 - e13) + p21 * (e31 - e11)) + (e23 * (p33 - p13) - e21 * (p31 - p11) - e32 * (p33 - p31) + e12 * (p13 - p11)))
def J23 (p12 p13 p22 p32 p33 e12 e13 e22 e32 e33 : Int) : Int := (((p33 - p13) * (0 - e22) - (0 - p22) * (e33 - e13)) + (p33 * (0 - e32) - p13 * (0 - e12) - 0 * (0 - 0) + p22 * (e32 - e12)) + (0 * (0 - 0) - e22 * (p32 - p12) - e33 * (0 - p32) + e13 * (0 - p12)))
def J31 (p21 p22 p32 e21 e22 e32 : Int) : Int := (((0 - p21) * (e32 - 0) - (p32 - 0) * (0 - e21)) + (0 * (0 - 0) - p21 * (e22 - 0) - p32 * (0 - e22) + 0 * (0 - 0)) + (e32 * (0 - p22) - 0 * (0 - 0) - 0 * (0 - 0) + e21 * (p22 - 0)))
def J32 (p21 p22 p23 p31 p33 e21 e22 e23 e31 e33 : Int) : Int := (((0 - p22) * (e33 - e31) - (p33 - p31) * (0 - e22)) + (0 * (0 - 0) - p22 * (e23 - e21) - p33 * (0 - e23) + p31 * (0 - e21)) + (e33 * (0 - p23) - e31 * (0 - p21) - 0 * (0 - 0) + e22 * (p23 - p21)))
def J33 (p22 p23 p32 e22 e23 e32 : Int) : Int := (((0 - p23) * (0 - e32) - (0 - p32) * (0 - e23)) + (0 * (0 - 0) - p23 * (0 - e22) - 0 * (0 - 0) + p32 * (0 - e22)) + (0 * (0 - 0) - e32 * (0 - p22) - 0 * (0 - 0) + e23 * (0 - p22)))
/-- J1a: Σ ψ·J(ψ, η) = 0 for ANY interior values -/
theorem psi_skew (p11 p12 p13 p21 p22 p23 p31 p32 p33 e11 e12 e13 e21 e22 e23 e31 e32 e33 : Int) : p11 * J11 p12 p21 p22 e12 e21 e22 + p12 * J12 p11 p13 p21 p22 p23 e11 e13 e21 e22 e23 + p13 * J13 p12 p22 p23 e12 e22 e23 + p21 * J21 p11 p12 p22 p31 p32 e11 e12 e22 e31 e32 + p22 * J22 p11 p12 p13 p21 p23 p31 p32 p33 e11 e12 e13 e21 e23 e31 e32 e33 + p23 * J23 p12 p13 p22 p32 p33 e12 e13 e22 e32 e33 + p31 * J31 p21 p22 p32 e21 e22 e32 + p32 * J32 p21 p22 p23 p31 p33 e21 e22 e23 e31 e33 + p33 * J33 p22 p23 p32 e22 e23 e32 = 0 := by
  simp only [J11, J12, J13, J21, J22, J23, J31, J32, J33, Int.mul_add, Int.mul_sub, Int.mul_zero, Int.sub_zero, Int.zero_sub, Int.add_zero, Int.mul_neg, Int.mul_comm, Int.mul_left_comm]
  omega
/-- J1b: Σ η·J(ψ, η) = 0 for ANY interior values -/
theorem eta_skew (p11 p12 p13 p21 p22 p23 p31 p32 p33 e11 e12 e13 e21 e22 e23 e31 e32 e33 : Int) : e11 * J11 p12 p21 p22 e12 e21 e22 + e12 * J12 p11 p13 p21 p22 p23 e11 e13 e21 e22 e23 + e13 * J13 p12 p22 p23 e12 e22 e23 + e21 * J21 p11 p12 p22 p31 p32 e11 e12 e22 e31 e32 + e22 * J22 p11 p12 p13 p21 p23 p31 p32 p33 e11 e12 e13 e21 e23 e31 e32 e33 + e23 * J23 p12 p13 p22 p32 p33 e12 e13 e22 e32 e33 + e31 * J31 p21 p22 p32 e21 e22 e32 + e32 * J32 p21 p22 p23 p31 p33 e21 e22 e23 e31 e33 + e33 * J33 p22 p23 p32 e22 e23 e32 = 0 := by
  simp only [J11, J12, J13, J21, J22, J23, J31, J32, J33, Int.mul_add, Int.mul_sub, Int.mul_zero, Int.sub_zero, Int.zero_sub, Int.add_zero, Int.mul_neg, Int.mul_comm, Int.mul_left_comm]
  omega
/-- one corner: the solver sets (area)·Ṁ = −J/12·12, so ψ·Ṁ·(area) = −ψ·J — the area cancels whatever it is -/
theorem cancel (a m Jv q : Int) (h : a * m = -Jv) : q * (m * a) = -(q * Jv) := by
  rw [Int.mul_comm m a, h, Int.mul_neg]
/-- J2: on ANY tensor grid (any corner areas a_ij), with Ṁ set by area·Ṁ = −J, the rolling energy rate Σ ψ·Ṁ·(area) is 0 -/
theorem area_weighted_skew (p11 p12 p13 p21 p22 p23 p31 p32 p33 e11 e12 e13 e21 e22 e23 e31 e32 e33 a11 a12 a13 a21 a22 a23 a31 a32 a33 m11 m12 m13 m21 m22 m23 m31 m32 m33 : Int) (h11 : a11 * m11 = -(J11 p12 p21 p22 e12 e21 e22)) (h12 : a12 * m12 = -(J12 p11 p13 p21 p22 p23 e11 e13 e21 e22 e23)) (h13 : a13 * m13 = -(J13 p12 p22 p23 e12 e22 e23)) (h21 : a21 * m21 = -(J21 p11 p12 p22 p31 p32 e11 e12 e22 e31 e32)) (h22 : a22 * m22 = -(J22 p11 p12 p13 p21 p23 p31 p32 p33 e11 e12 e13 e21 e23 e31 e32 e33)) (h23 : a23 * m23 = -(J23 p12 p13 p22 p32 p33 e12 e13 e22 e32 e33)) (h31 : a31 * m31 = -(J31 p21 p22 p32 e21 e22 e32)) (h32 : a32 * m32 = -(J32 p21 p22 p23 p31 p33 e21 e22 e23 e31 e33)) (h33 : a33 * m33 = -(J33 p22 p23 p32 e22 e23 e32)) : p11 * (m11 * a11) + p12 * (m12 * a12) + p13 * (m13 * a13) + p21 * (m21 * a21) + p22 * (m22 * a22) + p23 * (m23 * a23) + p31 * (m31 * a31) + p32 * (m32 * a32) + p33 * (m33 * a33) = 0 := by
  rw [cancel _ _ _ _ h11, cancel _ _ _ _ h12, cancel _ _ _ _ h13, cancel _ _ _ _ h21, cancel _ _ _ _ h22, cancel _ _ _ _ h23, cancel _ _ _ _ h31, cancel _ _ _ _ h32, cancel _ _ _ _ h33]
  have := psi_skew p11 p12 p13 p21 p22 p23 p31 p32 p33 e11 e12 e13 e21 e22 e23 e31 e32 e33
  omega
end ArakawaSkew

/-! ## v0+41 · ArakawaAnyN — the v0+40 skew for EVERY grid size, by pairing.
Grid functions p (ψ) and e (η) on the whole integer plane, zero outside the n×n interior [1, n]². ψ·J and η·J at a point each
expand to 24 cubic terms that fall into 12 classes of two: one product taken at two different shifts, with signs +1 and −1
(pair_p, pair_e — pointwise, any i, j). A sum over a box whose margins are wider than every shift (bsum over [−10, n+10)²)
does not care about a shift when the product vanishes near the box's edges (bsum_shift, built on the 1D s1_shift). So every
class sums to zero and so does the whole thing (skew_p, skew_e), for every n. The box is the whole grid: outside the
interior every summand is 0. -/
namespace ArakawaAnyN
def s1 (g : Int → Int) (lo : Int) : Nat → Int
  | 0 => 0
  | k+1 => s1 g lo k + g (lo + k)
theorem s1_congr (f g : Int → Int) (lo : Int) (n : Nat) (h : ∀ k : Nat, k < n → f (lo + k) = g (lo + k)) : s1 f lo n = s1 g lo n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [s1]
    rw [ih (fun m hm => h m (by omega)), h k (by omega)]
theorem s1_add (f g : Int → Int) (lo : Int) (n : Nat) : s1 (fun x => f x + g x) lo n = s1 f lo n + s1 g lo n := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [s1]; rw [ih]; omega
theorem s1_sub (f g : Int → Int) (lo : Int) (n : Nat) : s1 (fun x => f x - g x) lo n = s1 f lo n - s1 g lo n := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [s1]; rw [ih]; omega
theorem s1_zero (lo : Int) (n : Nat) : s1 (fun _ => 0) lo n = 0 := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [s1]; rw [ih]; rfl
/-- shifting the summand by one changes the sum only at the two ends -/
theorem s1_shift1 (g : Int → Int) (lo : Int) (n : Nat) : s1 (fun x => g (x + 1)) lo n = s1 g lo n - g lo + g (lo + n) := by
  induction n with
  | zero => simp only [s1]; have : lo + ((0 : Nat) : Int) = lo := by omega
            rw [this]; omega
  | succ k ih =>
    simp only [s1]; rw [ih]
    have e : lo + ((k + 1 : Nat) : Int) = lo + (k : Int) + 1 := by omega
    rw [e]; omega
/-- shifting by d ≥ 0 changes nothing when g vanishes on the d points at each end -/
theorem s1_shift (g : Int → Int) (lo : Int) (n : Nat) (d : Nat)
    (h : ∀ x : Int, ((lo ≤ x ∧ x < lo + d) ∨ (lo + n ≤ x ∧ x < lo + n + d)) → g x = 0) :
    s1 (fun x => g (x + d)) lo n = s1 g lo n := by
  induction d with
  | zero => apply s1_congr; intro k _; show g (lo + k + 0) = g (lo + k); rw [Int.add_zero]
  | succ d ih =>
    have ih' := ih (fun x hx => h x (by rcases hx with ⟨a, b⟩ | ⟨a, b⟩; exact Or.inl ⟨a, by omega⟩; exact Or.inr ⟨a, by omega⟩))
    have step := s1_shift1 (fun x => g (x + d)) lo n
    have e1 : (fun x => g (x + ((d + 1 : Nat) : Int))) = (fun x => (fun y => g (y + d)) (x + 1)) := by
      funext x; show g (x + ((d + 1 : Nat) : Int)) = g (x + 1 + d); rw [show x + ((d + 1 : Nat) : Int) = x + 1 + d by omega]
    rw [e1, step, ih']
    have z1 : g (lo + d) = 0 := h _ (Or.inl ⟨by omega, by omega⟩)
    have z2 : g (lo + n + d) = 0 := h _ (Or.inr ⟨by omega, by omega⟩)
    show s1 g lo n - g (lo + (d : Int)) + g (lo + (n : Int) + (d : Int)) = s1 g lo n
    rw [z1, z2]; omega

def bsum (h : Int → Int → Int) (lo : Int) (n : Nat) : Int := s1 (fun a => s1 (fun b => h a b) lo n) lo n
theorem bsum_add (f g : Int → Int → Int) (lo : Int) (n : Nat) : bsum (fun a b => f a b + g a b) lo n = bsum f lo n + bsum g lo n := by
  unfold bsum
  rw [← s1_add]
  apply s1_congr; intro k _; exact s1_add _ _ _ _
theorem bsum_sub (f g : Int → Int → Int) (lo : Int) (n : Nat) : bsum (fun a b => f a b - g a b) lo n = bsum f lo n - bsum g lo n := by
  unfold bsum
  rw [← s1_sub]
  apply s1_congr; intro k _; exact s1_sub _ _ _ _
/-- a 2D shift by (c, d), each ≤ 4, leaves the box sum alone when h vanishes within 4 of the box's edges -/
theorem bsum_shift (h : Int → Int → Int) (lo : Int) (n c d : Nat) (hc : c ≤ 4) (hd : d ≤ 4)
    (hv : ∀ a b : Int, (a < lo + 4 ∨ lo + n ≤ a + 4 ∨ b < lo + 4 ∨ lo + n ≤ b + 4) → h a b = 0) :
    bsum (fun a b => h (a + c) (b + d)) lo n = bsum h lo n := by
  unfold bsum
  have inner : ∀ a : Int, s1 (fun b => h (a + c) (b + d)) lo n = s1 (fun b => h (a + c) b) lo n := by
    intro a; apply s1_shift (fun b => h (a + c) b)
    intro x hx; apply hv
    rcases hx with ⟨_, b2⟩ | ⟨b1, _⟩
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  rw [s1_congr _ (fun a => s1 (fun b => h (a + c) b) lo n) lo n (fun k _ => inner _)]
  apply s1_shift (fun a => s1 (fun b => h a b) lo n)
  intro x hx
  have z : ∀ b : Int, h x b = 0 := by
    intro b; apply hv
    rcases hx with ⟨_, b2⟩ | ⟨b1, _⟩
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
  show s1 (fun b => h x b) lo n = 0
  rw [s1_congr (fun b => h x b) (fun _ => 0) lo n (fun k _ => z _)]
  exact s1_zero lo n

/-- the solver's Arakawa Jacobian ×12 at (i, j), on whole-plane grid functions -/
def J (p e : Int → Int → Int) (i j : Int) : Int := (((p (i + 1) (j) - p (i + (-1)) (j)) * (e (i) (j + 1) - e (i) (j + (-1))) - (p (i) (j + 1) - p (i) (j + (-1))) * (e (i + 1) (j) - e (i + (-1)) (j))) + (p (i + 1) (j) * (e (i + 1) (j + 1) - e (i + 1) (j + (-1))) - p (i + (-1)) (j) * (e (i + (-1)) (j + 1) - e (i + (-1)) (j + (-1))) - p (i) (j + 1) * (e (i + 1) (j + 1) - e (i + (-1)) (j + 1)) + p (i) (j + (-1)) * (e (i + 1) (j + (-1)) - e (i + (-1)) (j + (-1)))) + (e (i) (j + 1) * (p (i + 1) (j + 1) - p (i + (-1)) (j + 1)) - e (i) (j + (-1)) * (p (i + 1) (j + (-1)) - p (i + (-1)) (j + (-1))) - e (i + 1) (j) * (p (i + 1) (j + 1) - p (i + 1) (j + (-1))) + e (i + (-1)) (j) * (p (i + (-1)) (j + 1) - p (i + (-1)) (j + (-1)))))
def Cp0 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * p (a + (-2)) (b + (-1)) * p (a + (-1)) (b + (-2))
theorem Cp0_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp0 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp0; rw [z]; simp only [Int.zero_mul]
def Cp1 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * p (a + (-2)) (b + (-1)) * p (a + (-1)) (b + (-1))
theorem Cp1_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp1 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp1; rw [z]; simp only [Int.zero_mul]
def Cp2 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * p (a + (-1)) (b + (-2)) * p (a + (-1)) (b + (-1))
theorem Cp2_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp2 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp2; rw [z]; simp only [Int.zero_mul]
def Cp3 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-1)) * p (a + (-2)) (b + (-2)) * p (a + (-1)) (b + (-2))
theorem Cp3_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp3 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp3; rw [z]; simp only [Int.zero_mul]
def Cp4 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-1)) * p (a + (-2)) (b + (-2)) * p (a + (-1)) (b + (-1))
theorem Cp4_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp4 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp4; rw [z]; simp only [Int.zero_mul]
def Cp5 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-1)) * p (a + (-1)) (b + (-2)) * p (a + (-1)) (b + (-1))
theorem Cp5_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp5 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp5; rw [z]; simp only [Int.zero_mul]
def Cp6 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-2)) * p (a + (-2)) (b + (-2)) * p (a + (-2)) (b + (-1))
theorem Cp6_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp6 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp6; rw [z]; simp only [Int.zero_mul]
def Cp7 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-2)) * p (a + (-2)) (b + (-2)) * p (a + (-1)) (b + (-1))
theorem Cp7_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp7 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp7; rw [z]; simp only [Int.zero_mul]
def Cp8 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-2)) * p (a + (-2)) (b + (-1)) * p (a + (-1)) (b + (-1))
theorem Cp8_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp8 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp8; rw [z]; simp only [Int.zero_mul]
def Cp9 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-1)) * p (a + (-2)) (b + (-2)) * p (a + (-2)) (b + (-1))
theorem Cp9_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp9 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp9; rw [z]; simp only [Int.zero_mul]
def Cp10 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-1)) * p (a + (-2)) (b + (-2)) * p (a + (-1)) (b + (-2))
theorem Cp10_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp10 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp10; rw [z]; simp only [Int.zero_mul]
def Cp11 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-1)) * p (a + (-2)) (b + (-1)) * p (a + (-1)) (b + (-2))
theorem Cp11_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Cp11 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Cp11; rw [z]; simp only [Int.zero_mul]
/-- the pairing, pointwise: p·J is a sum of 12 differences of one product taken at two shifts -/
theorem pair_p (p e : Int → Int → Int) (i j : Int) : p (i) (j) * J p e i j = (Cp0 p e (i + 1) (j + 2) - Cp0 p e (i + 2) (j + 1)) + (Cp1 p e (i + 1) (j + 1) - Cp1 p e (i + 2) (j + 1)) + (Cp2 p e (i + 1) (j + 2) - Cp2 p e (i + 1) (j + 1)) + (Cp3 p e (i + 2) (j + 2) - Cp3 p e (i + 1) (j + 2)) + (Cp4 p e (i + 2) (j + 2) - Cp4 p e (i + 1) (j + 1)) + (Cp5 p e (i + 1) (j + 2) - Cp5 p e (i + 1) (j + 1)) + (Cp6 p e (i + 2) (j + 1) - Cp6 p e (i + 2) (j + 2)) + (Cp7 p e (i + 1) (j + 1) - Cp7 p e (i + 2) (j + 2)) + (Cp8 p e (i + 1) (j + 1) - Cp8 p e (i + 2) (j + 1)) + (Cp9 p e (i + 2) (j + 1) - Cp9 p e (i + 2) (j + 2)) + (Cp10 p e (i + 2) (j + 2) - Cp10 p e (i + 1) (j + 2)) + (Cp11 p e (i + 2) (j + 1) - Cp11 p e (i + 1) (j + 2)) := by
  simp only [J, Cp0, Cp1, Cp2, Cp3, Cp4, Cp5, Cp6, Cp7, Cp8, Cp9, Cp10, Cp11, Int.add_assoc, Int.reduceAdd, Int.add_zero]
  simp only [Int.mul_add, Int.mul_sub, Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega
/-- J1a for EVERY n: ψ and η zero outside the n×n interior, the sum of p·J over the whole grid (a box with a wide
    margin, where everything outside the interior is 0) is 0 -/
theorem skew_p (p e : Int → Int → Int) (n : Nat) (_hp : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → p x y = 0) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    bsum (fun a b => p a b * J p e a b) (-10) (n + 20) = 0 := by
  have hpt : (fun a b => p a b * J p e a b) = (fun a b => (Cp0 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Cp0 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Cp1 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Cp1 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Cp2 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Cp2 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Cp3 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Cp3 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Cp4 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Cp4 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Cp5 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Cp5 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Cp6 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Cp6 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Cp7 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Cp7 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Cp8 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Cp8 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Cp9 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Cp9 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Cp10 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Cp10 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Cp11 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Cp11 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)))) := by
    funext a b; rw [pair_p]; rfl
  rw [hpt]
  simp only [bsum_add, bsum_sub]
  rw [bsum_shift (Cp0 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Cp0_v p e n he), bsum_shift (Cp0 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Cp0_v p e n he), bsum_shift (Cp1 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Cp1_v p e n he), bsum_shift (Cp1 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Cp1_v p e n he), bsum_shift (Cp2 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Cp2_v p e n he), bsum_shift (Cp2 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Cp2_v p e n he), bsum_shift (Cp3 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Cp3_v p e n he), bsum_shift (Cp3 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Cp3_v p e n he), bsum_shift (Cp4 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Cp4_v p e n he), bsum_shift (Cp4 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Cp4_v p e n he), bsum_shift (Cp5 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Cp5_v p e n he), bsum_shift (Cp5 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Cp5_v p e n he), bsum_shift (Cp6 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Cp6_v p e n he), bsum_shift (Cp6 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Cp6_v p e n he), bsum_shift (Cp7 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Cp7_v p e n he), bsum_shift (Cp7 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Cp7_v p e n he), bsum_shift (Cp8 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Cp8_v p e n he), bsum_shift (Cp8 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Cp8_v p e n he), bsum_shift (Cp9 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Cp9_v p e n he), bsum_shift (Cp9 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Cp9_v p e n he), bsum_shift (Cp10 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Cp10_v p e n he), bsum_shift (Cp10 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Cp10_v p e n he), bsum_shift (Cp11 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Cp11_v p e n he), bsum_shift (Cp11 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Cp11_v p e n he)]
  omega
def Ce0 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * e (a + (-2)) (b + (-1)) * p (a + (-1)) (b + (-2))
theorem Ce0_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce0 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce0; rw [z]; simp only [Int.zero_mul]
def Ce1 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * e (a + (-2)) (b + (-1)) * p (a + (-1)) (b + (-1))
theorem Ce1_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce1 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce1; rw [z]; simp only [Int.zero_mul]
def Ce2 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * e (a + (-1)) (b + (-2)) * p (a + (-2)) (b + (-1))
theorem Ce2_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce2 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce2; rw [z]; simp only [Int.zero_mul]
def Ce3 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * e (a + (-1)) (b + (-2)) * p (a + (-1)) (b + (-1))
theorem Ce3_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce3 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce3; rw [z]; simp only [Int.zero_mul]
def Ce4 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * e (a + (-1)) (b + (-1)) * p (a + (-2)) (b + (-1))
theorem Ce4_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce4 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce4; rw [z]; simp only [Int.zero_mul]
def Ce5 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-2)) * e (a + (-1)) (b + (-1)) * p (a + (-1)) (b + (-2))
theorem Ce5_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce5 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce5; rw [z]; simp only [Int.zero_mul]
def Ce6 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-1)) * e (a + (-1)) (b + (-2)) * p (a + (-2)) (b + (-2))
theorem Ce6_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce6 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce6; rw [z]; simp only [Int.zero_mul]
def Ce7 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-1)) * e (a + (-1)) (b + (-2)) * p (a + (-1)) (b + (-1))
theorem Ce7_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce7 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce7; rw [z]; simp only [Int.zero_mul]
def Ce8 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-1)) * e (a + (-1)) (b + (-1)) * p (a + (-2)) (b + (-2))
theorem Ce8_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce8 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce8; rw [z]; simp only [Int.zero_mul]
def Ce9 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-2)) (b + (-1)) * e (a + (-1)) (b + (-1)) * p (a + (-1)) (b + (-2))
theorem Ce9_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce9 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-2)) (b + (-1)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce9; rw [z]; simp only [Int.zero_mul]
def Ce10 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-2)) * e (a + (-1)) (b + (-1)) * p (a + (-2)) (b + (-2))
theorem Ce10_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce10 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce10; rw [z]; simp only [Int.zero_mul]
def Ce11 (p e : Int → Int → Int) (a b : Int) : Int := e (a + (-1)) (b + (-2)) * e (a + (-1)) (b + (-1)) * p (a + (-2)) (b + (-1))
theorem Ce11_v (p e : Int → Int → Int) (n : Nat) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    ∀ a b : Int, (a < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ a + 4 ∨ b < -10 + 4 ∨ -10 + ((n + 20 : Nat) : Int) ≤ b + 4) → Ce11 p e a b = 0 := by
  intro a b hab
  have z : e (a + (-1)) (b + (-2)) = 0 := by
    apply he
    rcases hab with h | h | h | h
    · exact Or.inl (by omega)
    · exact Or.inr (Or.inl (by omega))
    · exact Or.inr (Or.inr (Or.inl (by omega)))
    · exact Or.inr (Or.inr (Or.inr (by omega)))
  unfold Ce11; rw [z]; simp only [Int.zero_mul]
/-- the pairing, pointwise: e·J is a sum of 12 differences of one product taken at two shifts -/
theorem pair_e (p e : Int → Int → Int) (i j : Int) : e (i) (j) * J p e i j = (Ce0 p e (i + 2) (j + 2) - Ce0 p e (i + 2) (j + 1)) + (Ce1 p e (i + 2) (j + 2) - Ce1 p e (i + 2) (j + 1)) + (Ce2 p e (i + 1) (j + 2) - Ce2 p e (i + 2) (j + 2)) + (Ce3 p e (i + 1) (j + 2) - Ce3 p e (i + 2) (j + 2)) + (Ce4 p e (i + 1) (j + 1) - Ce4 p e (i + 2) (j + 2)) + (Ce5 p e (i + 2) (j + 2) - Ce5 p e (i + 1) (j + 1)) + (Ce6 p e (i + 2) (j + 1) - Ce6 p e (i + 1) (j + 2)) + (Ce7 p e (i + 1) (j + 2) - Ce7 p e (i + 2) (j + 1)) + (Ce8 p e (i + 2) (j + 1) - Ce8 p e (i + 1) (j + 1)) + (Ce9 p e (i + 2) (j + 1) - Ce9 p e (i + 1) (j + 1)) + (Ce10 p e (i + 1) (j + 1) - Ce10 p e (i + 1) (j + 2)) + (Ce11 p e (i + 1) (j + 1) - Ce11 p e (i + 1) (j + 2)) := by
  simp only [J, Ce0, Ce1, Ce2, Ce3, Ce4, Ce5, Ce6, Ce7, Ce8, Ce9, Ce10, Ce11, Int.add_assoc, Int.reduceAdd, Int.add_zero]
  simp only [Int.mul_add, Int.mul_sub, Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega
/-- J1b for EVERY n: ψ and η zero outside the n×n interior, the sum of e·J over the whole grid (a box with a wide
    margin, where everything outside the interior is 0) is 0 -/
theorem skew_e (p e : Int → Int → Int) (n : Nat) (_hp : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → p x y = 0) (he : ∀ x y : Int, (x < 1 ∨ (n : Int) < x ∨ y < 1 ∨ (n : Int) < y) → e x y = 0) :
    bsum (fun a b => e a b * J p e a b) (-10) (n + 20) = 0 := by
  have hpt : (fun a b => e a b * J p e a b) = (fun a b => (Ce0 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Ce0 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Ce1 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Ce1 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Ce2 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Ce2 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Ce3 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Ce3 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Ce4 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Ce4 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Ce5 p e (a + ((2 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Ce5 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Ce6 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Ce6 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Ce7 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)) - Ce7 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Ce8 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Ce8 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Ce9 p e (a + ((2 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Ce9 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int))) + (Ce10 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Ce10 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int))) + (Ce11 p e (a + ((1 : Nat) : Int)) (b + ((1 : Nat) : Int)) - Ce11 p e (a + ((1 : Nat) : Int)) (b + ((2 : Nat) : Int)))) := by
    funext a b; rw [pair_e]; rfl
  rw [hpt]
  simp only [bsum_add, bsum_sub]
  rw [bsum_shift (Ce0 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Ce0_v p e n he), bsum_shift (Ce0 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Ce0_v p e n he), bsum_shift (Ce1 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Ce1_v p e n he), bsum_shift (Ce1 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Ce1_v p e n he), bsum_shift (Ce2 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Ce2_v p e n he), bsum_shift (Ce2 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Ce2_v p e n he), bsum_shift (Ce3 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Ce3_v p e n he), bsum_shift (Ce3 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Ce3_v p e n he), bsum_shift (Ce4 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Ce4_v p e n he), bsum_shift (Ce4 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Ce4_v p e n he), bsum_shift (Ce5 p e) (-10) (n + 20) 2 2 (by decide) (by decide) (Ce5_v p e n he), bsum_shift (Ce5 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Ce5_v p e n he), bsum_shift (Ce6 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Ce6_v p e n he), bsum_shift (Ce6 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Ce6_v p e n he), bsum_shift (Ce7 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Ce7_v p e n he), bsum_shift (Ce7 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Ce7_v p e n he), bsum_shift (Ce8 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Ce8_v p e n he), bsum_shift (Ce8 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Ce8_v p e n he), bsum_shift (Ce9 p e) (-10) (n + 20) 2 1 (by decide) (by decide) (Ce9_v p e n he), bsum_shift (Ce9 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Ce9_v p e n he), bsum_shift (Ce10 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Ce10_v p e n he), bsum_shift (Ce10 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Ce10_v p e n he), bsum_shift (Ce11 p e) (-10) (n + 20) 1 1 (by decide) (by decide) (Ce11_v p e n he), bsum_shift (Ce11 p e) (-10) (n + 20) 1 2 (by decide) (by decide) (Ce11_v p e n he)]
  omega
end ArakawaAnyN

/-! ## v0+42 · OneFace — what a single limited face can and cannot do.
FLAG kept with the proof: the recommendation asked to prove the correction "can't create energy on a single face". In the solver's
ψη energy that is false (W2). What holds face by face is the η² budget, and only when the face leans upwind (W1); an MC-type face
leans downwind exactly when its slope ratio φ > 1 (W3). Measured (v0+42 records): ~45–48% of active faces add energy at a step,
~37–41% add η²; the positive face terms total about half the negative ones. Damping is a property of the sum, not of each face. -/
namespace OneFace
/-! One dual face carrying η from cell a to cell b with flux F. Centred value c = (η_a + η_b)/2, limited value ef; write
2(ef − c) = s·(η_a − η_b) (s ∈ [−1, 1] for any bounded face value; s = 1 is fully upwind). The limited correction's face term is
2F(ef − c)·(w_b − w_a): w = η gives the η² (enstrophy) budget, w = ψ the solver's energy Σψη. -/
/-- W1: in the η² budget the face term is −F·s·d² (d = η_a − η_b), which is ≤ 0 whenever F·s ≥ 0: a face that leans upwind can only
    damp η², whatever the values -/
theorem enstrophy_face (F s d : Int) (h : 0 ≤ F * s) : F * (s * d) * (-d) ≤ 0 := by
  have hd : 0 ≤ d * d := by
    rcases Int.le_total 0 d with h1 | h1
    · exact Int.mul_nonneg h1 h1
    · exact Int.mul_nonneg_of_nonpos_of_nonpos h1 h1
  have e : F * (s * d) * (-d) = -((F * s) * (d * d)) := by
    rw [Int.mul_neg]; congr 1; simp only [Int.mul_assoc]
  rw [e]
  have := Int.mul_nonneg h hd
  omega
/-- W2: in the solver's ψη energy one face can ADD energy even fully upwind (s = 1, F = 1): η_a = 1, η_b = 0, ψ_a = 0, ψ_b = 1
    gives F·s·(η_a − η_b)·(ψ_b − ψ_a) = 1 > 0 -/
theorem energy_face_can_add : (0:Int) < 1 * (1 * (1 - 0)) * (1 - 0) := by decide
/-- W3: an MC-type face value ef = η_a + (φ/2)(η_b − η_a) (doubled: 2·ef = 2η_a + φ(η_b − η_a)) has s = 1 − φ -/
theorem mc_lean (ea eb phi : Int) : 2 * ea + phi * (eb - ea) - (ea + eb) = (1 - phi) * (ea - eb) := by
  simp only [Int.mul_sub, Int.sub_mul, Int.one_mul]
  rw [Int.mul_comm phi ea, Int.mul_comm phi eb]
  omega
/-- …so it leans downwind (s < 0) exactly when φ > 1 -/
theorem mc_downwind (phi : Int) : 1 - phi < 0 ↔ 1 < phi :=
  ⟨fun h => by omega, fun h => by omega⟩
end OneFace
