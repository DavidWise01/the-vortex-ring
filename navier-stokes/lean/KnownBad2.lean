import AxisSwirl
open AxisSwirl
-- false: Γ rides DOWN instead of up
theorem bad_rides_down : ∀ (G : Field) n i j, evolve G n i j = G i (j + n) := by
  intro G n; induction n with
  | zero => intro i j; rfl
  | succ k ih => intro i j; simp only [evolve, lift]; omega
-- false: friction can make a peak above every neighbour
theorem bad_new_peak (G : Field) (i j : Nat) (M : Int)
    (h1 : G i (j - 1) ≤ M) (h2 : G i j ≤ M) (h3 : G i (j + 1) ≤ M) : smooth G i j ≤ 3 * M := by
  simp only [smooth]; omega
-- false: the spike keeps all its energy
theorem bad_no_leak : ((ring5 0 0 4 0 0).map sq).foldl (· + ·) 0 = 256 := by decide
-- false: div of a curl is 1
theorem bad_div_curl (Ax Ay Az : Grid3) (x y z : Int) :
    div3 (curlX Ay Az) (curlY Ax Az) (curlZ Ax Ay) x y z = 1 := by
  simp only [div3, curlX, curlY, curlZ, dx, dy, dz]; omega
