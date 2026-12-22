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
    for f, tag in (("mutants-v0p51-kinds.json", "v0p51"), ("mutants-v0p54-kinds.json", "v0p54"), ("mutants-v0p55-kinds.json", "v0p55"), ("mutants-v0p56-kinds.json", "v0p56"), ("mutants-v0p57-kinds.json", "v0p57"), ("mutants-v0p58-kinds.json", "v0p58"), ("mutants-v0p59-kinds.json", "v0p59"), ("mutants-v0p60-kinds.json", "v0p60"), ("mutants-v0p61-kinds.json", "v0p61"), ("mutants-v0p62-kinds.json", "v0p62"), ("mutants-v0p63-kinds.json", "v0p63"), ("mutants-v0p64-kinds.json", "v0p64"), ("mutants-v0p66-kinds.json", "v0p66"), ("mutants-v0p67-kinds.json", "v0p67"), ("mutants-v0p68-kinds.json", "v0p68"), ("mutants-v0p69-kinds.json", "v0p69"), ("mutants-v0p70-kinds.json", "v0p70")):
        if not os.path.exists(os.path.join(ROOT, "records", f)): continue
        for s, v in R(f).items():
            rows = v.get("after_fix") or v.get("first_run") or v.get("sample")
            if rows: out[s] = (rows, tag)
    return out

# the survivors that no input can kill: (script, line, change prefix, which occurrence on that line) → how that was shown
EQUIV = {("drift_screen.py", 23, "1e-6 →", None): "E1x: |b − n| for float b near a nonzero integer n lands only on spacings ≥ 2^-53; no such grid point lies between 1e-6 and either neighbouring float (decided exactly, every binade)",
         ("machines.py", 14, "1 → 2", '.split("##[", 2)'): "E15: [0] of a split is the same for maxsplit 1 and 2, for every string",
         ("machines.py", 33, "", None): "E16: check() never reads the injected record's rewritten field",
         ("blind_sweep.py", 20, "", None): "E22 + Lean Centring.numerator_indep: a slope needs only one column centred",
         ("blind_sweep.py", 21, "", None): "E22 + Lean Centring.numerator_indep: a slope needs only one column centred",
         ("ldx_sweep.py", 19, "", None): "E25: x·s = x/s for s = ±1, bit for bit",
         ("variant_verdict.py", 17, "0 → -1", None): "E6 + Lean Floor: the min runs over out-of-band variants only, where max(…, 0) = max(…, −1)",
         ("check_clean.py", "sys.argv[2:3] != []", "3 → 4", None): "EQ-slice: argv[2:3] and argv[2:4] are empty for exactly the same argv (v0+56's own new line)",
         ("check_clean.py", '"cpu=" in m.group(1)', "1 → 0", None): "EQ-cpu: the match is the label plus leading spaces and a terminator (: or — or (v0), none of which can hold cpu=",
         ("check_clean.py", 'tb = ["   {}  {}  1x {}  16x {}"', "3 → 2", None): "EQ-tb: every TB row starts 'TB ', so w[2] is a space and split() drops it",
         ("jump_sim.py", "prev = moves[i - 1] if i else 0.0", "0.0 → ", None): "EQ-cross: the default prev is used only at i = 0, where 'or i == 0' already decides",
         ("jump_sim.py", "if m >= 0.5 * top and (prev == 0", "0 → -1", "i == -1"): "EQ-cross: at i = 0 prev is 0 and m > 0 (top > 0 is forced), so 'or i == 0' is redundant",
         ("jump_sim.py", "if m >= 0.5 * top and (prev == 0", "0 → -1", "m > -1"): "EQ-cross: m ≥ top/2 with top ≠ 0 forces top > 0 and so m > 0"}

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
            if ln in src.split("\n")[r["line"] - 1] and (o is None or o in M.apply_kind(src, P[id(r)]).split("\n")[r["line"] - 1]): return "equivalent", why
            continue
        if ss != s or ln != r["line"] or not r["change"].startswith(pre): continue
        if o is not None:   # the mutated line must contain o, to tell apart mutants with the same change on one line
            src, P = pair or paired(s, rows); line = M.apply_kind(src, P[id(r)]).split("\n")[ln - 1]
            if o not in line: continue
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

