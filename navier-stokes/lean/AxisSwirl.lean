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
