#!/usr/bin/env python3
"""v0+56: the mutation score, the standard way: killed ÷ (total − equivalent), per script, from each script's latest mutation record.
A survivor is EQUIVALENT only if no input, in any mode, can kill it; every other survivor is data-equivalent (other data, another mode,
a second argument or another record could). Tags go on survivors, not on reasons: some reasons (E15, E22) cover both kinds.
  default        the scores
  --equiv        a kill attempt for each survivor tagged equivalent: an exact decision or a brute-force search; it must find nothing
  --self-test    known-bad: three data-equivalent survivors tagged equivalent on purpose (E3, E6, machines' CLEAN: FAIL split);
                 each must be refuted by a constructed input that kills the real mutant"""
import json, math, os, re, sys, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import mutate_gate as M
R = lambda f: json.load(open(os.path.join(ROOT, "records", f)))["scripts"]

def latest():
    """(script, rows, code-under-test key, record) for each script's latest record; machines' v0+51 rows are superseded by v0+54's"""
    out = {}
    for s, v in R("mutants-v0p50-marks.json").items(): out[s] = ([dict(r, mark=r["branch_mark"]) for r in v["rows"]], "v0p50")
    for f, tag in (("mutants-v0p51-kinds.json", "v0p51"), ("mutants-v0p54-kinds.json", "v0p54"), ("mutants-v0p55-kinds.json", "v0p55"), ("mutants-v0p56-kinds.json", "v0p56")):
        if not os.path.exists(os.path.join(ROOT, "records", f)): continue
        for s, v in R(f).items():
            rows = v.get("after_fix") or v.get("first_run") or v.get("sample")
            if rows: out[s] = (rows, tag)
    return out

# the survivors that no input can kill: (script, line, change prefix, which occurrence on that line) → how that was shown
EQUIV = {("drift_screen.py", 23, "1e-6 →", None): "E1x: |b − n| for float b near a nonzero integer n lands only on spacings ≥ 2^-53; no such grid point lies between 1e-6 and either neighbouring float (decided exactly, every binade)",
         ("machines.py", 14, "1 → 2", "##["): "E15: [0] of a split is the same for maxsplit 1 and 2, for every string",
         ("machines.py", 33, "", None): "E16: check() never reads the injected record's rewritten field",
         ("blind_sweep.py", 20, "", None): "E22 + Lean Centring.numerator_indep: a slope needs only one column centred",
         ("blind_sweep.py", 21, "", None): "E22 + Lean Centring.numerator_indep: a slope needs only one column centred",
         ("ldx_sweep.py", 19, "", None): "E25: x·s = x/s for s = ±1, bit for bit",
         ("variant_verdict.py", 17, "0 → -1", None): "E6 + Lean Floor: the min runs over out-of-band variants only, where max(…, 0) = max(…, −1)",
         ("check_clean.py", "sys.argv[2:3] != []", "3 → 4", None): "EQ-slice: argv[2:3] and argv[2:4] are empty for exactly the same argv (v0+56's own new line)"}

def paired(s, rows):
    """each record row with its mutant's source, paired by position (the order the record was built in); asserted, not assumed"""
    src = open(os.path.join(HERE, s)).read(); muts = M.kind_mutants(src) + M.float_mutants(src)
    assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts)), s + ": the record no longer matches the source"
    return src, {id(r): m for r, m in zip(rows, muts)}

def tag(s, rows, r, pair=None):
    """equivalent or data; machines' line-14 survivors are told apart by the mutated text itself, not by counting occurrences"""
    for (ss, ln, pre, o), why in EQUIV.items():
        if isinstance(ln, str):   # matched by the line's text, for code whose line numbers move
            if ss != s or not r["change"].startswith(pre): continue
            src, P = pair or paired(s, rows)
            if ln in src.split("\n")[r["line"] - 1]: return "equivalent", why
            continue
        if ss != s or ln != r["line"] or not r["change"].startswith(pre): continue
        if o is not None:
            src, P = pair or paired(s, rows); line = M.apply_kind(src, P[id(r)]).split("\n")[ln - 1]
            if '.split("##[", 2)' not in line: continue
        return "equivalent", why
    return "data", None

