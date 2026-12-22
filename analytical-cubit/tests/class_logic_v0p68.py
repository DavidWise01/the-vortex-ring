#!/usr/bin/env python3
"""v0+68: rerun on v0+68's source (the class sweeps stop at the first failing class). v0+67: rerun on v0+67's source (an outside-edge probe in the class sweeps). v0+66: catches that come from the check's logic, not from rounding (calls M1–M4, and the Lean clearing for L220–L221).
v0+65 found two caught mutants on the class lines that equal the original over the reals: `tol / 2 → tol / 1`, an inside move of the
whole tolerance, which sits on the boundary and so counts as inside. Only float rounding caught them. check_clean now names the inside
move once (d_in = tol / 2, d2_in = tol2 / 2) and adds a margin probe, within(1.5 · d_in): 0.75·tol for the original, inside; 1.5·tol for
the mutant, past the tolerance on purpose.
  class_logic_v0p66.py              the class proofs on v0+66's survivors (every class with a tolerance), as v0+65's on v0+64's
  class_logic_v0p66.py --exact      the two `tol / 2 → tol / 1` mutants, now and on v0+65's source: the class sweep in exact Fractions,
                                    and z3 over the reals (known-bad: without the margin, both are equal to the original exactly)
  class_logic_v0p66.py --reals      caught mutants on the class lines that equal the original over the reals (caught only by rounding)
  class_logic_v0p66.py --clearing   z3: the cleared-denominator forms Lean's Corner uses equal the rational statements"""
import ast, json, os, re, subprocess, sys
from fractions import Fraction
import z3
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
import class_proof_v0p65 as P
CC = P.CC; REC = os.path.join(AC, "records", "mutants-v0p68-kinds.json"); CJ = os.path.join(AC, "records", "conjuncts-v0p68.json")
CLASS_LINES = (103, 104, 109, 110)   # v0+68: the sweeps gained a line each
def pair_of(L, src):   # v0+68: by the line's text, so the same function reads v0+65's source (class lines 103–104, 108–109) and this one's
    return [L - 2, L - 1] if "+= within" in src.split("\n")[L - 1] else [L - 1, L]
def paired(src, rows, M):
    muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts)); return muts
def classes():
    p = json.load(open(os.path.join(AC, "records", "precision.json")))
    d = {c: t for c, t in p["classes"].items() if not t.get("none")}; d.update({"syn-half": {"abs": 0.005, "rel": 0.01}, "syn-big": {"abs": 4.0}}); return d
def exact_count(src, lines):
    """the class sweep's count for these two statements, every class, in exact Fractions (abs and rel read from their decimal text)"""
    w = re.search(r"^def within\(.*?(?=^\S)", src, re.M | re.S).group(0); ns = {}; exec(w, ns)
    n = 0
    for t in classes().values():
        tf = {k: Fraction(repr(v)) for k, v in t.items() if k in ("abs", "rel")}
        loc = dict(ns, t=tf, inout=0, inout2=0)
        for l in lines: exec(re.sub(r"(?<![\w.])(\d+\.\d+(?:e-?\d+)?|\d+)(?![\w.])", lambda m: f"Fraction('{m.group(1)}')", l.split("   #")[0].strip()), dict(loc, Fraction=Fraction), loc)
        n += loc["inout"] + loc["inout2"]
    return n
def half_to_one(src, rows, muts, M):
    """the mutants that turn the inside move tol / 2 (tol2 / 2) into tol / 1"""
    sl = src.split("\n"); out = []
    for r, m in zip(rows, muts):
        if r["line"] not in CLASS_LINES or r["change"] != "2 → 1": continue
        if "CC_DETAIL" in sl[r["line"] - 1]: continue   # v0+68: on v0+65's source line 110 is the detail print, not a class line
        ml = M.apply_kind(src, m).split("\n")
        if re.search(r"tol2? / 1(?!\d)", ml[r["line"] - 1]) and not re.search(r"tol2? / 1(?!\d)", sl[r["line"] - 1]): out.append((r, m))
    return out
def judge(src, r, m, M):
    sl = src.split("\n"); ml = M.apply_kind(src, m).split("\n"); pr = pair_of(r["line"], src)
    o, mu = [sl[j] for j in pr], [ml[j] for j in pr]
    return exact_count(src, o) != exact_count(src, mu), P.prove(o, mu, "domain")[0]