def kill_e4():
    """drift_screen L12: EPS 1.11e-16 → one float up. A measured drift exactly at the mutant's bound for a one-step row: the original's
    bound is one rounding short, so calibrate() needs k = 10; the mutant's is not, so k = 1. (v0+57: replaces E10, which v0+57's aimed
    inputs now kill, so it is no longer a survivor to plant a tag on)"""
    a, b = mutant_src("drift_screen.py", 12, "1.11e-16 → 1.1100000000000002e-16 (next up)")
    na, nb = dict(__file__=os.path.join(HERE, "drift_screen.py"), __name__="score"), dict(__file__=os.path.join(HERE, "drift_screen.py"), __name__="score")
    exec(a[:a.index("if __name__")], na); exec(b[:b.index("if __name__")], nb)
    row = dict(scorer="s", tag="t", t1=1.0, value=1.0, bar=0.0); d = nb["bound"](row, 1, 1); m = [dict(scorer="s", tag="t", R=1, drift=d)]
    return na["calibrate"]([row], m), nb["calibrate"]([row], m)

def kill_split():
    """machines L14, the CLEAN: FAIL split's maxsplit 1 → 2: a log with the line twice. [1] then stops at the second, and the listing loses a record"""
    a, b = mutant_src("machines.py", 14, "1 → 2", 1)
    log = "FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\nCLEAN: FAIL, the gate changed tracked records:\n   analytical-cubit/scripts/__pycache__/a.cpython-313.pyc: changed (byte compare)\nCLEAN: FAIL\n   analytical-cubit/records/r.json: changed (value)"
    return fn(a, "classify")(log)["clean"], fn(b, "classify")(log)["clean"]

def SC_tag_eq(s, rows, r): return tag(s, rows, r)[0] == "equivalent"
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
    # v0+57: EQ-cpu, EQ-tb (check_clean) and EQ-cross (jump_sim), each by running the real mutants
    cs = open(os.path.join(HERE, "check_clean.py")).read(); a0 = cs.index("VPAT = "); b0 = cs.index("def fixture_lines(")
    def cc_ns(text):
        ns = {}; exec("import os, re, json, sys\nROOT='.'\n" + text[text.index("VPAT = "):text.index("def fixture_lines(")], ns); return ns
    rowsc = latest()["check_clean.py"][0]; srcc, Pc = paired("check_clean.py", rowsc); base = cc_ns(srcc); diff = tries = 0
    al = ["   ", "A", "cpu=", ":", " —", " (v0", "x", " ", "PASS", "B1"]
    for _ in range(20000):
        ln = "   " + "".join(rnd.choice(al) for _ in range(rnd.randint(1, 9))); tries += 1
        for r in rowsc:
            if r["mark"] == "code" and r["outcome"] != "CAUGHT" and '"cpu=" in m.group(1)' in r["code"] and r["change"] == "1 → 0":
                mns = cc_ns(M.apply_kind(srcc, Pc[id(r)])); diff += base["script_verdicts"]([ln]) != mns["script_verdicts"]([ln]); break
    out.append(("EQ-cpu", diff == 0, f"{tries} random labelled lines (cpu=, colons, dashes, (v0 mixed in): script_verdicts differs on {diff}"))
    fx = lambda text: text[text.index("def fixture_lines("):text.index("if len(sys.argv) > 2 and sys.argv[1] == \"--fixture-log\"")]
    nsa = {"os": os, "re": re, "VPAT": base["VPAT"]}; exec(fx(srcc), nsa); diff = 0
    tbr = next(r for r in rowsc if r["mark"] == "code" and r["outcome"] != "CAUGHT" and r["code"].startswith('tb = ["   {}  {}  1x {}  16x {}"') and r["change"] == "3 → 2")
    nsb = {"os": os, "re": re, "VPAT": base["VPAT"]}; exec(fx(M.apply_kind(srcc, Pc[id(tbr)])), nsb)
    for _ in range(5000):
        row = "TB " + "".join(rnd.choice("abc_19 ") for _ in range(rnd.randint(1, 8))).strip() + " " + rnd.choice(["t1", "R2", "x"]) + " :: " + rnd.choice(["PASS", "FAIL"]) + " " + rnd.choice(["PASS", "FAIL"])
        try: x = nsa["fixture_lines"]([row])
        except Exception as e: x = repr(e)
        try: y = nsb["fixture_lines"]([row])
        except Exception as e: y = repr(e)
        diff += x != y
    out.append(("EQ-tb", diff == 0, f"5000 random TB rows: fixture_lines differs on {diff}"))
    rowsj = latest()["jump_sim.py"][0]; srcj, Pj = paired("jump_sim.py", rowsj); ca = fn(srcj, "crossing"); nmj = diff = 0; csl = next(l for l in srcj.split("\n") if l.startswith("CS = ")); exec(csl, ca.__globals__)   # crossing() reads the ladder CS
    for r in rowsj:
        if r["mark"] == "code" and r["outcome"] != "CAUGHT" and SC_tag_eq("jump_sim.py", rowsj, r):
            cb = fn(M.apply_kind(srcj, Pj[id(r)]), "crossing"); nmj += 1; exec(csl, cb.__globals__)
            for _ in range(20000):
                mv = [rnd.choice([0.0, 0.0, 1e-3, 0.5, 1.0, 20.0, -0.5, rnd.uniform(-1, 30)]) for _ in range(6)]
                if max(mv) == 0: continue
                diff += ca(mv) != cb(mv)
    out.append(("EQ-cross", diff == 0 and nmj == 4, f"{nmj} surviving crossing() mutants × 20000 random move ladders (zeros, negatives, exact 20× steps): {diff} differ"))
    out.append(("E25", bad == 0 and nm > 0, f"{nm} surviving mutant × 20000 random compare() pairs: {bad} differ (x·s = x/s for s = ±1)"))
    return out


