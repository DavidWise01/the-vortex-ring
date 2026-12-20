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

# ---- v0+51: E10–E17, the survivors of ci_watch, machines, mode_policy and kappa_sweep (records/mutants-v0p51-kinds.json) ----
KREC = os.path.join(ROOT, "records", "mutants-v0p51-kinds.json")
K57 = os.path.join(ROOT, "records", "mutants-v0p57-kinds.json")
def latest_rec(s, default):
    """v0+57: a script re-run in v0+57 (jump_sim, kappa_sweep) is paired with that record; its source changed, so the older one no longer pairs"""
    return K57 if os.path.exists(K57) and s in json.load(open(K57))["scripts"] else default
def surv_mutants(s):
    """(row, mutant) for each survivor in code under test, paired with its mutant by position (the record lists them in generation order)"""
    import mutate_gate as M
    src = open(os.path.join(ROOT, "scripts", s)).read(); rows = json.load(open(latest_rec(s, KREC)))["scripts"][s]["after_fix"]; muts = M.kind_mutants(src) + M.float_mutants(src)
    assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts)), s + ": record no longer matches the source"
    return src, [(r, m) for r, m in zip(rows, muts) if r["mark"] == "code" and r["outcome"] != "CAUGHT"]
def load_mutant(s, src, m):
    import mutate_gate as M
    path = os.path.join(ROOT, "scripts", s); ns = {"__name__": "equiv", "__file__": path}; exec(compile(M.apply_kind(src, m), path, "exec"), ns); return ns
def e10(extra=()):
    """kappa_sweep L16 (K, EPS) and L20 (the bound formulas): each mutant's judge() recomputed on all 109 stored rows; flags that flip. Plus the record's margins."""
    import kappa_sweep as KS
    R = json.load(open(KS.OUT))["rows"]; src, sv = surv_mutants("kappa_sweep.py")
    ms = [m for r, m in sv if r["line"] == 20 or (r["line"] == 16 and "2e-6" not in r["change"])] + list(extra)
    flips = 0
    for m in ms:
        J = load_mutant("kappa_sweep.py", src, m)["judge"] if not callable(m) else m
        flips += sum(1 for r in R for k, v in J(r).items() if v != KS.judge(r)[k])
    b = lambda r: (KS.K * r["kappa"] * KS.EPS * (1 + r["norm"]), KS.K * r["kappa"] * KS.EPS * (r["N"] + r["norm"]), KS.K * r["D_sim"])
    mg = [min((x / r["D_LD"]) if x >= r["D_LD"] else (r["D_LD"] / x if x > 0 else float("inf")) for r in R if r["D_LD"] > 0 for x in [b(r)[i]]) for i in range(3)]
    return flips, len(ms), len(R), mg
def e11():
    """kappa_sweep: T_STEP is read only inside --build; moves() is called only in --self-test (one numeric pair, so max's default is never taken) and --build; no gate call passes --build"""
    import ast
    src = open(os.path.join(ROOT, "scripts", "kappa_sweep.py")).read(); T = ast.parse(src)
    blk = {}
    for n in ast.walk(T):
        if isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and isinstance(n.test.comparators[0], ast.List) and n.test.comparators[0].elts and isinstance(n.test.comparators[0].elts[0], ast.Constant):
            blk[n.test.comparators[0].elts[0].value] = (n.lineno, n.end_lineno)
    inb = lambda ln, k: blk[k][0] <= ln <= blk[k][1]
    ts = [n.lineno for n in ast.walk(T) if isinstance(n, ast.Name) and n.id == "T_STEP" and isinstance(n.ctx, ast.Load)]
    mv = [n.lineno for n in ast.walk(T) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "moves"]
    C = [a for sc, a in calls_of(["kappa_sweep.py"])]
    return dict(t_step_reads=len(ts), outside_build=[l for l in ts if not inb(l, "--build")], moves_calls=len(mv), outside=[l for l in mv if not (inb(l, "--build") or inb(l, "--self-test"))], build_calls=sum("--build" in a for a in C), calls=len(C))
