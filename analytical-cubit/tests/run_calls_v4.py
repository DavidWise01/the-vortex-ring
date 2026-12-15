"""v0+4 · M1-M5 (noise during the pulse, phase model) and F1-F3 (finite rise time). M6 lives in run_calls_v4b.py."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d

ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)

T_, EOFF = 1.0, -4000.0; A8 = np.sqrt(8) * T_; U0 = np.arctan(EOFF / A8); JON = d.J_formula(0.0, T_)
Jp = lambda e: 0.5 + e / (4 * np.sqrt(e * e / 4 + 2 * T_ * T_))
TAU_A = 4 * (2 * np.pi / 8) / JON          # B4d swap hold (k = 4)
TAU_C = 7 * (2 * np.pi / 8) / JON          # R5 swap hold (k = 7)

def path(design, dt):
    """eps along ramp-up, hold, ramp-down (the noise-sensitive part of the pulse)"""
    if design == "A":
        T = abs(U0) / (0.02 * A8); u = lambda x: U0 * (1 - x); hold = TAU_A
    else:
        T = 4.0; u = lambda x: U0 * (1 - np.sin(np.pi * x / 2)); hold = TAU_C
    n = int(round(T / dt)); x = (np.arange(n) + .5) / n
    up = A8 * np.tan(u(x)); nh = int(round(hold / dt))
    return np.concatenate([up, np.zeros(nh), up[::-1]]), T / n

def ou_paths(rates, sig_each, n, dt, N, rng, correlated=True):
    """N trajectories of a sum of OU processes (exact discretisation), stationary start"""
    tot = np.zeros((N, n))
    for g, s in zip(rates, sig_each):
        a = np.exp(-g * dt); b = s * np.sqrt(1 - a * a)
        x = rng.normal(0, s, N); out = np.empty((N, n))
        for k in range(n):
            out[:, k] = x; x = a * x + b * rng.normal(size=N)
        tot += out
    return tot

def vis_mc(design, model, N=2000, dt=0.01, seed=4, naive=False):
    eps, h = path(design, dt); n = len(eps); rng = np.random.default_rng(seed)
    if model == "QS":
        dl = rng.normal(0, 0.1, (N, 1)) * np.ones((1, n))
    elif model == "1f":
        rates = np.logspace(-6, 1, 15); dl = ou_paths(rates, np.full(15, 0.1 / np.sqrt(15)), n, h, N, rng)
    elif model == "FAST":
        dl = ou_paths([10.0], [0.1], n, h, N, rng)
    if naive:
        dl = rng.normal(0, 5.0, (N, n))          # independent each step, sigma 5 per step (M5b): no correlation time
    phi = np.sum(d.J_formula(eps[None, :] + dl, T_) - d.J_formula(eps[None, :], T_), axis=1) * h
    return abs(np.mean(np.exp(1j * phi)))

def vis_ff(design, model, dt=0.05):
    eps, h = path(design, dt); g = Jp(eps); s = np.arange(len(eps)) * h
    D = np.abs(s[:, None] - s[None, :])
    if model == "1f": rates, var = np.logspace(-6, 1, 15), np.full(15, 0.01 / 15)
    else: rates, var = [10.0], [0.01]
    V = sum(v * (g @ np.exp(-r * D) @ g) * h * h for r, v in zip(rates, var))
    return float(np.exp(-V / 2)), float(V)

tab = {}
for des in "AC":
    for m in ("QS", "1f", "FAST"):
        tab[f"{des}_{m}"] = vis_mc(des, m)
res["MC"] = tab
say("M-instrument", True, "visibility (phase model, 2000 paths): " + ", ".join(f"{k} {v:.4f}" for k, v in tab.items()))
res["M1"] = scored("M1", abs(tab["A_QS"] - 0.563) <= 0.03 and abs(tab["C_QS"] - 0.907) <= 0.03, f"QS: A {tab['A_QS']:.4f} (five-level 0.563), C {tab['C_QS']:.4f} (five-level 0.907)")
res["M2"] = scored("M2", tab["A_1f"] > tab["A_QS"] and tab["C_1f"] > tab["C_QS"] and tab["C_1f"] - tab["A_1f"] >= 0.15, f"1/f: A {tab['A_1f']:.4f}, C {tab['C_1f']:.4f}; gap {tab['C_1f']-tab['A_1f']:.4f}")
r3 = (1 - tab["A_FAST"]) / max(1 - tab["C_FAST"], 1e-9)
res["M3"] = scored("M3", tab["A_FAST"] >= 0.99 and tab["C_FAST"] >= 0.99 and 2 <= r3 <= 4, f"FAST: A {tab['A_FAST']:.4f}, C {tab['C_FAST']:.4f}; loss ratio {r3:.2f}")
ff = {f"{des}_{m}": vis_ff(des, m) for des in "AC" for m in ("1f", "FAST")}
res["FF"] = ff; dev = max(abs(ff[k][0] - tab[k]) for k in ff)
say("M4-instrument", True, "filter function: " + ", ".join(f"{k} {v[0]:.4f}" for k, v in ff.items()))
res["M4"] = scored("M4", dev <= 0.02, f"max |filter function - MC| {dev:.4f}")
# M5 known-bad
good = [vis_mc("C", "FAST", N=2000, dt=dt) for dt in (0.01, 0.005)]
bad = [vis_mc("C", "FAST", N=2000, dt=dt, naive=True) for dt in (0.01, 0.005)]
res["M5"] = [good, bad]
say("M5b", abs(good[0] - good[1]) < 0.005 and abs(bad[0] - bad[1]) > 0.05, f"KNOWN-BAD dt halved: OU {good[0]:.4f} -> {good[1]:.4f}; naive per-step {bad[0]:.4f} -> {bad[1]:.4f} (must move)")

# ---------- rec 2: finite rise time ----------
def command(design):
    if design == "A":
        T = abs(U0) / (0.02 * A8); u = lambda x: U0 * (1 - np.clip(x, 0, 1))
    else:
        T = 4.0; u = lambda x: U0 * (1 - np.sin(np.pi * np.clip(x, 0, 1) / 2))
    return T, u
def rise_run(design, trc, dt=None):
    T, u = command(design); hold = 3.0; tail = 10 * trc + 1.0; tot = 2 * T + hold + tail
    dt = dt or (0.002 if design == "A" else 0.001)
    n = int(round(tot / dt)); s = (np.arange(n) + .5) * dt
    cmd = np.where(s < T, A8 * np.tan(u(s / T)), np.where(s < T + hold, 0.0, np.where(s < 2 * T + hold, A8 * np.tan(u((2 * T + hold - s) / T)), EOFF)))
    act = np.empty(n); x = EOFF; a = np.exp(-dt / trc)
    for k in range(n):
        x = cmd[k] + (x - cmd[k]) * a; act[k] = x
    Sval = float(np.sum(Jp(act)) * dt)
    f = lambda t_, act=act: act[min(int(t_ / dt), n - 1)]
    psi = d.run([(f, tot, T_, 0.0)], d.adiabatic_singlet(EOFF, T_), dt)
    w, V = np.linalg.eigh(d.H5(EOFF, T_, 0)); upper = V[:, np.argmax(abs(V[d.BW, :]))]
    return Sval, float(abs(upper @ psi) ** 2)
rows = []
for trc in (0.01, 0.1, 0.3, 1.0, 3.0):
    sa, la = rise_run("A", trc); sc, lc = rise_run("C", trc); rows.append([trc, sa, la, sc, lc])
res["rise"] = rows
say("F-instrument", True, "tau_rc: S_A, leak_A | S_C, leak_C -> " + "; ".join(f"{r[0]}: {r[1]:.2f}, {r[2]:.1e} | {r[3]:.2f}, {r[4]:.1e}" for r in rows))
print("F1 VOID (round-trip leak is an interference number)"); res["F1v"] = ( rows[-1][2] < rows[0][2], f"A's leak {rows[0][2]:.1e} at 0.01 -> {rows[-1][2]:.1e} at 3")
print("F2 VOID (S=0 at tau 3 meant no pulse)"); res["F2v"] = ( all(r[3] < r[1] for r in rows if r[0] <= 1), "C's smear below A's for every tau_rc <= 1")
cross = [r[0] for r in rows if r[2] <= r[4]]
print("F3 VOID"); res["F3v"] = ( bool(cross) and 0.3 <= min(cross) <= 3, f"first tau_rc where A's leak <= C's: {min(cross) if cross else 'none in range'}")

# ---------- second round: same job, single-pass leak ----------
def actual(cmd, dt, trc):
    out = np.empty(len(cmd)); x = EOFF; a = np.exp(-dt / trc)
    for k in range(len(cmd)):
        x = cmd[k] + (x - cmd[k]) * a; out[k] = x
    return out
def pulse_cmd(design, H, dt, trc):
    T, u = command(design); tail = 6 * trc + 1.0; tot = 2 * T + H + tail
    n = int(round(tot / dt)); s_ = (np.arange(n) + .5) * dt
    cmd = np.where(s_ < T, A8 * np.tan(u(s_ / T)), np.where(s_ < T + H, 0.0, np.where(s_ < 2 * T + H, A8 * np.tan(u((2 * T + H - s_) / T)), EOFF)))
    return cmd
def area_S(design, H, trc, dt=0.002):
    act = actual(pulse_cmd(design, H, dt, trc), dt, trc)
    return float(np.sum(d.J_formula(act, T_) - d.J_formula(EOFF, T_)) * dt), float(np.sum(Jp(act)) * dt)
PHI = area_S("C", TAU_C, 1e-4)[0]
def solve_H(design, trc):
    a0, _ = area_S(design, 0.0, trc); m = np.ceil((a0 - PHI) / (2 * np.pi)); target = PHI + 2 * np.pi * max(m, 0)
    lo, hi = 0.0, 2 * np.pi / JON * 3 + (target - a0) / JON + 10
    for _ in range(40):
        mid = .5 * (lo + hi)
        if area_S(design, mid, trc)[0] < target: lo = mid
        else: hi = mid
    return .5 * (lo + hi), target
def single_pass_leak(design, trc):
    T, u = command(design); dt = 0.002 if design == "A" else 0.001; tot = T + 6 * trc + 1.0
    n = int(round(tot / dt)); s_ = (np.arange(n) + .5) * dt
    cmd = np.where(s_ < T, A8 * np.tan(u(s_ / T)), 0.0); act = actual(cmd, dt, trc)
    f = lambda t_, act=act: act[min(int(t_ / dt), n - 1)]
    psi = d.run([(f, tot, T_, 0.0)], d.adiabatic_singlet(EOFF, T_), dt)
    w, V = np.linalg.eigh(d.H5(act[-1], T_, 0)); upper = V[:, np.argmax(abs(V[d.BW, :]) * (w > w.min() + 1e-9))]
    sing = [V[:, k] for k in range(5) if abs(V[d.BW, k]) > 1e-6 or abs(V[d.S, k]) > 1e-6]
    E = d.H5(act[-1], T_, 0); ws, Vs = np.linalg.eigh(E[np.ix_([d.S, d.BW], [d.S, d.BW])])
    up_vec = np.zeros(5, complex); up_vec[d.S], up_vec[d.BW] = Vs[0, 1], Vs[1, 1]
    return float(abs(up_vec.conj() @ psi) ** 2)
rows2 = []
for trc in (0.01, 0.1, 0.3, 1.0, 3.0):
    row = [trc]
    for des in "AC":
        H, tgt = solve_H(des, trc); a, Sv = area_S(des, H, trc); row += [H, Sv, single_pass_leak(des, trc)]
    rows2.append(row)
res["rise2"] = rows2
say("F-instrument-2", True, "tau_rc: [A hold, S, leak] [C hold, S, leak] -> " + "; ".join(f"{r[0]}: [{r[1]:.2f}, {r[2]:.2f}, {r[3]:.1e}] [{r[4]:.2f}, {r[5]:.2f}, {r[6]:.1e}]" for r in rows2))
la = [r[3] for r in rows2]; lc = [r[6] for r in rows2]
cross = [r[0] for r in rows2 if r[3] <= r[6]]
res["F4"] = scored("F4", la[-1] < la[0] and bool(cross) and 0.3 <= min(cross) <= 3 and all(lc[i] < la[i] for i in range(len(rows2)) if rows2[i][0] < min(cross)), f"A's leak {la[0]:.1e} -> {la[-1]:.1e}; first tau_rc where A <= C: {min(cross) if cross else 'none'}")
res["F5"] = scored("F5", all(r[5] < r[2] for r in rows2 if r[0] <= 1), "same job: C's S below A's for tau_rc <= 1: " + ", ".join(f"{r[0]}: {r[5]:.2f} vs {r[2]:.2f}" for r in rows2))
a_unadj = area_S("C", TAU_C, 3.0)[0]; frac = a_unadj / PHI; res["F6"] = frac
say("F6", frac < 0.5, f"KNOWN-BAD tau_rc 3, C's command unchanged: reaches {frac:.2%} of the target phase (must make noise)")

json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p4.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+4 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