# v0+64: the score on a FIXED denominator. New checks bring new mutants, so the headline can fall while nothing that was caught got
# loose. A mutant this turn matches one of last turn's if its line's text, its change and its place among rows with that text and
# change are equal; both turns' outcomes are read on that matched set only. A changed line's old mutants drop out of it.
HISTORY = ["v0p56", "v0p57", "v0p58", "v0p59", "v0p60", "v0p61", "v0p62", "v0p63", "v0p64"]
HISTORY66 = HISTORY + ["v0p66"]   # v0+66: v0+65 changed no code under test, so it has no record
def keyed(rows):
    """each code-under-test row keyed by (its line's text, its change, its place among rows with that text and change)"""
    seen = collections.Counter(); out = {}
    for r in rows:
        if r.get("mark") != "code" or r["outcome"] in ("NOT VALID", "NOT RUN (sample)"): continue
        k0 = (r["code"].strip(), r["change"]); seen[k0] += 1; out[k0 + (seen[k0],)] = r
    return out
def fixed(old_rows, new_rows):
    a, b = keyed(old_rows), keyed(new_rows); both = [k for k in a if k in b]
    return dict(of=len(a), matched=len(both), then=sum(a[k]["outcome"] == "CAUGHT" for k in both), now=sum(b[k]["outcome"] == "CAUGHT" for k in both),
                lost=[k for k in both if a[k]["outcome"] == "CAUGHT" and b[k]["outcome"] != "CAUGHT"],
                gained=[k for k in both if a[k]["outcome"] != "CAUGHT" and b[k]["outcome"] == "CAUGHT"], new=len(b) - len(both))
def cc_rows(tag): return R(f"mutants-{tag}-kinds.json")["check_clean.py"]["after_fix"]
def fixed_line(tag0, tag1, new_rows=None):
    f = fixed(cc_rows(tag0), new_rows if new_rows is not None else cc_rows(tag1)); ok = not f["lost"] and f["now"] >= f["then"]
    return ok, f, (f"{tag0} → {tag1}: last turn's {f['of']} code mutants, {f['matched']} on unchanged lines · caught then {f['then']} · now {f['now']} "
                   f"(gained {len(f['gained'])}, lost {len(f['lost'])}) · on that set then {100 * f['then'] / f['matched']:.1f}% now {100 * f['now'] / f['matched']:.1f}% · new mutants {f['new']}")