def scores():
    tot_e = tot_s = 0; lines = []
    for s, (rows, rec) in sorted(latest().items()):
        code = [r for r in rows if r.get("mark") == "code" and r["outcome"] not in ("NOT VALID", "NOT RUN (sample)")]
        killed = sum(r["outcome"] == "CAUGHT" for r in code); sv = [r for r in code if r["outcome"] != "CAUGHT"]
        pair = paired(s, rows); eq = sum(tag(s, rows, r, pair)[0] == "equivalent" for r in sv); tot_e += eq; tot_s += len(sv)
        e = R(f"mutants-{rec}-kinds.json")[s] if rec != "v0p50" else {}
        sample = e.get("sample_meta") if "after_fix" not in e and "first_run" not in e else None
        raw = killed / len(code) if code else float("nan"); adj = killed / (len(code) - eq) if len(code) - eq else float("nan")
        note = f" · a SAMPLE of {sample['n']} of {sample['of']} mutants (seed {sample['seed']}), 95% Wilson {wilson(killed, len(code))}" if sample else ""
        lines.append(f"SCORE {s} ({rec}): killed {killed} / ({len(code)} − {eq} equivalent) = {100 * adj:.1f}% · raw {100 * raw:.1f}% · survivors {len(sv)}: equivalent {eq}, data {len(sv) - eq}{note}")
    return lines, tot_e, tot_s

def wilson(k, n, z=1.96):
    if n == 0: return "n/a"
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{100 * max(0, c - h):.0f}–{100 * min(1, c + h):.0f}%"

def mutant_src(s, line, change, occ=1):
    src = open(os.path.join(HERE, s)).read(); k = 0
    for m in M.kind_mutants(src) + M.float_mutants(src):
        if m[4] == line and m[5] == change:
            k += 1
            if k == occ: return src, M.apply_kind(src, m)
    raise KeyError((s, line, change, occ))

def fn(src, name, upto=None):
    """one top-level function from a source text, run in a fresh namespace without the script's top-level code"""
    i = src.index(f"def {name}("); j = src.index("\n", i)
    while True:
        k = src.find("\n", j + 1)
        nxt = src[j + 1:k if k != -1 else None]
        if k == -1 or (nxt and not nxt.startswith((" ", "\t", "#")) and nxt.strip()): break
        j = k
    ns = dict(re=re, json=json, os=os, math=math, sys=sys); exec(src[i:j + 1], ns); return ns[name]

def kill_e3():
    """drift_screen L17: row.get("norm", 0.0) → 5e-324, with a k the ladder uses (1…1000). With N a subnormal, k·e·N and k·e·(N + 5e-324)
    round to different subnormals when a half-step of the grid lies between them; the value (1e300) then makes the gap visible.
    The run time that does it is found here exactly, not pasted: about 5e-314 s, a strange row but a legal one"""
    a, b = mutant_src("drift_screen.py", 17, "0.0 → 5e-324 (next up)")
    ns_a, ns_b = dict(__file__=os.path.join(HERE, "drift_screen.py"), __name__="score"), dict(__file__=os.path.join(HERE, "drift_screen.py"), __name__="score")
    exec(a[:a.index("if __name__")], ns_a); exec(b[:b.index("if __name__")], ns_b)
    for k in (1000, 100, 10, 1):
        x = F(k * 1.11e-16)
        for j in range(1, 400):
            n = math.floor((j + F(1, 2)) / x)
            if not (x * n < j + F(1, 2) <= x * (n + 1)): continue
            t1 = n * 5e-324 * 2e-6
            for _ in range(81):
                row = dict(t1=t1, value=1e300, bar=0.0); p, q = ns_a["bound"](row, 1, k), ns_b["bound"](row, 1, k)
                if p != q: return p, q, k, t1
                t1 = math.nextafter(t1, math.inf)
    return 0.0, 0.0, None, None

def kill_e10():
    """kappa_sweep L16: K = 10 → 9. A row whose LD move is 9.5× its sim move: covered at K = 10, not at K = 9"""
    a, b = mutant_src("kappa_sweep.py", 16, "10 → 9")
    ns_a, ns_b = dict(__file__=os.path.join(HERE, "kappa_sweep.py"), __name__="score"), dict(__file__=os.path.join(HERE, "kappa_sweep.py"), __name__="score")
    exec(a[:a.index("if __name__")], ns_a); exec(b[:b.index("if __name__")], ns_b)
    row = dict(kappa=1.0, norm=0.0, N=1, D_sim=1.0, D_LD=9.5)
    return ns_a["judge"](row)["sim_cov"], ns_b["judge"](row)["sim_cov"]

