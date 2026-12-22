#!/usr/bin/env python3
"""v0+65: the class claims proved, not sampled (calls P1–P4). classes-104 and classes-109 backed 6 logic survivors of check_clean, and
v0+64 checked them on 62 synthetic classes. Here the original statements and each mutant's are read from check_clean itself, turned into
real-arithmetic formulas, and z3 is asked for a class where the two booleans differ. "unsat" is a proof that none exists.
  domain   abs ≥ 0, 0 ≤ rel < 1, abs + rel > 0 (every class that has a tolerance); a class may leave abs or rel out (read as 0)
  stated   abs ≥ 0, 0 ≤ rel < 1 (the domain as first stated: it lets in the tolerance-free class)
  reach1   abs ≥ 0, 0 ≤ rel ≤ 1, abs + rel > 0 (the known-bad: out_d = 2·tol/(1 − rel) has no value at rel = 1)
The proof is over the reals; check_clean computes in floats (the 62-class grid is the float-side evidence).
  class_proof_v0p65.py               the proofs (gate line 4cg)
  class_proof_v0p65.py --self-test   known-bads: reach1 breaks the outside moves and and → or; the stated domain breaks and → or at
                                     abs = rel = 0, and that counterexample replays in Python; a caught mutant is never proved"""
import ast, json, os, sys, time
from fractions import Fraction
import z3
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
CC = os.path.join(AC, "scripts", "check_clean.py"); REC = os.path.join(AC, "records", "mutants-v0p64-kinds.json"); CJ = os.path.join(AC, "records", "conjuncts-v0p64.json")
A0, R0 = z3.Reals("abs rel"); HA, HR = z3.Bools("has_abs has_rel")   # a class may leave a field out: t.get then gives its default
A, R = z3.If(HA, A0, 0), z3.If(HR, R0, 0)   # what within() reads (its own defaults are 0)
DOMAINS = {"domain": z3.And(A >= 0, R >= 0, R < 1, A + R > 0), "stated": z3.And(A >= 0, R >= 0, R < 1), "reach1": z3.And(A >= 0, R >= 0, R <= 1, A + R > 0)}
def zabs(x): return z3.If(x >= 0, x, -x)
def zmax(x, y): return z3.If(x >= y, x, y)
def expr(n, env):
    """one expression of a class statement, as a z3 term"""
    if isinstance(n, ast.Constant): return z3.RealVal(Fraction(repr(n.value))) if isinstance(n.value, (int, float)) and not isinstance(n.value, bool) else n.value
    if isinstance(n, ast.Name): return env[n.id]
    if isinstance(n, ast.BinOp):
        a, b = expr(n.left, env), expr(n.right, env)
        return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.Div: lambda: a / b}[type(n.op)]()
    if isinstance(n, ast.UnaryOp):
        v = expr(n.operand, env)
        return z3.Not(v) if isinstance(n.op, ast.Not) else -v if isinstance(n.op, ast.USub) else v
    if isinstance(n, ast.BoolOp): return (z3.And if isinstance(n.op, ast.And) else z3.Or)(*[expr(v, env) for v in n.values])
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get":   # t.get("abs", 0) / t.get("rel", 0): the class's own field
        d = expr(n.args[1], env); return z3.If(HA, A0, d) if n.args[0].value == "abs" else z3.If(HR, R0, d)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "within":   # within(t, a, b): |a − b| ≤ abs + rel·max(|a|, |b|)
        a, b = expr(n.args[1], env), expr(n.args[2], env); return zabs(a - b) <= A + R * zmax(zabs(a), zabs(b))
    raise ValueError(ast.dump(n))
def meaning(lines):
    """the boolean a pair of statements adds to the count (inout or inout2), as a z3 formula"""
    env = {}; out = None
    for l in lines:
        for st in ast.parse(l.strip()).body:
            if isinstance(st, ast.Assign): env[st.targets[0].id] = expr(st.value, env)
            elif isinstance(st, ast.AugAssign) and isinstance(st.value, (ast.BoolOp, ast.UnaryOp, ast.Call, ast.Compare)): out = expr(st.value, env)
    return out
def claimed():
    """the survivors classes-104 and classes-109 back: (row, mutant, the original pair of lines, the mutated pair)"""
    import mutate_gate as M
    src = open(CC).read(); sl = src.split("\n"); rows = json.load(open(REC))["scripts"]["check_clean.py"]["after_fix"]
    muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
    want = {o["i"]: o for o in json.load(open(CJ))["rows"] if not o["killed_by"] and o["claim"] in ("classes-104", "classes-109")}
    out = []
    for r, m in zip(rows, muts):
        if r["mark"] != "code" or r["outcome"] == "CAUGHT": continue
        i = M.surv_index(rows, r)
        if i in want: L = r["line"]; ml = M.apply_kind(src, m).split("\n"); out.append((r, m, [sl[L - 2], sl[L - 1]], [ml[L - 2], ml[L - 1]]))
    return out, src, rows, muts, M
def prove(orig, mut, dom):
    s = z3.Solver(); s.set("timeout", 60000); s.add(DOMAINS[dom], meaning(orig) != meaning(mut)); t0 = time.time(); r = s.check()
    return str(r), (s.model() if r == z3.sat else None), time.time() - t0
