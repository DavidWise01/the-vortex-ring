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
    # v0+40: dot5.step too (the law class's scorers step through it). Its leap is ‖H‖₁·|Δt|; under CUBIT_NUDGE_NORM=1 each element of the
    # returned state is scaled by (1 ± δ·(1 + ‖H‖₁·|Δt|)), otherwise by (1 ± δ). Counter-seeded like expm (separate counter).
    import builtins as _bi
    _imp = _bi.__import__; _m5 = [0]
    def _hook(name, *a, **k):
        m = _imp(name, *a, **k)
        if name == "dot5" and not getattr(m, "_nudged", False) and hasattr(m, "step"):
            _s = m.step
            def step_nudged(H, psi, dt, _s=_s):
                out = _s(H, psi, dt)
                if _d == 0.0: return out
                _m5[0] += 1; s = np.random.default_rng(10**9 + _m5[0]).integers(0, 2, size=np.shape(out)) * 2 - 1
                d = _d * (1.0 + float(np.max(np.sum(np.abs(np.asarray(H)), axis=-2))) * abs(dt)) if _NORM else _d
                return out * (1 + d * s)
            m.step = step_nudged; m._nudged = True
        return m
    _bi.__import__ = _hook