def kill_split():
    """machines L14, the CLEAN: FAIL split's maxsplit 1 → 2: a log with the line twice. [1] then stops at the second, and the listing loses a record"""
    a, b = mutant_src("machines.py", 14, "1 → 2", 1)
    log = "FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\nCLEAN: FAIL, the gate changed tracked records:\n   analytical-cubit/scripts/__pycache__/a.cpython-313.pyc: changed (byte compare)\nCLEAN: FAIL\n   analytical-cubit/records/r.json: changed (value)"
    return fn(a, "classify")(log)["clean"], fn(b, "classify")(log)["clean"]

def equiv_attempts():
    """for each kind of equivalent survivor: an exact decision or a brute-force search that must find no killing input"""
    out = []
    e, up, dn = F(1e-6), F(math.nextafter(1e-6, math.inf)), F(math.nextafter(1e-6, -math.inf)); hits = 0
    for ex in range(-60, 3):
        g = F(2) ** ex; hits += (e < math.ceil(e / g) * g <= up) + (dn < math.floor(e / g) * g <= e and math.floor(e / g) != 0)
    out.append(("E1x", hits == 0, f"spacings 2^-60…2^2 checked exactly: {hits} grid points between 1e-6 and its neighbours"))
    import itertools; bad = tot = 0
    for x in ("Q", "##["):
        for L in range(8):
            for t in itertools.product(["a", x], repeat=L): st = "".join(t); tot += 1; bad += st.split(x, 1)[0] != st.split(x, 2)[0]
    out.append(("E15", bad == 0, f"[0] differs on {bad} of {tot} strings"))
    import ast
    src = open(os.path.join(HERE, "machines.py")).read(); f = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == "check")
    reads = sorted({c.args[0].value for c in ast.walk(f) if isinstance(c, ast.Call) and getattr(c.func, "attr", "") == "get" and isinstance(c.func.value, ast.Name) and c.func.value.id == "b"})
    out.append(("E16", "rewritten" not in reads, f"keys check() reads from a disagreement: {reads}"))
    import random; rnd = random.Random(56)
    rows = latest()["blind_sweep.py"][0]; src, P = paired("blind_sweep.py", rows); fa = fn(src, "fit_p"); worst = 0.0; nm = 0
    for r in rows:   # every surviving centring mutant, run as itself
        if r["line"] in (20, 21) and r.get("mark") == "code" and r["outcome"] != "CAUGHT":
            fb = fn(M.apply_kind(src, P[id(r)]), "fit_p"); nm += 1
            for _ in range(3000):
                n = rnd.randint(3, 8); rs = [rnd.uniform(0.5, 64) for _ in range(n)]; ys = [rnd.uniform(1e-12, 1) for _ in range(n)]
                worst = max(worst, abs(fa(rs, ys) - fb(rs, ys)) / max(abs(fa(rs, ys)), 1e-300))
    out.append(("E22", worst < 1e-9, f"{nm} surviving mutants × 3000 random fits: worst relative change under 1e-9 (rounding only): {worst < 1e-9}; for all inputs: Lean Centring.numerator_indep"))
    rows = latest()["ldx_sweep.py"][0]; src, P = paired("ldx_sweep.py", rows); ca = fn(src, "compare"); bad = nm = 0
    for r in rows:
        if r["line"] == 19 and r.get("mark") == "code" and r["outcome"] != "CAUGHT":
            cb = fn(M.apply_kind(src, P[id(r)]), "compare"); nm += 1
            for _ in range(20000):
                a1, b1, a2, b2 = (rnd.uniform(-5, 5) for _ in range(4)); D = {"T": [dict(op="Lt", a=a1, b=b1, numeric=True, result=a1 < b1)]}; X = {"T": [dict(op="Lt", a=a2, b=b2, numeric=True, result=a2 < b2)]}
                bad += ca(D, X, "x") != cb(D, X, "x")
    vv = latest()["variant_verdict.py"][0]; src, P = [None, None]; vsrc = open(os.path.join(HERE, "variant_verdict.py")).read()
    mut = next(M.apply_kind(vsrc, m) for m in M.kind_mutants(vsrc) + M.float_mutants(vsrc) if m[4] == 17 and m[5] == "0 → -1")
    va, vb = fn(vsrc, "verdicts"), fn(mut, "verdicts"); edge = [0.0, -0.0, 5e-324, -5e-324, 1e-308, 1e308, -1e308, float("inf"), float("-inf"), float("nan"), 1.0, 0.1, 10.0]; diff = tries = 0
    same = lambda x, y: x == y or (x != x and y != y)
    for _ in range(40000):
        s1 = rnd.choice(edge + [rnd.uniform(-100, 100)]); others = [rnd.choice(edge + [rnd.uniform(-1000, 1000)]) for _ in range(rnd.randint(1, 4))]
        x, y = va(dict(S2=[s1] + others, S3=(1.0, 2.0)), 1.0)["S2"], vb(dict(S2=[s1] + others, S3=(1.0, 2.0)), 1.0)["S2"]; tries += 1; diff += not (same(x[0], y[0]) and same(x[1], y[1]))
    out.append(("E6", diff == 0, f"40000 random and edge-value cases (±0, subnormal, ±inf, NaN): {diff} differ; for all integers: Lean Floor.floor_never_binds"))
    import itertools
    diff = sum((a[2:3] != []) != (a[2:4] != []) for n in range(7) for a in itertools.product(["x", "--y", ""], repeat=n))
    out.append(("EQ-slice", diff == 0, f"argv[2:3] and argv[2:4] disagree on emptiness for {diff} of {sum(3 ** n for n in range(7))} argument lists of length 0–6"))
    out.append(("E25", bad == 0 and nm > 0, f"{nm} surviving mutant × 20000 random compare() pairs: {bad} differ (x·s = x/s for s = ±1)"))
    return out

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        PLANT = {("drift_screen.py", 17, "0.0 → 5e-324", None): "planted", ("kappa_sweep.py", 16, "10 → 9", None): "planted",
                 ("machines.py", 14, "1 → 2", "CLEAN: FAIL"): "planted"}
        L = latest()
        def tags_of(extra):
            EQUIV.update(extra); out = []
            for (s_, ln, pre, _o) in PLANT:
                rows = L[s_][0]; pair = paired(s_, rows)
                for r in rows:
                    if r["line"] == ln and r["change"].startswith(pre) and r.get("mark") == "code" and r["outcome"] != "CAUGHT":
                        if s_ == "machines.py" and '.split("CLEAN: FAIL", 2)' not in M.apply_kind(pair[0], pair[1][id(r)]).split("\n")[ln - 1]: continue
                        out.append(tag(s_, rows, r, pair)[0])
            for kk in extra: EQUIV.pop(kk)
            return out
        before = tags_of({})
        src_tag = tag                                                     # a planted line-14 tag must match the CLEAN: FAIL split's text
        def tag(s_, rows, r, pair=None):
            for (ss, ln, pre, o), why in EQUIV.items():
                if why == "planted" and ss == s_ and ln == r["line"] and r["change"].startswith(pre):
                    if o is None or o in M.apply_kind((pair or paired(s_, rows))[0], (pair or paired(s_, rows))[1][id(r)]).split("\n")[ln - 1]: return "equivalent", why
            return src_tag(s_, rows, r, pair)
        globals()["tag"] = tag; planted = tags_of(PLANT); globals()["tag"] = src_tag
        k3, k10, ks = kill_e3(), kill_e10(), kill_split()
        ok = before == ["data"] * len(before) and planted == ["equivalent"] * len(planted) and len(planted) == 3 and k3[0] != k3[1] and k10[0] != k10[1] and ks[0] != ks[1]
        print(f"SCORE SELF-TEST tags: honest {before} · planted {planted} · each planted tag now meets a constructed kill:")
        print("SCORE SELF-TEST (three data-equivalent survivors tagged equivalent on purpose, each refuted by a constructed input):", "PASS" if ok else "FAIL",
              f"· E3 with k = {k3[2]} and a subnormal run time ({k3[3]:.3g} s): bound {k3[0]:.6g} vs {k3[1]:.6g} · E10's K = 9 on a row 9.5× over: covered {k10[0]} vs {k10[1]} · CLEAN: FAIL twice: {ks[0]} vs {ks[1]}")
        sys.exit(0 if ok else 1)
    if "--equiv" in sys.argv:
        bad = 0
        for i, ok, how in equiv_attempts(): bad += not ok; print(f"EQUIVALENT {i}: {'no input kills it' if ok else 'KILLED'} · {how}")
        print(f"EQUIVALENTS: {'PASS' if bad == 0 else 'FAIL'} (every kind of survivor tagged equivalent survived its kill attempt)"); sys.exit(1 if bad else 0)
    lines, e, s = scores()
    for l in lines: print(l)
    print(f"SCORES: {e} of {s} survivors are equivalent ({100 * e / s:.1f}%); every other survivor is data-equivalent")