def calls_of(scripts):
    global SCRIPTS
    keep = SCRIPTS; SCRIPTS = scripts
    try: return calls()
    finally: SCRIPTS = keep
def e13():
    """record facts: kappa (no outside-law row with D_LD ≤ 0; D_LD ≥ 0 everywhere; the recheck lists nothing), mode_policy (every class cleared in full, so b[1] = b[0])"""
    import kappa_sweep as KS, mode_policy as MP
    R = json.load(open(KS.OUT))["rows"]; O = [r for r in R if r["outside"]]
    P = json.load(open(MP.OUT)); by = {}
    for r in MP.judge(P["rows"]): b = by.setdefault((r["cls"], r["policy"]), [0, 0]); b[0] += 1; b[1] += r["cleared"]
    return dict(o_zero=sum(r["D_LD"] <= 0 for r in O), neg=sum(r["D_LD"] < 0 for r in R), recheck_diff=sum({k: r[k] for k in ("kappa_cov", "rec_cov", "sim_cov")} != KS.judge(r) for r in R),
                classes=len(by), full=sum(b[0] == b[1] for b in by.values()))
def e14():
    """mode_policy L11: a script run directly already has its own folder at sys.path[0], so inserting it again at 0, 1 or -1 changes no lookup. Probe run from scripts/ (lesson 084)."""
    import subprocess
    f = os.path.join(ROOT, "scripts", "_probe51_path.py")
    open(f, "w").write("import os, sys\nHERE = os.path.dirname(os.path.abspath(__file__))\nprint(sys.path[0] == HERE)\n")
    try: out = subprocess.run([sys.executable, f], capture_output=True, text=True).stdout.strip()
    finally: os.unlink(f)
    return out == "True"
def e15(seps=("Q", "##["), n=7):
    """machines L14: s.split(x, 1)[0] == s.split(x, 2)[0] for every string (brute force); [1] differs only when x occurs twice. Then the real job logs: no CLEAN: FAIL before the
    real check's line, and that step runs under bash -e with the check before its self-tests, so a failing job carries one"""
    import itertools
    same0 = diff1 = tot = 0; two = 0
    for x in seps:
        al = ["a", x]
        for L in range(n + 1):
            for t in itertools.product(al, repeat=L):
                st = "".join(t); tot += 1; same0 += st.split(x, 1)[0] == st.split(x, 2)[0]
                if st.count(x) >= 1:
                    d = st.split(x, 1)[1] != st.split(x, 2)[1]; diff1 += d; two += d and st.count(x) < 2
    wf = open(os.path.join(os.path.dirname(ROOT), ".github", "workflows", "analytical-cubit-gate.yml")).read()
    step = wf[wf.index("check_clean.py --verdicts"):]; order = step.index("check_clean.py\n") < step.index("check_clean.py --self-test\n")
    return dict(total=tot, same0=same0, diff1_with_one=two, order=order, shell_set="shell:" in wf)
def e16():
    """machines L28: check() reads only 'run' and 'cpu' from a disagreement, so the injected record's other fields can't change its output"""
    import ast
    src = open(os.path.join(ROOT, "scripts", "machines.py")).read(); T = ast.parse(src)
    f = next(n for n in ast.walk(T) if isinstance(n, ast.FunctionDef) and n.name == "check")
    keys = sorted({c.args[0].value for c in ast.walk(f) if isinstance(c, ast.Call) and getattr(c.func, "attr", "") == "get" and isinstance(c.func.value, ast.Name) and c.func.value.id == "b"})
    subs = [n for n in ast.walk(f) if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == "b"]
    return keys, len(subs)