if __name__ == "__main__":
    import mutate_gate as M
    a = sys.argv[1:]
    if a == ["--clearing"]:
        A0, R0, D0 = z3.Ints("A R D"); Ar, Rr, Dr = [z3.ToReal(x) for x in (A0, R0, D0)]; dom = z3.And(D0 > 0, A0 >= 0, R0 >= 0, R0 < D0)
        ab, rl = Ar / Dr, Rr / Dr; tol = ab + rl * 10; d_in = tol / 2; out_d = 2 * tol / (1 - rl); T = A0 + 10 * R0
        def within(x, y): return P.zabs(x - y) <= ab + rl * P.zmax(P.zabs(x), P.zabs(y))
        res = []
        for name, rat, nat in (("inside", within(10, 10 + d_in), T * D0 <= 2 * T * D0 + R0 * T), ("outside within", within(10, 10 + out_d), 2 * T <= T)):
            s = z3.Solver(); s.add(dom, rat != nat); res.append((name, str(s.check())))
        ok = all(v == "unsat" for _, v in res)
        print(f"CLEARING v0+68: {'PASS' if ok else 'FAIL'} · Lean's Corner, against the rational statements (abs = A/D, rel = R/D, D > 0, R < D): "
              + " · ".join(f"{n}: {'equal' if v == 'unsat' else v}" for n, v in res)); sys.exit(0 if ok else 1)
    src = open(CC).read(); rows = json.load(open(REC))["scripts"]["check_clean.py"]["after_fix"]
    try: muts = paired(src, rows, M)
    except AssertionError:   # v0+67: check_clean changed; v0+66's rows no longer pair with it
        tag = {"--exact": "EXACT v0+68", "--reals": "CAUGHT BY ROUNDING v0+68"}.get((a or [""])[0], "CLASS PROOFS v0+68")
        print(f"{tag}: carried to v0+69 (check_clean changed, so v0+68's rows no longer pair with it; tests/class_logic_v0p69.py)"); sys.exit(0)
    sl = src.split("\n")
    if a == ["--exact"]:
        now = [(r, judge(src, r, m, M)) for r, m in half_to_one(src, rows, muts, M)]
        old = subprocess.run(["git", "-C", AC, "show", "e42d83c:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
        r65 = json.load(open(os.path.join(AC, "records", "mutants-v0p64-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]; m65 = paired(old, r65, M)
        was = [(r, judge(old, r, m, M)) for r, m in half_to_one(old, r65, m65, M)]
        ok = len(now) == 2 and all(r["outcome"] == "CAUGHT" and d and v == "sat" for r, (d, v) in now) and len(was) == 2 and all(not d and v == "unsat" for r, (d, v) in was)
        f = lambda xs: "; ".join(f"line {r['line']} {r['outcome']}, exact count {'differs' if d else 'equal'}, reals {'differ' if v == 'sat' else 'equal'}" for r, (d, v) in xs)
        print(f"EXACT v0+68: {'PASS' if ok else 'FAIL'} · tol / 2 → tol / 1 with the margin probe: {f(now)} · on v0+65's source, without it: {f(was)}"); sys.exit(0 if ok else 1)
    if a == ["--reals"]:
        hit = []; n = 0
        for r, m in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] != "CAUGHT" or r["line"] not in CLASS_LINES: continue
            pr = pair_of(r["line"], src); ml = M.apply_kind(src, m).split("\n"); n += 1
            if P.prove([sl[j] for j in pr], [ml[j] for j in pr], "domain")[0] == "unsat": hit.append(f"line {r['line']} {r['change']}")
        print(f"CAUGHT BY ROUNDING v0+68: of {n} caught mutants on the class lines ({', '.join(map(str, CLASS_LINES))}), {len(hit)} equal the original over the reals: {', '.join(hit) or 'none'}")
        sys.exit(0 if not hit else 1)
    want = {o["i"] for o in json.load(open(CJ))["rows"] if not o["killed_by"] and o["claim"] in ("classes-104", "classes-109")}
    res = []
    for r, m in zip(rows, muts):
        if r["mark"] != "code" or r["outcome"] == "CAUGHT" or M.surv_index(rows, r) not in want: continue
        pr = pair_of(r["line"], src); ml = M.apply_kind(src, m).split("\n"); res.append((r, P.prove([sl[j] for j in pr], [ml[j] for j in pr], "domain")[0]))
    ok = bool(res) and all(v == "unsat" for _, v in res)
    for r, v in res: print(f"  line {r['line']} {r['change']}: {'proved' if v == 'unsat' else v.upper()}")
    print(f"CLASS PROOFS v0+68: {'PASS' if ok else 'FAIL'} · {len(res)} survivors classes-104 and classes-109 back, each equal to the original for every class with a tolerance: proved {sum(v == 'unsat' for _, v in res)}")
    sys.exit(0 if ok else 1)
