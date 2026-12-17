"""v0+37: a long-double scipy.linalg.expm for the scorers that step with their own expm loops (v0+12 to v0+18), which
sim/dot5.py's CUBIT_LD never reaches. It is active only when CUBIT_LDX=1 AND this folder is on PYTHONPATH; Python then imports it
at startup, before any scorer runs `from scipy.linalg import expm`. The same Taylor scaling-and-squaring as dot5._step_ld, on the
whole matrix: the result is clongdouble (longdouble for real input), so a product like U = expm(...) @ U carries 80-bit precision
from then on. Used only to separate round-off from step error; never by the gate's verdicts, and these runs never write into the repo."""
import os
if os.environ.get("CUBIT_LDX", "0") == "1":
    import numpy as np, scipy.linalg as _sl, json as _json
    def expm_ld(M):
        M = np.asarray(M); CL = np.clongdouble if np.iscomplexobj(M) else np.longdouble; A = M.astype(CL)
        if A.ndim == 0: return np.exp(A)
        nrm = float(np.max(np.sum(np.abs(A), axis=-1))); s = max(0, int(np.ceil(np.log2(max(nrm, 1e-300) / 0.25))))
        A = A / CL(2 ** s); n = A.shape[-1]; U = np.eye(n, dtype=CL); term = np.eye(n, dtype=CL)
        for k in range(1, 40):
            term = term @ A / CL(k); U = U + term
            if float(np.max(np.abs(term))) < 1e-24: break
        for _ in range(s): U = U @ U
        return U
    expm_ld.__ldx__ = True
    _sl.expm = expm_ld
    try:
        import scipy.linalg._matfuncs as _mf; _mf.expm = expm_ld
    except Exception: pass
    # numpy.linalg has no 80-bit kernels: at that boundary (det, eig, inv, solve, ...) cast down to double. The stepping before it
    # stays in long double; only the final linear-algebra call rounds. (v0+37: v0+10 calls det on a stepped matrix.)
    import numpy.linalg as _nl, functools as _ft
    def _down(x):
        x = np.asarray(x) if isinstance(x, np.ndarray) else x
        if isinstance(x, np.ndarray) and x.dtype in (np.clongdouble, np.longdouble): return x.astype(np.complex128 if np.iscomplexobj(x) else np.float64)
        return x
    for _n in ("det", "slogdet", "eig", "eigh", "eigvals", "eigvalsh", "inv", "solve", "svd", "lstsq", "qr", "cholesky", "pinv", "matrix_power", "cond", "matrix_rank"):
        _f = getattr(_nl, _n, None)
        if _f is not None:
            _w = _ft.wraps(_f)(lambda *a, _f=_f, **k: _f(*[_down(x) for x in a], **{kk: _down(v) for kk, v in k.items()}))
            setattr(_nl, _n, _w); setattr(np.linalg, _n, _w)
    _d0 = _json.JSONEncoder.default
    def _d(self, o):
        if isinstance(o, np.complexfloating): return float(o.real)
        if isinstance(o, (np.floating,)): return float(o)
        return _d0(self, o)
    _json.JSONEncoder.default = _d
