"""v0+39: inject a known relative error into every scipy.linalg.expm result, to measure each operand's sensitivity κ = |Δoperand| / δ.
Active only when CUBIT_NUDGE is set AND this folder is on PYTHONPATH. Each element of each result is multiplied by (1 + δ·s), s = ±1
from a counter-seeded generator (call n uses seed n), so a run is reproducible, and δ = 0 is a no-op bit for bit. Round-off itself is
about ε·(1 + ‖A‖) per call; κ·ε·(1 + ‖A‖) is therefore the predicted drift. With CUBIT_NUDGE_NORM=1 each call is nudged by δ·(1 + ‖A‖₁) instead, so δ = ε simulates round-off call by call. Never used by the gate's verdicts or written into the repo."""
import os
if os.environ.get("CUBIT_NUDGE") is not None:
    import numpy as np, scipy.linalg as _sl
    _d = float(os.environ["CUBIT_NUDGE"]); _e = _sl.expm; _n = [0]; _NORM = os.environ.get("CUBIT_NUDGE_NORM") == "1"
    def expm_nudged(A, *a, **k):
        E = _e(A, *a, **k)
        if _d == 0.0: return E
        _n[0] += 1; s = np.random.default_rng(_n[0]).integers(0, 2, size=np.shape(E)) * 2 - 1
        d = _d * (1.0 + float(np.max(np.sum(np.abs(np.asarray(A)), axis=-2)))) if _NORM else _d   # v0+39: CUBIT_NUDGE_NORM=1 → δ·(1 + ‖A‖₁) per call
        return E * (1 + d * s)
    _sl.expm = expm_nudged
    try:
        import scipy.linalg._matfuncs as _mf; _mf.expm = expm_nudged
    except Exception: pass
