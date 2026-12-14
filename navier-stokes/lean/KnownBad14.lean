import AxisSwirl
-- known-bad v0+24: two false claims about the lab's guards; both must fail
theorem bad_clamp_escapes : max 3 (min 9 5) = 9 := by decide
theorem bad_decode_beats_peak : 128 * 128 * 2 ≤ 127 * 127 * 2 := by decide
