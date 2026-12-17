# 038 · "v0+21b S2 and S3 are last-bit noise and will not settle" (v0+26 R2 in words, v0+27 call C4)
WHAT IT WAS: The reading that the 1e-12 kernel spreads behind S2 and S3 are rounding, which a finer step can't steer.
KILLED BY: REFINE 32. The spreads' moves go 1.5e-11 → 7.2e-12 → 3.2e-12 (S2) and 3.0e-12 → 1.4e-12 → 5.3e-13 (S3): orders 1.18 and 1.40 from consecutive halvings.
CAUSE: I judged by size (1e-12 looks like the last bits) and by the 1×→8× ratio, which is pre-asymptotic for these rows. A small number can still be step error.
REPLACED BY: the observed order from three successive halvings, kept beside the ratio in margins.py --converge.
WHY IT'S KEPT: Twice I called these noise. The third run measured them, and they weren't.