def e17(both=False):
    """machines L32, the guarded pair again: with a second fault planted (check() counts but no longer names), each `and → or` alone leaves the gate seeing a failure
    (the Lean Guard theorems). both=True plants both flips at once: the gate must then be fooled, which is what makes the single-flip result informative."""
    import subprocess
    src = open(os.path.join(ROOT, "scripts", "machines.py")).read()
    base = src.replace("\"\".join(f\"\\n   disagreed: run {b.get('run')} {b.get('cpu')}\" for b in bad)", "\"\"", 1); assert base != src
    W = ('"PASS (caught)" if rc == 1 and named else', '"PASS (caught)" if rc == 1 or named else'); X = ("sys.exit(0 if rc == 1 and named else 1)", "sys.exit(0 if rc == 1 or named else 1)")
    cases = [("both flips", base.replace(*W).replace(*X))] if both else [("control", base), ("PASS word and → or", base.replace(*W)), ("exit and → or", base.replace(*X))]
    res = []
    for name, s in cases:
        if name != "control": assert s != base, name
        f = os.path.join(ROOT, "scripts", "_tmp51_machines.py"); open(f, "w").write(s)
        try: r = subprocess.run([sys.executable, f, "--self-test-check"], capture_output=True, text=True)
        finally: os.unlink(f)
        res.append((name, "PASS (caught)" in r.stdout, r.returncode))
    return res

# ---- v0+54: E18–E21, the survivors of machines.py (with its window code) and calls_order.py (records/mutants-v0p54-kinds.json) ----
def _out(*a):
    import subprocess
    return subprocess.run([sys.executable, *a], capture_output=True, text=True).stdout
def e18(lines=None):
    """`and → or` on a self-test's own conjunction: every conjunct is True on the passing run, read from the values each self-test prints
    (Lean MCDC.and_or_agree_at_TT: a passing run alone can't tell `and` from `or`)"""
    S = os.path.join(ROOT, "scripts")
    L = lines or dict(co=_out(os.path.join(S, "calls_order.py"), "--self-test"), wi=_out(os.path.join(S, "calls_order.py"), "--self-test-witness"), mw=_out(os.path.join(S, "machines.py"), "--self-test-window"))
    v = lambda pat, t: re.search(pat, t).group(1) == "True"
    co = L["co"]; wi = L["wi"]; mw = L["mw"]
    conj = dict(
        calls_order_L52=[not v(r"with records: alone (\w+)", co), v(r"after the records: alone (\w+)", co), not v(r"first of its turn (\w+) · control", co), v(r"control: alone (\w+)", co), v(r"control: alone \w+, first of its turn (\w+)", co)],
        calls_order_L100=[v(r"alone then work (\w+)", wi), not v(r"together (\w+)", wi), not v(r"work first elsewhere (\w+)", wi), v(r"alone twice (\w+)", wi), v(r"earliest kept (\w+)", wi), not v(r"later pushes either side (\w+)", wi)],
        machines_L47=["full (3, True)" in mw, "cut (2, False)" in mw, "check exit 1," in mw, v(r"said FAIL (\w+)", mw)])
    return {k: (sum(x), len(x)) for k, x in conj.items()}
def e19():
    """index substitutes on the passing run: each index the survivors change ([0] → [-1], [0] → [1], [1] → [2], [1] → [0]) lands on a value of the same truth as the one it replaced"""
    import calls_order as C
    got = []; oj, ow = C.judge, C.witnessed
    C.judge = lambda *a: (got.append(("judge", a[2], oj(*a))), got[-1][2])[1]
    C.witnessed = lambda *a: (got.append(("witnessed", None, ow(*a))), got[-1][2])[1]
    try:
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()): C.self_test(); C.self_test_witness()
    finally: C.judge, C.witnessed = oj, ow
    T = {nn: t for k, nn, t in got if k == "judge"}; d = [t for k, _, t in got if k == "witnessed"][3]   # the fourth witnessed call is case d
    swaps = [(T[3], 0, -1), (T[4], 0, -1), (T[4], 0, 1), (T[4], 1, 2), (T[4], 1, 0), (d, 0, 1), (d, 0, -1)]   # the tuples and indices the surviving constants touch
    same = sum(bool(t[i]) == bool(t[j]) for t, i, j in swaps)
    printed_equal = T[4][0] == T[4][1]                                                                          # L54: the two control fields printed side by side
    return same, len(swaps), printed_equal