# v0+65: the fixed set's blind spot. A caught mutant on a line that changed has no exact twin, so it drops out of the fixed set, and a
# rewrite could hide a loss there. Each such mutant needs a counterpart: old and new lines aligned by their text (difflib, over the lines
# that carry mutants; inside a rewritten block, each old line to the new line most like it, at least 60% alike), then on the aligned new line the mutant with the same change and the same place among that line's mutants with
# that change. No counterpart, or one that survives, is named and fails.
def lines_of(rows):
    seen = {}
    for r in rows: seen.setdefault(r["line"], r["code"].strip())
    return sorted(seen.items())
def dropped(old_rows, new_rows):
    import difflib
    a, b = keyed(old_rows), keyed(new_rows); lo, ln = lines_of(old_rows), lines_of(new_rows); m = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [t for _, t in lo], [t for _, t in ln], autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1): m[lo[i1 + k][0]] = ln[j1 + k][0]
        if op == "replace":   # inside a rewritten block, each old line goes to the new line most like it, if any is at least 60% alike (not by position)
            for i in range(i1, i2):
                best = max(range(j1, j2), key=lambda j: difflib.SequenceMatcher(None, lo[i][1], ln[j][1]).ratio())
                if difflib.SequenceMatcher(None, lo[i][1], ln[best][1]).ratio() >= 0.6: m[lo[i][0]] = ln[best][0]
    def place(rows, r):   # its place among the rows on its line with the same change
        return [x for x in rows if x["line"] == r["line"] and x["change"] == r["change"]].index(r)
    out = []
    for k, r in a.items():
        if k in b or r["outcome"] != "CAUGHT": continue
        nl = m.get(r["line"]); cand = [x for x in new_rows if x["line"] == nl and x["change"] == r["change"]] if nl else []
        p = place(old_rows, r); c = cand[p] if p < len(cand) else None
        st = "none" if c is None else "caught" if c.get("mark") == "code" and c["outcome"] == "CAUGHT" else "survives"
        out.append(dict(line=r["line"], new_line=nl, change=r["change"], status=st, code=r["code"].strip()[:80],
                        o_index=next(i for i, x in enumerate(old_rows) if x is r), c_index=None if c is None else next(i for i, x in enumerate(new_rows) if x is c)))
    return out
def dropped_line(tag0, tag1, new_rows=None):
    d = dropped(cc_rows(tag0), new_rows if new_rows is not None else cc_rows(tag1)); bad = [x for x in d if x["status"] != "caught"]
    return not bad, d, (f"{tag0} → {tag1}: caught mutants dropped from the fixed set because their line changed: {len(d)}"
                        + (f", on line{'s' if len({x['line'] for x in d}) > 1 else ''} {', '.join(str(l) for l in sorted({x['line'] for x in d}))}" if d else "")
                        + f" · each with a caught counterpart on the rewritten line: {sum(x['status'] == 'caught' for x in d)} · surviving {sum(x['status'] == 'survives' for x in d)} · none {sum(x['status'] == 'none' for x in d)}")
