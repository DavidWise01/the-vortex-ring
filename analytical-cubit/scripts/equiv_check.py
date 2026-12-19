#!/usr/bin/env python3
"""v0+50: each equivalence reason written in v0+49 for a surviving mutant, tested by brute force with real floats or real inputs.
  equiv_check.py              run E1–E8 (gate line 4bg); a counterexample makes that reason DEAD and its survivors real gaps again
  equiv_check.py --self-test  KB: three planted FALSE reasons must each be refuted (the search can make noise; E4's patch path is live)
Searches (fixed in records/calls-v0p50.md before running):
  E1 abs(b-n) <= 1e-6 vs one float either side, n = ±1..±2^16, b within 64 ulps of n ± 1e-6
  E2 abs(v-n) <= 4*2.22e-16*abs(n) vs 2.22e-16 one float either side, same n, v within 64 ulps of n ± 4·2.22e-16·|n|
  E3 N + 0.0 vs N ± 5e-324: every row's real N at R = 1 and 32, and 10^5 random N ≥ 2^-1000
  E4 EPS, EPS_LD moved one float (the 3 survivors): every risk flag unchanged, largest relative change in B1 < 1e-12, on the real inputs
  E5 stored vs recomputed B1 on the real record: equal on every row (so a tolerance moved by one float can't matter)
  E6 max(s1/10 - o, o - s1*10) > 0 for o out of band: 10^6 random (s1, o) of both signs and zero, plus o one float outside each edge
  E7 every gate call of the four scripts passes at most one argument
  E8 no gate line passes --write or --build
  E9 the guarded pair: each `and → or` planted, the stored record tampered: PASS and exit 0 never both appear (control: unmutated fails too)"""
import json, math, os, re, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
SCRIPTS = ("drift_screen.py", "norms.py", "superseded.py", "variant_verdict.py")

def near(center, k=64):
    """every float within k ulps of each center (a vector)"""
    out = [center]; up = dn = center
    for _ in range(k): up = np.nextafter(up, np.inf); dn = np.nextafter(dn, -np.inf); out += [up, dn]
    return np.concatenate(out)

def ints():
    n = np.arange(1, 2 ** 16 + 1, dtype=np.float64); return np.concatenate([n, -n])