def e20():
    """test inputs whose change keeps the case on the same side of its rule: machines' window fixture dates (L40), calls_order's nn in judge calls (L51)"""
    src = open(os.path.join(ROOT, "scripts", "machines.py")).read(); ns = {}
    i = src.index("def window("); exec(src[i:src.index("\nif ", i)], ns); W = ns["window"]   # the function alone, up to the next top-level statement
    after = {"c3", "c2", "c1"}; pin = "2026-01-02T00:00:00Z"; kept = tot = 0
    for days in [(6, 4, 3), (4, 4, 3), (5, 5, 3), (5, 3, 3), (5, 4, 4), (5, 4, 2)]:   # the six date mutants of L40
        full = [dict(headSha=s, createdAt=f"2026-01-0{i}T00:00:00Z") for i, s in zip(days, ("c3", "c2", "c1"))] + [dict(headSha="old", createdAt="2026-01-01T00:00:00Z")]
        tot += 1; kept += W(full, after, pin) == (3, True) and W(full[:2], after, pin) == (2, False)
    subj = {3: "analytical-cubit v0+3 work: the records first"}   # the parent subject of the scratch repo's v0p3 calls commit (calls_order.self_test)
    rb = [(nn, subj[orig].startswith(f"analytical-cubit v0+{nn - 1}")) for orig, nn in ((3, 2),)]   # k3 with nn 2: rule (b) must stay False
    import inspect, calls_order as C   # k2 is checked on rule (a) alone: the part of judge() that decides (a) must read no nn
    k2_rule_a_only = "nn" not in inspect.getsource(C.judge).split("files == [path]")[0].split("first = adds[-1]")[1]
    return kept, tot, all(not b for _, b in rb), k2_rule_a_only
