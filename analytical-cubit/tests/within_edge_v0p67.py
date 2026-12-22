#!/usr/bin/env python3
"""v0+67: within's edge probed from outside (calls E1–E4). check_clean's class sweeps now also ask that a move of 1.25 × the edge,
tol / (1 − rel), is NOT within: 25% past the edge, decided by logic. The mutation tool has no comparison operators, so the mutants this
probe is for are written here, all on within's line: the comparator replaced (<, >=, >, ==, !=) and the allowance scaled by K (a looser
or tighter within). Each runs through check_clean's six gate lines in a copy of the tree, and the class sweep is counted in exact
fractions. A survivor is named, never dropped.
  within_edge_v0p67.py               this source (gate line 4ci)
  within_edge_v0p67.py --self-test   known-bad: v0+66's source, without the probe: K = 1.25 survives there
  within_edge_v0p67.py --clearing    z3: Lean's Step.within (T·D ≤ T·3R) equals the rational statement for the broken check's 1.5·tol"""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
import mutate_gate as M, class_logic_v0p66 as CL
LINES = ["4ay", "4ba", "4bi", "4bk", "4bl", "4ac"]
RHS = 't.get("abs", 0) + t.get("rel", 0) * max(abs(a), abs(b))'
ORIG = "return abs(a - b) <= " + RHS
FAMILY = [(f"<= → {op}", "return abs(a - b) " + op + " " + RHS) for op in ("<", ">=", ">", "==", "!=")] + \
         [(f"allowance × {k}", f"return abs(a - b) <= {k} * ({RHS})") for k in ("1.1", "1.25", "1.5", "2.5")]
def gate(src, chk):
    d = tempfile.mkdtemp(prefix="we67_"); t = os.path.join(d, "analytical-cubit")
    shutil.copytree(AC, t, ignore=shutil.ignore_patterns("__pycache__", ".lake", "*.olean", "*.ilean"))
    open(os.path.join(t, "scripts", "check_clean.py"), "w").write(src)
    sh = chk.split("\n"); ls = [l for h in LINES for l in sh if l.startswith(f'echo "{h} ')]
    try: return M.run_lines(t, ls)["fail"]
    finally: shutil.rmtree(d, ignore_errors=True)
def sweep(src):
    sl = src.split("\n"); i = next(k for k, l in enumerate(sl) if "inout += within(t, 10.0" in l); j = next(k for k, l in enumerate(sl) if "inout2 += within(t, 0.5" in l)
    return CL.exact_count(src, [sl[i - 1], sl[i]]) + CL.exact_count(src, [sl[j - 1], sl[j]])
def measure(src, chk):
    assert src.count(ORIG) == 1 and not gate(src, chk), "the unmutated copy must pass its gate lines"
    base = sweep(src); out = []
    for name, rep in FAMILY:
        m = src.replace(ORIG, rep); out.append((name, gate(m, chk), sweep(m) != base))
    return out
def fmt(out): return " · ".join(f"{n}: {'caught' if c else 'SURVIVES'}{', exact sweep differs' if e else ''}" for n, c, e in out)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--clearing"]:
        import z3
        A0, R0, D0 = z3.Ints("A R D"); Ar, Rr, Dr = [z3.ToReal(x) for x in (A0, R0, D0)]; ab, rl = Ar / Dr, Rr / Dr; tol = ab + rl * 10
        within = z3.If(1.5 * tol >= 0, 1.5 * tol, -1.5 * tol) <= ab + rl * (10 + 1.5 * tol)
        T = A0 + 10 * R0; s = z3.Solver(); s.add(D0 > 0, A0 >= 0, R0 >= 0, R0 < D0, within != (T * D0 <= T * (3 * R0))); r = str(s.check())
        print(f"STEP CLEARING v0+67: {'PASS' if r == 'unsat' else 'FAIL'} · the broken check's 1.5·tol within, against Lean's T·D ≤ T·(3·R): {'equal' if r == 'unsat' else r}"); sys.exit(0 if r == "unsat" else 1)
    if a == ["--self-test"]:
        old = subprocess.run(["git", "-C", AC, "show", "5be3da9:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
        chk = subprocess.run(["git", "-C", AC, "show", "5be3da9:analytical-cubit/scripts/check.sh"], capture_output=True, text=True, check=True).stdout
        out = dict((n, (c, e)) for n, c, e in measure(old, chk)); ok = not out["allowance × 1.25"][0] and out["allowance × 2.5"][0]
        print(f"WITHIN EDGE SELF-TEST (v0+66's source, no outside-edge probe): {'PASS' if ok else 'FAIL'} · " + fmt([(n, c, e) for n, (c, e) in out.items()])); sys.exit(0 if ok else 1)
    src = open(os.path.join(AC, "scripts", "check_clean.py")).read(); out = measure(src, open(os.path.join(AC, "scripts", "check.sh")).read())
    need = [o for o in out if o[0] in ("allowance × 1.25", "allowance × 1.5", "allowance × 2.5")]; ok = all(c and e for _, c, e in need)
    print(f"WITHIN EDGE v0+67: {'PASS' if ok else 'FAIL'} · with the outside-edge probe: " + fmt(out))
    print("WITHIN EDGE v0+67 · named survivors: " + (", ".join(n for n, c, _ in out if not c) or "none")); sys.exit(0 if ok else 1)