def val(model, v):
    v = {id(A): A, id(R): R}.get(id(v), v)
    x = model.eval(v, model_completion=True); return Fraction(x.as_fraction()) if z3.is_rational_value(x) else x
def grid_agrees(orig, mut):
    """the 62 synthetic classes and precision.json's, in floats, as check_clean runs them: the mutant's boolean equals the original's"""
    import conjuncts_v0p64 as C
    ok = True
    for t in {**C.declared(), **C.GRID}.values():
        cnt = C.class_count(open(CC).read(), [], {"x": t})
        ok = ok and cnt([l for l in orig]) == cnt([l for l in mut])
    return ok
if __name__ == "__main__":
    try: cl, src, rows, muts, M = claimed()
    except AssertionError:   # v0+66: check_clean changed; v0+64's rows no longer pair with it
        tag = {"--self-test": "CLASS PROOFS SELF-TEST", "--reals": "CAUGHT BY ROUNDING v0+65"}.get((sys.argv[1:] or [""])[0], "CLASS PROOFS v0+65")
        print(f"{tag}: carried to v0+66 (check_clean changed, so v0+64's rows no longer pair with it; tests/class_logic_v0p66.py)"); sys.exit(0)
    if sys.argv[1:] == ["--self-test"]:
        r1 = [prove(o, m, "reach1")[0] for r, _, o, m in cl]; st = [prove(o, m, "stated") for r, _, o, m in cl]
        outside = [r for (r, _, o, m) in cl if "and → or" in r["change"] or "- out" in m[1].split("and not")[-1] or "- out" in m[1]]
        sat1 = sum(x == "sat" for x in r1); want1 = sum(1 for (r, _, o, m) in cl if "and → or" in r["change"] or ("- out" in m[1]))
        and_or = [(r, o, m, x) for (r, _, o, m), x in zip(cl, st) if "and → or" in r["change"]]
        replay = []
        for r, o, m, (res, model, _) in and_or:
            if res != "sat": replay.append(False); continue
            t = {"abs": float(val(model, A)), "rel": float(val(model, R))}
            import conjuncts_v0p64 as C
            cnt = C.class_count(src, [], {"x": t}); replay.append(t == {"abs": 0.0, "rel": 0.0} and cnt(o) != cnt(m))
        others_hold = all(x[0] == "unsat" for (r, _, o, m), x in zip(cl, st) if "and → or" not in r["change"])
        # control: a mutant the gate catches, on the same lines, must not be provable
        caught = next((r, mm) for r, mm in zip(rows, muts) if r["line"] == cl[0][0]["line"] and r["change"] == "drop not" and r["outcome"] == "CAUGHT")
        L = caught[0]["line"]; sl = src.split("\n"); ml = M.apply_kind(src, caught[1]).split("\n"); cres = prove([sl[L - 2], sl[L - 1]], [ml[L - 2], ml[L - 1]], "domain")[0]
        ok = sat1 == want1 == 4 and len(r1) - sat1 == 2 and len(and_or) == 2 and all(replay) and others_hold and cres == "sat"
        print(f"CLASS PROOFS SELF-TEST (rel allowed to reach 1; the domain as first stated; a caught mutant): {'PASS' if ok else 'FAIL'} · "
              f"rel allowed to reach 1: sat {sat1}, proved {len(r1) - sat1} · the domain as stated: and → or sat {sum(x[3][0] == 'sat' for x in and_or)} "
              f"(abs = rel = 0, replayed in Python: {'differs' if all(replay) else 'DOES NOT DIFFER'}), the four + → - proved {others_hold} · "
              f"a caught mutant (line {L} drop not): {cres}")
        sys.exit(0 if ok else 1)
    if sys.argv[1:] == ["--reals"]:   # [nobody asked] caught mutants on the class lines that are the original over the reals: caught only by rounding
        sl = src.split("\n"); hit = []; n = 0
        for r, mm in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] != "CAUGHT" or r["line"] not in (104, 108, 109): continue
            L = r["line"]; pair = [L - 2, L - 1] if L != 108 else [L - 1, L]; ml = M.apply_kind(src, mm).split("\n"); n += 1
            if prove([sl[j] for j in pair], [ml[j] for j in pair], "domain")[0] == "unsat": hit.append(f"line {L} {r['change']}")
        print(f"CAUGHT BY ROUNDING v0+65: of {n} caught mutants on the class lines (104, 108, 109), {len(hit)} equal the original over the reals, so only float rounding catches them: {', '.join(hit) or 'none'}")
        sys.exit(0)
    res = []
    for r, m, o, mu in cl:
        verdict, model, secs = prove(o, mu, "domain"); res.append((r, verdict, secs, grid_agrees(o, mu)))
    ok = len(res) == 6 and all(v == "unsat" and g and s < 10 for r, v, s, g in res)
    for r, v, s, g in res: print(f"  line {r['line']} {r['change']}: {'proved' if v == 'unsat' else v.upper()} · the grid agrees: {g}")
    print(f"CLASS PROOFS v0+65: {'PASS' if ok else 'FAIL'} · {len(res)} claimed survivors on lines 104 and 109, each equal to the original for every class with "
          f"abs ≥ 0, 0 ≤ rel < 1, abs + rel > 0: proved {sum(v == 'unsat' for _, v, _, _ in res)} (z3 {z3.get_version_string()}, each under 10 s: {all(s < 10 for _, _, s, _ in res)})")
    sys.exit(0 if ok else 1)