def e21():
    """history facts: each calls file was added once (so adds[-1] = adds[0]); at least 2 calls files under the rule (so 's' if n != 1 = 's' if n != 0)"""
    import calls_order as C, subprocess
    repo = subprocess.run(["git", "-C", ROOT, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    nums = C.calls_numbers(); adds = {n: len(C.git(repo, "log", "--diff-filter=A", "--format=%H", "--", f"analytical-cubit/records/calls-v0p{n}.md").split()) for n in nums}
    return sum(v == 1 for v in adds.values()), len(adds), len([n for n in nums if n >= C.FROM])

# ---- v0+56: E26, the survivors of kernel_spreads and kernel_variants (records/mutants-v0p56-kinds.json, after_fix) ----
def e26():
    """kernel scripts: the gate calls each with at most one argument and never --compare or --write (a[:1] vs a[:2], a[:0]); every spread row in
    results-v0p21b.json has an even count (len % 2 vs len % 1 both take the even-median branch); no cpu name this machine or the record has seen
    holds a second colon (split maxsplit 1 vs 2); the probe's keys are literals that no environment variable reaches (runs[CORES[0]] vs [1], [-1])"""
    import ast, re as _re
    C = calls_of(["kernel_spreads.py", "kernel_variants.py"]); many = sum(len(a) > 1 for _, a in C); mode = sum(any(x in ("--compare", "--write") for x in a) for _, a in C)
    sp = json.load(open(os.path.join(ROOT, "records", "results-v0p21b.json")))["spread"]; odd = sum(len(v) % 2 for v in sp.values())
    names = set(_re.findall(r'"cpu": "([^"]*)"', open(os.path.join(ROOT, "records", "machines.json")).read()))
    try: here = {l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")}
    except OSError: here = set()
    colon = sum(":" in n for n in names | here)   # v0+56b: this machine's name is checked but not counted in the printed number (CI's is already on record, so the count moved by machine)
    t = ast.parse(open(os.path.join(ROOT, "tests", "kernel_probe.py")).read())
    loops = [n for n in ast.walk(t) if isinstance(n, (ast.For, ast.comprehension))]
    def lit(x):
        try: ast.literal_eval(x); return isinstance(x, ast.Tuple)
        except ValueError: return False
    literal = all(lit(n.iter) for n in loops)   # (-4000.0, …) is a tuple of unary minus on constants: literal_eval, not isinstance Constant
    env = any(isinstance(n, ast.Attribute) and n.attr == "environ" for n in ast.walk(t))
    import kernel_spreads as KS   # kernel_variants L33: the 1% bar printed at 2 digits is the same for 0.01 one float up or down, for both bars on record
    flips = sum(f"{c * b:.1e}" != f"{0.01 * b:.1e}" for b in KS.BAR.values() for c in (math.nextafter(0.01, 1), math.nextafter(0.01, 0)))
    return len(C), many, mode, len(sp), odd, len(names), colon, len(loops), literal, env, flips
# ---- v0+55: E22–E25, the survivors of blind_sweep, jump_sim, sign_modes, ldx_sweep (records/mutants-v0p55-kinds.json) ----
K55 = os.path.join(ROOT, "records", "mutants-v0p55-kinds.json")
def surv55(s, lines):
    """(row, mutant source) for each after-fix survivor in code under test on the given lines, paired with its mutant by position"""
    import mutate_gate as M
    src = open(os.path.join(ROOT, "scripts", s)).read(); rows = json.load(open(latest_rec(s, K55)))["scripts"][s]["after_fix"]; muts = M.kind_mutants(src) + M.float_mutants(src)
    assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts)), s + ": record no longer matches the source"
    return src, [(r, M.apply_kind(src, m)) for r, m in zip(rows, muts) if r["mark"] == "code" and r["outcome"] != "CAUGHT" and r["line"] in lines]
def fn_from(src, name, extra=None):
    """one top-level function (and the module constants above it) from a source text, without running its __main__"""
    ns = dict(__name__="equiv55", __file__=os.path.join(ROOT, "scripts", "x.py")); ns.update(extra or {})
    head = src[:src.index("if __name__")]; exec(compile(head, "<mutant>", "exec"), ns); return ns[name], ns
def e22():
    """blind_sweep: fit_p's centring (L20, L21) — a slope needs only one variable centred, since Σ(a − x̄) = 0 and Σ(b − ȳ) = 0, checked on random data;
    RS (L18) — an exact power law gives its exponent for any positive RS, and RS reaches nothing else but --build; L29 — the leave-one-out needs avoid every changed candidate"""
    import random, math, blind_sweep as B
    rnd = random.Random(55); src, sv = surv55("blind_sweep.py", (18, 20, 21, 29)); worst = 0.0; rs_ok = loo_ok = 0; n_rs = n_loo = n_fit = 0
    rec = json.load(open(B.OUT))["loo"]; L = B.law_cases()
    for r, ms in sv:
        if r["line"] in (20, 21):
            f, _ = fn_from(ms, "fit_p"); n_fit += 1
            for _ in range(500):
                n = rnd.randint(3, 8); rs = sorted(rnd.uniform(0.5, 64) for _ in range(n)); ys = [rnd.uniform(1e-12, 1e-6) for _ in range(n)]
                a, b = f(rs, ys), B.fit_p(rs, ys); worst = max(worst, abs(a - b) / max(abs(b), 1e-300))
        elif r["line"] == 18:
            f, ns = fn_from(ms, "fit_p"); RS = ns["RS"]; n_rs += 1
            rs_ok += abs(f(RS, [3e-10 * x for x in RS]) - 1) < 1e-9 and abs(f(RS, [3e-10 * math.sqrt(x) for x in RS]) - 0.5) < 1e-9
        else:
            f, _ = fn_from(ms, "loo_of", dict(json=json, os=os)); n_loo += 1; loo_ok += f(L) == rec
    import ast
    T = ast.parse(open(os.path.join(ROOT, "scripts", "blind_sweep.py")).read())
    blk = [(n.lineno, n.end_lineno) for n in ast.walk(T) if isinstance(n, ast.If) and "--build" in ast.unparse(n.test)]
    rs_reads = [n.lineno for n in ast.walk(T) if isinstance(n, ast.Name) and n.id == "RS" and isinstance(n.ctx, ast.Load)]
    st = [(n.lineno, n.end_lineno) for n in ast.walk(T) if isinstance(n, ast.If) and "--self-test" in ast.unparse(n.test)]
    rs_elsewhere = [l for l in rs_reads if not any(a <= l <= b for a, b in blk + st)]
    return dict(fit=(n_fit, worst), rs=(rs_ok, n_rs, rs_elsewhere), loo=(loo_ok, n_loo))
def e23():
    """the four scripts' gate calls: at most one argument each, and none passes --build (so a[:1] = a[:2], and a[:0] or a[:2] never meets --build)"""
    C = calls_of(["blind_sweep.py", "jump_sim.py", "sign_modes.py", "ldx_sweep.py"])
    return len(C), sum(len(a) > 1 for _, a in C), sum("--build" in a for _, a in C)
def e24():
    """record facts behind jump_sim and sign_modes survivors: each mutant of crossing()/ksim() recomputed on the record equals it (L21, L22, L31);
    the printed JUMP line's touched values coincide (L67, L68); sign_modes: both of run()'s fields differ between modes (L16), and `or` picks the same law row (L57)"""
    import jump_sim as J, sign_modes as SM
    S = json.load(open(J.OUT)); src, sv = surv55("jump_sim.py", (21, 22, 31)); same = 0
    for r, ms in sv:
        f, ns = fn_from(ms, "crossing", dict(json=json, os=os)); k = ns["ksim"]
        same += all(f(j["moves"]) == j["c_shape"] for j in S["jumps"]) and k(S["law"]) == (S["k_sim"], S["k_need"])
    js = S["jumps"]; top1 = max(js, key=lambda j: j["stake"][1]); top2 = max(js, key=lambda j: j["stake"][2])
    printed = dict(no_flip_at_c_0_1_2=not [j for j in js if j["c_flip"] in (0, 1, 2)], top_same=top1 is top2)   # L68's three mutants live inside the c_flip == 1 list, empty on the record; L67 picks the top by stake[2], the same verdict
    # (v0+55: my first draft also claimed top10's stake[0] and stake[2] equal its stake[1]; E24 printed DEAD, both false, and neither backs a survivor)
    f1, r1, p1 = SM.run("fixed"), SM.run("random"), SM.run("plus")
    fields = dict(field0_differs=r1[0] != f1[0] and p1[0] != f1[0], field1_differs=str(r1[1]) != str(f1[1]) and str(p1[1]) != str(f1[1]))
    L = json.load(open(SM.OUT))["law"]; a = next(x for x in L if x["scorer"] == "run_calls_v5" and x["tag"] == "S1"); o = next(x for x in L if x["scorer"] == "run_calls_v5" or x["tag"] == "S1")
    return same, len(sv), printed, fields, a is o, S["k_need"]
def e25():
    """ldx_sweep: multiplying by ±1 equals dividing by ±1, bit for bit (L19); compare()'s defaults (L20) are never taken: every self-test fixture has a numeric row"""
    import random, ldx_sweep as LX
    rnd = random.Random(55); bad = 0
    for _ in range(100000):
        x = rnd.uniform(-1e6, 1e6) * 10 ** rnd.randint(-30, 30); s = rnd.choice((1, -1)); bad += (x * s) != (x / s)
    src = open(os.path.join(ROOT, "scripts", "ldx_sweep.py")).read(); st = src[src.index('if a[:1] == ["--self-test"]:'):src.index('if a[:1] == ["--build"]:')]
    fixtures = re.findall(r'\{"T": \[(.*?)\]\}', st); empty = sum("numeric=True" not in f for f in fixtures)
    return bad, len(fixtures), empty

if __name__ == "__main__":
    if sys.argv[1:2] == ["--self-test"]:
        b1, n1 = e1(edge=1e-6, other=(1.0000001e-6,))     # planted false reason: "1e-6 and 1.0000001e-6 always agree"
        b6, n6 = e6(inband=True)                           # planted false reason: "the inner max is > 0 for IN-band values too"
        (_, f4, r4), = e4(moves=[("EPS", (lambda e: e * 1.001, "×1.001"))])   # planted false reason: "EPS ×1.001 changes nothing" (proves the patch path is live)
        ok = b1 > 0 and b6 > 0 and r4 >= 1e-12
        import kappa_sweep as KS
        f10, _, _, _ = e10(extra=[lambda r: dict(kappa_cov=r["D_LD"] <= KS.K * r["kappa"] * KS.EPS * (1 + r["norm"]) / 1e3, rec_cov=KS.judge(r)["rec_cov"], sim_cov=KS.judge(r)["sim_cov"])])   # v0+51 planted: "the κ bound could shrink 1000× and change nothing"
        d15 = e15(seps=("Q",), n=5); (_, fooled, rc17), = e17(both=True)   # planted: "[1] never depends on maxsplit"; "the pair can't be fooled even with both flips"
        ok = ok and f10 > 0 and d15["total"] - d15["same0"] == 0 and fooled and rc17 == 0
        bad18 = e18(lines=dict(co="with records: alone False · after the records: alone True, first of its turn True · control: alone True, first of its turn True", wi="alone then work True · together False · work first elsewhere False · alone twice True, earliest kept True · later pushes either side False", mw="full (3, True) · cut (2, False) · check exit 1, said FAIL True"))   # planted: one conjunct False
        ok = ok and bad18["calls_order_L52"][0] < bad18["calls_order_L52"][1]
        print(f"EQUIV CHECK SELF-TEST (seven planted false reasons must be refuted): {'PASS' if ok else 'FAIL'} · 1e-6 vs 1.0000001e-6 disagree on {b1} of {n1} · in band, inner ≤ 0 on {b6} of {n6} · EPS ×1.001 moves B1 by {r4:.1e} · κ bound ÷1000 flips {f10} flags · with both flips the pair prints PASS {fooled}, exit {rc17} · one conjunct planted False: all-true {bad18['calls_order_L52'][0]} of 5")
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
    # v0+51
    f, nm, nr, mg = e10(); rows.append(("E10", "kappa_sweep L16 K, EPS and L20 the three bounds", f == 0, f"{nm} mutants × {nr} rows recomputed: {f} flags flip · smallest margin to a flip on the record: κ {mg[0]:.3g}×, rec {mg[1]:.3g}×, sim {mg[2]:.3g}×"))
    d = e11(); rows.append(("E11", "kappa_sweep T_STEP and moves() reached only by --build and --self-test", not d["outside_build"] and not d["outside"] and d["build_calls"] == 0, f"T_STEP read {d['t_step_reads']}× · outside --build {d['outside_build']} · moves() called {d['moves_calls']}× · outside --build/--self-test {d['outside']} · gate calls {d['calls']}, with --build {d['build_calls']}"))
    C = calls_of(["kappa_sweep.py"]); many = [a for _, a in C if len(a) > 1]
    rows.append(("E12", "kappa_sweep gate calls pass at most one argument", not many, f"{len(C)} calls · {len(many)} with more than one"))
    d = e13(); rows.append(("E13", "record facts: kappa D_LD and recheck, mode_policy full classes", d["o_zero"] == 0 and d["neg"] == 0 and d["recheck_diff"] == 0 and d["full"] == d["classes"], f"outside-law rows with D_LD ≤ 0: {d['o_zero']} · rows with D_LD < 0: {d['neg']} · recheck differs on {d['recheck_diff']} · mode classes cleared in full: {d['full']} of {d['classes']}"))
    ok14 = e14(); rows.append(("E14", "mode_policy L11 a script's folder is already sys.path[0]", ok14, f"probe from scripts/: sys.path[0] == its folder: {ok14}"))
    d = e15(); rows.append(("E15", "machines L14 maxsplit 1 vs 2", d["same0"] == d["total"] and d["diff1_with_one"] == 0 and d["order"] and not d["shell_set"], f"[0] equal on {d['same0']} of {d['total']} strings · [1] differs with one separator: {d['diff1_with_one']} · CI: the check runs before its self-tests: {d['order']} · default shell (bash -e): {not d['shell_set']}"))
    k16, s16 = e16(); rows.append(("E16", "machines L28 check() reads only run and cpu", k16 == ["cpu", "run"] and s16 == 0, f"keys read: {k16} · other subscripts of a disagreement: {s16}"))
    E17 = e17(); seen = all(not (p and c == 0) for _, p, c in E17)
    rows.append(("E17", "machines L32 guarded pair, second fault planted", seen and E17[0][1] is False and E17[0][2] == 1, " · ".join(f"{n}: printed PASS {p}, exit {c}" for n, p, c in E17)))
    # v0+54
    d = e18(); rows.append(("E18", "self-test conjunctions all True on the passing run (MC/DC)", all(a == b for a, b in d.values()), " · ".join(f"{k} {a} of {b}" for k, (a, b) in d.items())))
    a, b, pe = e19(); rows.append(("E19", "index substitutes land on values of the same truth", a == b and pe, f"{a} of {b} swaps keep their truth · the two printed control fields equal: {pe}"))
    k, t, rb, ra = e20(); rows.append(("E20", "test inputs keep their case on the same side", k == t and rb and ra, f"window fixture: {k} of {t} date mutants keep (3 of 3, reached) and (2, cut) · k3 with nn 2 still breaks rule (b): {rb} · k2's rule (a) reads no nn: {ra}"))
    o, n, u = e21(); rows.append(("E21", "history: each calls file added once, ≥ 2 under the rule", o == n and u >= 2, f"added once: {o} of {n} · under the rule: {u}"))
    # v0+55
    d = e22(); rows.append(("E22", "blind_sweep: fit_p centring, RS, leave-one-out candidates", d["fit"][1] < 1e-9 and d["rs"][0] == d["rs"][1] and not d["rs"][2] and d["loo"][0] == d["loo"][1],
                            f"{d['fit'][0]} fit_p mutants on 500 random fits each: worst relative change {d['fit'][1]:.1e} · {d['rs'][0]} of {d['rs'][1]} RS mutants keep p 1 and 0.5 · RS read outside --build/--self-test: {d['rs'][2]} · {d['loo'][0]} of {d['loo'][1]} candidate mutants recompute the recorded leave-one-out"))
    n, many, b = e23(); rows.append(("E23", "the four scripts' gate calls: one argument at most, never --build", many == 0 and b == 0, f"{n} calls · with more than one argument {many} · with --build {b}"))
    same, nsv, pr, fl, row, need = e24(); rows.append(("E24", "jump_sim and sign_modes record facts", same == nsv and all(pr.values()) and all(fl.values()) and row,
                            f"{same} of {nsv} crossing/ksim mutants recompute the record (need {need:.4g}) · JUMP line: " + ", ".join(f"{k} {v}" for k, v in pr.items()) + " · run(): " + ", ".join(f"{k} {v}" for k, v in fl.items()) + f" · and/or pick the same law row: {row}"))
    nc, many26, mode26, ns, odd, nn, colon, nl, lit26, env26, fl26 = e26(); rows.append(("E26", "kernel scripts: gate calls, spread counts, cpu names, probe keys, the printed bar",
        many26 == 0 and mode26 == 0 and odd == 0 and colon == 0 and nn >= 2 and nl >= 2 and lit26 and not env26 and fl26 == 0,
        f"{nc} calls · more than one argument {many26} · --compare/--write {mode26} · spread rows {ns}, odd counts {odd} · cpu names {nn}, with a colon {colon} · probe loops {nl}, all over literals {lit26}, reads the environment {env26} · 1% bar printed differently one float off {fl26} of 4"))
    bad, nf, empty = e25(); rows.append(("E25", "ldx_sweep: ±1 multiply = divide; defaults never taken", bad == 0 and empty == 0 and nf >= 3, f"x·s ≠ x/s for s = ±1 in {bad} of 100000 · self-test fixtures {nf}, without a numeric row {empty}"))
    for i, what, ok, how in rows: print(f"{i} {'LIT ' if ok else 'DEAD'} {what}: {how}")
    print(f"EQUIV CHECK: {'PASS' if all(r[2] for r in rows) else 'FAIL'} ({sum(r[2] for r in rows)} of {len(rows)} reasons hold)")
    sys.exit(0 if all(r[2] for r in rows) else 1)
