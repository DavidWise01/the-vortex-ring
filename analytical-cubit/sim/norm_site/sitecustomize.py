"""v0+38: records the largest single-leap norm a scorer propagates through, for the drift screen's ε·‖A‖ term.
Active only when CUBIT_NORMLOG names a file AND this folder is on PYTHONPATH (Python imports it at startup, child processes too).
  scipy.linalg.expm(A): the 1-norm (max column sum) of A
  dot5.step(H, psi, dt): ‖H‖₁·|dt|  (dot5 diagonalises H and applies exp(−iλΔt); one step's leap is ‖H‖·Δt)
At exit each process appends one JSON line: argv, largest norm and call count for each path. Computes nothing else; changes no result."""
import os
if os.environ.get("CUBIT_NORMLOG"):
    import atexit, json, sys, builtins, numpy as np
    S = {"expm_max": 0.0, "expm_n": 0, "dot5_max": 0.0, "dot5_n": 0}
    GAPLOG = os.environ.get("CUBIT_GAPLOG") == "1"; CAPTURE = os.environ.get("CUBIT_CAPTURE") == "1"   # v0+42
    def _n1(M):
        M = np.asarray(M); return float(np.max(np.sum(np.abs(M), axis=-2))) if M.ndim >= 2 else float(np.abs(M))
    import scipy.linalg as _sl
    _e = _sl.expm
    def expm_logged(A, *a, **k):
        S["expm_n"] += 1; S["expm_max"] = max(S["expm_max"], _n1(A)); return _e(A, *a, **k)
    _sl.expm = expm_logged
    try:
        import scipy.linalg._matfuncs as _mf; _mf.expm = expm_logged
    except Exception: pass
    _imp = builtins.__import__
    def _hook(name, *a, **k):
        m = _imp(name, *a, **k)
        if name == "dot5" and not getattr(m, "_normlogged", False) and hasattr(m, "step"):
            _s = m.step
            def step_logged(H, psi, dt, _s=_s):
                S["dot5_n"] += 1; S["dot5_max"] = max(S["dot5_max"], _n1(H) * abs(dt))
                if GAPLOG:   # v0+42: smallest eigenvalue gap relative to ‖H‖, smallest gap·|Δt|, and the propagator's felt amplification
                    w = np.linalg.eigvalsh(np.asarray(H)); nh = _n1(H); ad = abs(dt); d = np.diff(w) if len(w) > 1 else np.array([np.inf])
                    nz = d[d > 1e-12 * max(nh, 1e-300)]; S["degen_steps"] = S.get("degen_steps", 0) + int(np.any(d <= 1e-12 * max(nh, 1e-300)))
                    g = float(np.min(nz)) if len(nz) else float("inf")   # v0+42 fix: smallest gap NOT numerically zero (exact degeneracies leave the propagator exact)
                    S["gap_rel_min"] = min(S.get("gap_rel_min", float("inf")), g / nh if nh else float("inf"))
                    S["gapdt_min"] = min(S.get("gapdt_min", float("inf")), g * ad)
                    amp = (nh / g) * min(g * ad, 2.0) / (nh * ad) if g > 0 and nh * ad > 0 else 0.0
                    S["felt_amp_max"] = max(S.get("felt_amp_max", 0.0), amp)
                    if nh * ad > S.get("big_leap", 0.0) and CAPTURE: S["big_leap"] = nh * ad; S["big_H"] = np.asarray(H).tolist(); S["big_dt"] = dt; S["big_psi"] = [[complex(z).real, complex(z).imag] for z in np.asarray(psi).ravel()]
                return _s(H, psi, dt)
            m.step = step_logged; m._normlogged = True
        return m
    builtins.__import__ = _hook
    @atexit.register
    def _w():
        with open(os.environ["CUBIT_NORMLOG"], "a") as f: f.write(json.dumps(dict(argv=sys.argv[:1], **S)) + "\n")