if __name__ == "__main__":
    if "--fixed70" in sys.argv:   # v0+70: gate line 4cl. v0+69's mutants on v0+70's code (check_clean unchanged; two workers)
        ok, f, line = fixed_line("v0p69", "v0p70"); head = [l for l in scores()[0] if l.startswith("SCORE check_clean.py")]
        print(f"FIXED v0+70 check_clean.py: {'PASS' if ok else 'FAIL'} · {line}"); print("FIXED v0+70 · the headline, all code: " + head[0].split(": ", 1)[1].split(" · raw")[0])
        sys.exit(0 if ok else 1)
    if "--fixed69" in sys.argv:   # v0+69: gate line 4ck. v0+68's mutants on v0+69's code (check_clean unchanged; tests/normkey_v0p69.py keys normalized lines)
        ok, f, line = fixed_line("v0p68", "v0p69"); head = [l for l in scores()[0] if l.startswith("SCORE check_clean.py")]
        print(f"FIXED v0+69 check_clean.py: {'PASS' if ok else 'FAIL'} · {line}"); print("FIXED v0+69 · the headline, all code: " + head[0].split(": ", 1)[1].split(" · raw")[0])
        sys.exit(0 if ok else 1)
    if "--fixed68" in sys.argv:   # v0+68: gate line 4cj. v0+67's mutants on v0+68's code (the 140-character key; tests/fullkey_v0p68.py keys whole lines)
        ok, f, line = fixed_line("v0p67", "v0p68"); head = [l for l in scores()[0] if l.startswith("SCORE check_clean.py")]
        print(f"FIXED v0+68 check_clean.py: {'PASS' if ok else 'FAIL'} · {line}"); print("FIXED v0+68 · the headline, all code: " + head[0].split(": ", 1)[1].split(" · raw")[0])
        sys.exit(0 if ok else 1)
    if "--fixed67" in sys.argv:   # v0+67: gate line 4ci. v0+66's mutants on v0+67's code
        ok, f, line = fixed_line("v0p66", "v0p67"); head = [l for l in scores()[0] if l.startswith("SCORE check_clean.py")]
        print(f"FIXED v0+67 check_clean.py: {'PASS' if ok else 'FAIL'} · {line}"); print("FIXED v0+67 · the headline, all code: " + head[0].split(": ", 1)[1].split(" · raw")[0])
        sys.exit(0 if ok else 1)
    if "--fixed66" in sys.argv:   # v0+66: gate line 4ch. v0+64's mutants on v0+66's code (v0+65 changed no code under test)
        ok, f, line = fixed_line("v0p64", "v0p66"); head = [l for l in scores()[0] if l.startswith("SCORE check_clean.py")]
        print(f"FIXED v0+66 check_clean.py: {'PASS' if ok else 'FAIL'} · {line}"); print("FIXED v0+66 · the headline, all code: " + head[0].split(": ", 1)[1].split(" · raw")[0])
        sys.exit(0 if ok else 1)
    if "--dropped66" in sys.argv:
        ok, d, line = dropped_line("v0p64", "v0p66"); print(f"DROPPED v0+66: {'PASS' if ok else 'FAIL'} · {line}")
        for x in d:
            if x["status"] != "caught": print(f"   named: line {x['line']} → {x['new_line']} {x['change']}: counterpart {x['status']}")
        sys.exit(0 if ok else 1)
    if "--dropped" in sys.argv:   # v0+65: gate line 4cg. Every caught mutant that left the fixed set has a caught counterpart
        ok, d, line = dropped_line("v0p63", "v0p64"); print(f"DROPPED v0+65: {'PASS' if ok else 'FAIL'} · {line}")
        for x in d:
            if x["status"] != "caught": print(f"   named: line {x['line']} → {x['new_line']} {x['change']}: counterpart {x['status']} · {x['code']}")
        sys.exit(0 if ok else 1)
    if "--dropped-history" in sys.argv:   # every turn since v0+56, named where a dropped caught mutant has no caught counterpart (a record, not a gate)
        for x, y in zip(HISTORY, HISTORY[1:]):
            ok, d, line = dropped_line(x, y); print(f"DROPPED HISTORY {line}")
            for z in d:
                if z["status"] != "caught": print(f"   named: line {z['line']} → {z['new_line']} {z['change']}: counterpart {z['status']}")
        sys.exit(0)
    if "--self-test-dropped" in sys.argv:   # KB: a rewrite whose counterpart survives is named and fails
        rows = json.loads(json.dumps(cc_rows("v0p64"))); d0 = dropped(cc_rows("v0p63"), rows)
        x = d0[0]; c = [r for r in rows if r["line"] == x["new_line"] and r["change"] == x["change"]]
        old = [r for r in cc_rows("v0p63") if r["line"] == x["line"] and r["change"] == x["change"]]
        k = [r for r in old if r["outcome"] == "CAUGHT" and keyed([r]) and True]; c[0]["outcome"] = "SILENT"
        ok1, d1, _ = dropped_line("v0p63", "v0p64", rows); ok0, _, _ = dropped_line("v0p63", "v0p64")
        named = [z for z in d1 if z["status"] == "survives"]
        ok = ok0 and not ok1 and len(named) >= 1 and named[0]["new_line"] == x["new_line"]
        print(f"DROPPED SELF-TEST (a rewrite whose counterpart survives): {'PASS' if ok else 'FAIL'} · unchanged: passes · planted on line {x['new_line']} ({x['change']}): "
              f"named {len(named)}, {'fails' if not ok1 else 'passes'}"); sys.exit(0 if ok else 1)
    if "--fixed" in sys.argv:   # v0+64: gate line 4cf. Last turn's mutants on this turn's code: none lost, the score on them doesn't fall
        ok, f, line = fixed_line("v0p63", "v0p64"); head = [l for l in scores()[0] if l.startswith("SCORE check_clean.py")]
        print(f"FIXED v0+64 check_clean.py: {'PASS' if ok else 'FAIL'} · {line}"); print("FIXED v0+64 · the headline, all code: " + head[0].split(": ", 1)[1].split(" · raw")[0])
        sys.exit(0 if ok else 1)
    if "--fixed-history" in sys.argv:
        bad = 0
        for x, y in zip(HISTORY, HISTORY[1:]):
            ok, f, line = fixed_line(x, y); bad += not ok; print(f"FIXED HISTORY {line}")
        print(f"FIXED HISTORY: {'PASS' if bad == 0 else 'FAIL'} ({len(HISTORY) - 1} turns, {bad} with a caught mutant lost on an unchanged line)"); sys.exit(1 if bad else 0)
    if "--self-test-fixed" in sys.argv:   # KB: this turn's record with one matched caught mutant made to survive must report lost 1 and fail
        rows = json.loads(json.dumps(cc_rows("v0p64"))); a0 = keyed(cc_rows("v0p63")); b0 = keyed(rows)
        k = next(k for k in a0 if k in b0 and a0[k]["outcome"] == "CAUGHT" and b0[k]["outcome"] == "CAUGHT"); b0[k]["outcome"] = "SILENT"
        ok1, f1, _ = fixed_line("v0p63", "v0p64", rows); ok0, f0, _ = fixed_line("v0p63", "v0p64")
        ok = ok0 and not ok1 and len(f1["lost"]) == 1 and f1["lost"][0] == k
        print(f"FIXED SELF-TEST (one matched caught mutant made to survive): {'PASS' if ok else 'FAIL'} · unchanged: lost {len(f0['lost'])} · planted on line {b0[k]['line']} ({k[1]}): lost {len(f1['lost'])}, "
              f"{'fails' if not ok1 else 'passes'}"); sys.exit(0 if ok else 1)
    if "--self-test" in sys.argv:
        PLANT = {("drift_screen.py", 17, "0.0 → 5e-324", None): "planted", ("drift_screen.py", 12, "1.11e-16 → 1.1100000000000002e-16", None): "planted",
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
        k3, k4, ks = kill_e3(), kill_e4(), kill_split()
        ok = before == ["data"] * len(before) and planted == ["equivalent"] * len(planted) and len(planted) == 3 and k3[0] != k3[1] and k4[0] != k4[1] and ks[0] != ks[1]
        print(f"SCORE SELF-TEST tags: honest {before} · planted {planted} · each planted tag now meets a constructed kill:")
        print("SCORE SELF-TEST (three data-equivalent survivors tagged equivalent on purpose, each refuted by a constructed input):", "PASS" if ok else "FAIL",
              f"· E3 with k = {k3[2]} and a subnormal run time ({k3[3]:.3g} s): bound {k3[0]:.6g} vs {k3[1]:.6g} · E4's EPS one float up, a drift at the mutant's bound: calibrated k {k4[0]} vs {k4[1]} · the CLEAN-failure line twice: {ks[0].lower()} vs {ks[1].lower()}")
        sys.exit(0 if ok else 1)
    if "--equiv" in sys.argv:
        bad = 0
        for i, ok, how in equiv_attempts(): bad += not ok; print(f"EQUIVALENT {i}: {'no input kills it' if ok else 'KILLED'} · {how}")
        print(f"EQUIVALENTS: {'PASS' if bad == 0 else 'FAIL'} (every kind of survivor tagged equivalent survived its kill attempt)"); sys.exit(1 if bad else 0)
    lines, e, s = scores()
    for l in lines: print(l)
    print(f"SCORES: {e} of {s} survivors are equivalent ({100 * e / s:.1f}%); every other survivor is data-equivalent")
