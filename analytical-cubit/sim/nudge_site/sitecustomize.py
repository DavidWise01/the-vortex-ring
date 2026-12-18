"""v0+39: inject a known relative error into every scipy.linalg.expm result, to measure each operand's sensitivity κ = |Δoperand| / δ.
Active only when CUBIT_NUDGE is set AND this folder is on PYTHONPATH. Each element of each result is multiplied by (1 + δ·s), s = ±1
from a counter-seeded generator (call n uses seed n), so a run is reproducible, and δ = 0 is a no-op bit for bit. Round-off itself is
about ε·(1 + ‖A‖) per call; κ·ε·(1 + ‖A‖) is therefore the predicted drift. With CUBIT_NUDGE_NORM=1 each call is nudged by δ·(1 + ‖A‖₁) instead, so δ = ε simulates round-off call by call. Never used by the gate's verdicts or written into the repo."""
import os
if os.environ.get("CUBIT_NUDGE") is not None:
    import numpy as np, scipy.linalg as _sl
    _d = float(os.environ["CUBIT_NUDGE"]); _e = _sl.expm; _n = [0]; _NORM = os.environ.get("CUBIT_NUDGE_NORM") == "1"
    # v0+41: CUBIT_NUDGE_SIGN = random (default; a fresh ± per call, errors add like √N) · fixed (one ± pattern per array shape,
    # reused at every call: each element leans the same way, errors add like N) · plus (all +1: a pure rescale, blind to normalised readings)
    _MODE = os.environ.get("CUBIT_NUDGE_SIGN", "random"); _fixed = {}
    def _signs(shape, seed):
        if _MODE == "plus": return np.ones(shape)
        if _MODE == "fixed":
            if shape not in _fixed:
                f = np.random.default_rng(777 + len(shape) * 1000 + int(np.prod(shape) if shape else 1)).integers(0, 2, size=shape) * 2 - 1
                if f.size > 1 and abs(f.sum()) == f.size: f.flat[-1] = -f.flat[-1]   # never all one sign: that would be "plus", a pure rescale
                _fixed[shape] = f
            return _fixed[shape]
        return np.random.default_rng(seed).integers(0, 2, size=shape) * 2 - 1
    # v0+41: CUBIT_NUDGE_SIGN=phase uses the fixed pattern as a PHASE: out · exp(i·δ·s). A constant rounding error in an eigenvalue makes
    # the same phase error every step (a frequency error), which a magnitude nudge (1 + δ·s) cannot produce.
    _PHASE = _MODE == "phase"
    if _PHASE: _MODE = "fixed"
    # v0+43: CUBIT_NUDGE_ABS=1 makes the nudge NORMWISE: x + δ·‖x‖·s, the same absolute size in every element, as rounding in V·(…·V†ψ)
    # produces. The relative form x·(1 + δ·s) is blind to small elements (a leak amplitude of 5e-4 gets 5e-4 of the error).
    _ABS = os.environ.get("CUBIT_NUDGE_ABS") == "1"; _EIG = os.environ.get("CUBIT_NUDGE_EIG") == "1"
    def _apply(x, d, s):
        if _ABS: return x + d * float(np.linalg.norm(x)) * s
        return x * np.exp(1j * d * s) if _PHASE else x * (1 + d * s)
    def expm_nudged(A, *a, **k):
        E = _e(A, *a, **k)
        if _d == 0.0: return E
        _n[0] += 1; s = _signs(np.shape(E), _n[0])
        d = _d * (1.0 + float(np.max(np.sum(np.abs(np.asarray(A)), axis=-2)))) if _NORM else _d   # v0+39: CUBIT_NUDGE_NORM=1 → δ·(1 + ‖A‖₁) per call
        return _apply(E, d, s)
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
                if _EIG and _d != 0.0:   # v0+43: CUBIT_NUDGE_EIG=1 — the error goes into the eigenvalues: w + δ·‖H‖₁·s (s fixed per size)
                    w, V = np.linalg.eigh(H); w = w + _d * float(np.max(np.sum(np.abs(np.asarray(H)), axis=-2))) * _signs(np.shape(w), 0)
                    return V @ (np.exp(-1j * w * dt) * (V.conj().T @ psi))
                out = _s(H, psi, dt)
                if _d == 0.0: return out
                _m5[0] += 1; s = _signs(np.shape(out), 10**9 + _m5[0])
                d = _d * (1.0 + float(np.max(np.sum(np.abs(np.asarray(H)), axis=-2))) * abs(dt)) if _NORM else _d
                return _apply(out, d, s)
            m.step = step_nudged; m._nudged = True
        return m
    _bi.__import__ = _hook