def e1(edge=1e-6, other=None):
    n = ints(); bad = 0
    for o in (other or (math.nextafter(edge, math.inf), math.nextafter(edge, -math.inf))):
        for c in (n + edge, n - edge):
            b = near(c); nn = np.tile(n, len(b) // len(n)); d = np.abs(b - nn)
            bad += int(np.sum((d <= edge) != (d <= o)))
    return bad, 2 * 2 * 129 * len(n)

def e2():
    n = ints(); bad = 0; c0 = 2.22e-16
    for c in (math.nextafter(c0, math.inf), math.nextafter(c0, -math.inf)):
        for v0 in (n + 4 * c0 * np.abs(n), n - 4 * c0 * np.abs(n)):
            v = near(v0); nn = np.tile(n, len(v) // len(n)); d = np.abs(v - nn)
            bad += int(np.sum((d <= 4 * c0 * np.abs(nn)) != (d <= 4 * c * np.abs(nn))))
    return bad, 2 * 2 * 129 * len(n)

def e3():
    import drift_screen as D
    I = json.load(open(os.path.join(REC, f"drift-inputs-{D.VER}.json")))
    N = [R * r["t1"] / D.T_STEP for r in I["rows"] + I.get("measured_rows", []) for R in (1, 32)]
    rng = np.random.default_rng(50); N += list(2.0 ** rng.uniform(-1000, 100, 100000))
    bad = sum(1 for x in N if not (x + 0.0 == x + 5e-324 == x - 5e-324))
    return bad, len(N)

def e4(moves=None):
    import drift_screen as D
    I = json.load(open(os.path.join(REC, f"drift-inputs-{D.VER}.json"))); k0, o0, _ = D.screen(I); res = []
    for name, way in (moves or [("EPS", (math.inf, "up")), ("EPS_LD", (math.inf, "up")), ("EPS_LD", (-math.inf, "down"))]):
            keep = getattr(D, name); setattr(D, name, way[0](keep) if callable(way[0]) else math.nextafter(keep, way[0]))
            try: k1, o1, _ = D.screen(I)
            finally: setattr(D, name, keep)
            flags = sum(1 for a, b in zip(o0, o1) if (a["risk1"], a["risk32"]) != (b["risk1"], b["risk32"])) + (k0 != k1)
            rel = max(abs(a["B1"] - b["B1"]) / abs(a["B1"]) for a, b in zip(o0, o1) if a["B1"])
            res.append((f"{name} {way[1]}", flags, rel))
    return res

def e5():
    import drift_screen as D
    I = json.load(open(os.path.join(REC, f"drift-inputs-{D.VER}.json"))); k, out, _ = D.screen(I)
    st = json.load(open(os.path.join(REC, f"drift-screen-{D.VER}.json")))["rows"]
    return sum(1 for x, y in zip(st, out) if x["B1"] != y["B1"]), len(out)

def e6(inner=lambda s1, o: np.maximum(s1 / 10 - o, o - s1 * 10), inband=False):
    rng = np.random.default_rng(6); m = 10 ** 6
    s1 = np.concatenate([2.0 ** rng.uniform(-300, 300, m // 2) * rng.choice([-1, 1], m // 2), np.zeros(1000), rng.uniform(-10, 10, m // 2 - 1000)])
    o = np.concatenate([s1[: m // 2] * 2.0 ** rng.uniform(-8, 8, m // 2) * rng.choice([-1, 1], m // 2), rng.uniform(-100, 100, m // 2)])
    lo, hi = s1 / 10, s1 * 10
    o = np.concatenate([o, np.nextafter(lo, -np.inf), np.nextafter(hi, np.inf)]); s1 = np.concatenate([s1, s1, s1]); lo, hi = s1 / 10, s1 * 10
    out = ~((lo <= o) & (o <= hi))
    sel = ~out if inband else out
    v = inner(s1[sel], o[sel]); bad = int(np.sum(~(v > 0)))
    return bad, int(np.sum(sel))

def e9():
    """the guarded pair (drift_screen's PASS word and its exit code): with each `and → or` mutant planted and the stored record tampered so --check
    must fail, the gate must still see a failure: the printed PASS and exit 0 never both appear. Control: the unmutated copy fails too."""
    import shutil, subprocess, tempfile, drift_screen as D
    src = open(os.path.join(ROOT, "scripts", "drift_screen.py")).read(); res = []
    pairs = [("control", src), ("PASS word and → or", src.replace("{'PASS' if same and k else 'FAIL'}", "{'PASS' if same or k else 'FAIL'}", 1)),
             ("exit code and → or", src.replace("sys.exit(0 if same and k else 1)", "sys.exit(0 if same or k else 1)", 1))]
    for name, s in pairs:
        if name != "control": assert s != src, name
        d = tempfile.mkdtemp(); shutil.copytree(os.path.join(ROOT, "records"), os.path.join(d, "records")); os.makedirs(os.path.join(d, "scripts"))
        open(os.path.join(d, "scripts", "drift_screen.py"), "w").write(s)
        f = os.path.join(d, "records", f"drift-screen-{D.VER}.json"); J = json.load(open(f)); J["summary"]["verdicts"] = -1; json.dump(J, open(f, "w"))   # --check must now fail
        r = subprocess.run([sys.executable, os.path.join(d, "scripts", "drift_screen.py"), "--check"], capture_output=True, text=True); shutil.rmtree(d)
        res.append((name, "DRIFT SCREEN: PASS" in r.stdout, r.returncode))
    return res

def calls():
    """every gate-line call of the four scripts: (script, args after the path)"""
    out = []
    for l in open(os.path.join(ROOT, "scripts", "check.sh")).read().split("\n"):
        if not (l.startswith('echo "') and "|| fail=1" in l): continue
        for s in SCRIPTS:
            for m in re.finditer(r"\.\./scripts/" + re.escape(s) + r"((?: [^;)|\"]+)?)", l):
                out.append((s, [a for a in m.group(1).split() if a not in ("<<<",)]))
    return out

if __name__ == "__main__":
    if sys.argv[1:2] == ["--self-test"]:
        b1, n1 = e1(edge=1e-6, other=(1.0000001e-6,))     # planted false reason: "1e-6 and 1.0000001e-6 always agree"
        b6, n6 = e6(inband=True)                           # planted false reason: "the inner max is > 0 for IN-band values too"
        (_, f4, r4), = e4(moves=[("EPS", (lambda e: e * 1.001, "×1.001"))])   # planted false reason: "EPS ×1.001 changes nothing" (proves the patch path is live)
        ok = b1 > 0 and b6 > 0 and r4 >= 1e-12
        print(f"EQUIV CHECK SELF-TEST (three planted false reasons must be refuted): {'PASS' if ok else 'FAIL'} · 1e-6 vs 1.0000001e-6 disagree on {b1} of {n1} · in band, inner ≤ 0 on {b6} of {n6} · EPS ×1.001 moves B1 by {r4:.1e}")
        sys.exit(0 if ok else 1)
    rows = []
    b, n = e1(); rows.append(("E1", "drift_screen L23 1e-6 one float either side", b == 0, f"{b} disagreements in {n} comparisons"))
    b, n = e2(); rows.append(("E2", "drift_screen L23 2.22e-16 one float either side", b == 0, f"{b} disagreements in {n} comparisons"))
    b, n = e3(); rows.append(("E3", "drift_screen L17 N + 0.0 vs N ± 5e-324", b == 0, f"{b} differ of {n} values of N"))
    for name, flags, rel in e4(): rows.append(("E4", f"drift_screen L12 {name} one float", flags == 0 and rel < 1e-12, f"{flags} flags moved · largest relative change in B1 {rel:.1e}"))
    b, n = e5(); rows.append(("E5", "drift_screen L68 rel_tol one float", b == 0, f"{b} of {n} rows with stored B1 ≠ recomputed"))
    b, n = e6(); rows.append(("E6", "variant_verdict L17 floor 0 vs -1", b == 0, f"inner max ≤ 0 on {b} of {n} out-of-band pairs"))
    C = calls(); many = [(s, a) for s, a in C if len(a) > 1]
    rows.append(("E7", "every gate call passes at most one argument", not many, f"{len(C)} calls · {len(many)} with more than one: {many[:3]}"))
    W = [(s, a) for s, a in C if any(x in ("--write", "--build") for x in a)]
    rows.append(("E8", "no gate call passes --write or --build", not W, f"{len(C)} calls · {len(W)} with --write/--build"))
    E9 = e9(); seen = all(not (p and c == 0) for _, p, c in E9)
    rows.append(("E9", "drift_screen L193/L194 guarded pair", seen and E9[0][1] is False and E9[0][2] == 1, " · ".join(f"{n}: printed PASS {p}, exit {c}" for n, p, c in E9)))
    for i, what, ok, how in rows: print(f"{i} {'LIT ' if ok else 'DEAD'} {what}: {how}")
    print(f"EQUIV CHECK: {'PASS' if all(r[2] for r in rows) else 'FAIL'} ({sum(r[2] for r in rows)} of {len(rows)} reasons hold)")
    sys.exit(0 if all(r[2] for r in rows) else 1)
