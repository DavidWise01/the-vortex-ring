#!/usr/bin/env python3
"""v0+44: plant one fault in each script the gate calls, and score which gate line sees it (mutation testing of the gate itself).
Fault rule, fixed before any run: in each script, the FIRST numeric comparison in source order (ast.Compare with <, <=, >, >=, ==, !=,
no str operand, no sys.argv operand) is flipped to its negation. Each mutant runs only the gate lines that name its script
(extracted from scripts/check.sh, run in a scratch copy with the gate's env and cwd, scored by their own `|| fail=1`), and those lines'
output is diffed against an unmutated baseline.
  CAUGHT   a gate line set fail=1 (crashes count only if the line fails on them)
  VISIBLE  the gate passed, the output differs from baseline (only a verdict compare could catch it)
  SILENT   the gate passed, the output is identical: a blind spot
  mutate_gate.py --build     (writes records/mutants-v0p44.json; minutes per script)
  mutate_gate.py             print (gate line 4ax)
  mutate_gate.py --self-test KB: a toy script + a toy gate line: a flipped comparison on the path the line greps is CAUGHT; one in a
                             function nobody calls is SILENT"""
import ast, os, re, sys, json, shutil, subprocess, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); OUT = os.path.join(ROOT, "records", "mutants-v0p44.json")
RULE2 = os.environ.get("MUT_RULE2") == "1"
FLIP = {ast.Lt: ast.GtE, ast.LtE: ast.Gt, ast.Gt: ast.LtE, ast.GtE: ast.Lt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
SYM = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!="}
def first_compare(src):
    """(line, col, op) of the first numeric comparison under the rule, in source order."""
    best = None
    for n in ast.walk(ast.parse(src)):
        if not isinstance(n, ast.Compare) or len(n.ops) != 1 or type(n.ops[0]) not in FLIP: continue
        seg = ast.get_source_segment(src, n) or ""
        def strs(x):   # str constants in an operand; under RULE2 (v0+44, for the 3 scripts the amendment left with no site) dict-key subscripts don't count
            keys = {id(s.slice) for s in ast.walk(x) if isinstance(s, ast.Subscript)} if RULE2 else set()
            return any(isinstance(y, ast.Constant) and isinstance(y.value, str) and id(y) not in keys for y in ast.walk(x))
        if "argv" in seg or any(strs(x) for x in [n.left] + n.comparators): continue   # v0+44 amendment: a str in an operand (e.g. ["--self-test"]) is argument parsing
        k = (n.lineno, n.col_offset)
        if best is None or k < best[0]: best = (k, n)
    if best is None: return None
    n = best[1]; return n.lineno, n.col_offset, n.end_lineno, n.end_col_offset, type(n.ops[0])
def chars(line, bytecol): return len(line.encode()[:bytecol].decode())
def mutate(src, site):
    """flip the operator of the comparison at `site` by rewriting just that source span"""
    ln, col, eln, ecol, op = site; L = src.split("\n")
    if ln != eln: return None
    col, ecol = chars(L[ln - 1], col), chars(L[ln - 1], ecol)   # v0+46: ast columns are UTF-8 bytes; slicing needs characters
    seg = L[ln - 1][col:ecol]; s = SYM[op]; t = SYM[FLIP[op]]
    m = re.search(r"\s" + re.escape(s) + r"\s", seg)
    if not m: return None
    L[ln - 1] = L[ln - 1][:col] + seg[:m.start()] + " " + t + " " + seg[m.end():] + L[ln - 1][ecol:]
    return "\n".join(L)
def gate_lines(script, check):
    return [l for l in open(check).read().split("\n") if f"scripts/{script}" in l and "|| fail=1" in l]
ENV = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_CORETYPE="Haswell", NPY_ENABLE_CPU_FEATURES="X86_V3", PATH=os.path.expanduser("~/.elan/bin") + ":" + os.environ["PATH"])
def run_lines(root, lines, timeout=1500):
    sh = "set -u; cd lean; fail=0\n" + "\n".join(lines) + '\necho "__FAIL=$fail"\n'
    t0 = time.time()
    try: p = subprocess.run(["bash", "-c", sh], cwd=root, capture_output=True, text=True, timeout=timeout, env=ENV); out = p.stdout + p.stderr
    except subprocess.TimeoutExpired: return dict(fail=True, out="TIMEOUT", s=time.time() - t0)
    return dict(fail="__FAIL=1" in out, out=out.replace("__FAIL=0", "").replace("__FAIL=1", ""), s=time.time() - t0)
def score(base, mut):
    if mut["fail"] and not base["fail"]: return "CAUGHT"
    return "VISIBLE" if mut["out"] != base["out"] else "SILENT"

# ---- v0+45: a second fault per script, in its verdict code, and the extended verdict compare as a second observer ----
def all_compares(src):
    """every single-line numeric comparison under rule 2 (dict-key reads allowed; argv and other str operands skipped)"""
    out = []
    for n in ast.walk(ast.parse(src)):
        if not isinstance(n, ast.Compare) or len(n.ops) != 1 or type(n.ops[0]) not in FLIP: continue
        seg = ast.get_source_segment(src, n) or ""; keys = {id(s.slice) for s in ast.walk(n) if isinstance(s, ast.Subscript)}
        if "argv" in seg or any(isinstance(y, ast.Constant) and isinstance(y.value, str) and id(y) not in keys for x in [n.left] + n.comparators for y in ast.walk(x)): continue
        if n.lineno == n.end_lineno: out.append((n.lineno, n.col_offset, n.end_lineno, n.end_col_offset, type(n.ops[0])))
    return sorted(out)
def second_site(src, first_line):
    """the last comparison at or before the last print( line, skipping fault 1's line (fixed in calls-v0p45.md before any run)"""
    L = src.split("\n"); lastp = max(i + 1 for i, l in enumerate(L) if "print(" in l)
    for x in reversed([c for c in all_compares(src) if c[0] <= lastp]):
        if x[0] != first_line: return x
    return None
def sv_lines(out):
    src = open(os.path.join(HERE, "check_clean.py")).read(); ns = {}
    exec(src[src.index("SV_WORDS ="):src.index('if len(sys.argv) > 2 and sys.argv[1] == "--verdicts":')], ns)
    return ns["script_verdicts"](out.split("\n"))
def score2(base, mut):
    if mut["fail"] and not base["fail"]: return "CAUGHT"
    b = sv_lines(base["out"]); m = sv_lines(mut["out"]); labels = {x.split(" :: ")[0] for x in b}
    if [x for x in b] != [x for x in m if x.split(" :: ")[0] in labels] or len([x for x in m if x.split(" :: ")[0] in labels]) != len(b): return "CAUGHT-BY-COMPARE"
    return "VISIBLE" if mut["out"] != base["out"] else "SILENT"
OUT2 = os.path.join(ROOT, "records", "mutants-v0p45.json")
def build_second():
    first = {r["script"]: r.get("line") for r in json.load(open(OUT))["rows"]}
    work = tempfile.mkdtemp(prefix="mut45_"); dst = os.path.join(work, "analytical-cubit")
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".lake")); os.symlink(os.path.join(REPO, ".git"), os.path.join(work, ".git"))
    rows = []
    for s in sorted(first):
        path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh"))
        site = second_site(src, first[s]); r = dict(script=s, first_line=first[s], gate_lines=[re.match(r'echo "(\S+)', l).group(1) if re.match(r'echo "(\S+)', l) else "?" for l in lines])
        if site is None: r.update(outcome="NO SITE"); rows.append(r); print(s, "NO SITE", flush=True); continue
        mt = mutate(src, site)
        if mt is None: r.update(outcome="NO SITE", why="operator not found in the span"); rows.append(r); print(s, "NO SITE (span)", flush=True); continue
        base = run_lines(dst, lines); open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
        r.update(line=site[0], op=SYM[site[4]] + " → " + SYM[FLIP[site[4]]], code=src.split("\n")[site[0] - 1].strip()[:120],
                 outcome_lines_only=score(base, mut), outcome=score2(base, mut), base_s=round(base["s"], 1), mut_s=round(mut["s"], 1))
        rows.append(r); print(s, r["outcome"], "(lines alone:", r["outcome_lines_only"] + ")", r["line"], r["op"], flush=True)
        json.dump(dict(rule="second fault: last comparison before the last print, not fault 1's line", rows=rows), open(OUT2, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
# ---- v0+46: the same 13 second faults, found again by their exact comparison text after this turn's fixes moved them; reach traced in the base run ----
OUT3 = os.path.join(ROOT, "records", "mutants-v0p46.json"); V45 = "1fd074a"
TRACER = """import os, sys, atexit
_f, _l, _o = os.environ.get("MUT_TRACE_SCRIPT"), int(os.environ.get("MUT_TRACE_LINE", "0")), os.environ.get("MUT_TRACE_OUT")
if _f and _o:
    _hit = [0]
    def _local(frame, event, arg):
        if event == "line" and frame.f_lineno == _l: _hit[0] += 1
        return _local
    def _glob(frame, event, arg):
        return _local if frame.f_code.co_filename.endswith("/" + _f) else None
    sys.settrace(_glob)
    import threading; threading.settrace(_glob)
    atexit.register(lambda: open(_o, "a").write(f"{_hit[0]}\\n"))
"""
def seg_of(src, site):
    L = src.split("\n")[site[0] - 1]; return L[chars(L, site[1]):chars(L, site[3])]
def refind(old_src, row, new_src):
    """the v0+45 site (its line and operator in the v0+45 source), found in the new source by identical comparison text and operator"""
    # v0+46 amendment (after the first pass found 2 matches on some lines): v0+45's second_site took the LAST comparison on its line, so that one
    # is the site; and where the same text occurs several times, the site keeps its position among the identical texts, which must number the same
    op = row["op"].split(" → ")[0]
    old = [c for c in all_compares(old_src) if c[0] == row["line"] and SYM[c[4]] == op]
    if not old: return None, "no match in the v0+45 source"
    site = old[-1]; text = seg_of(old_src, site)
    same_old = [c for c in all_compares(old_src) if seg_of(old_src, c) == text and c[4] == site[4]]
    same_new = [c for c in all_compares(new_src) if seg_of(new_src, c) == text and c[4] == site[4]]
    if len(same_new) != len(same_old): return None, f"{len(same_old)} copies of {text!r} in the v0+45 source, {len(same_new)} now"
    return same_new[same_old.index(site)], text
def build_refix():
    only = [a for a in sys.argv[2:] if a.endswith(".py")]
    R = [r for r in json.load(open(OUT2))["rows"] if not only or r["script"] in only]
    keep = [r for r in json.load(open(OUT3))["rows"] if r["script"] not in only] if only and os.path.exists(OUT3) else []
    work = tempfile.mkdtemp(prefix="mut46_"); dst = os.path.join(work, "analytical-cubit")
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".lake")); os.symlink(os.path.join(REPO, ".git"), os.path.join(work, ".git"))
    tdir = os.path.join(work, "tracer"); os.makedirs(tdir); open(os.path.join(tdir, "sitecustomize.py"), "w").write(TRACER)
    rows = []
    for r0 in R:
        s = r0["script"]; r = dict(script=s, v45_line=r0.get("line"), v45_outcome=r0["outcome"], v45_reach=r0.get("reach"))
        if not r0.get("line"): r.update(outcome="NO SITE"); rows.append(r); print(s, "NO SITE", flush=True); continue
        old_src = subprocess.run(["git", "show", f"{V45}:analytical-cubit/scripts/{s}"], cwd=ROOT, capture_output=True, text=True).stdout
        path = os.path.join(dst, "scripts", s); src = open(path).read(); site, text = refind(old_src, r0, src)
        if site is None: r.update(outcome="NO SITE", why=text); rows.append(r); print(s, "NO SITE:", text, flush=True); continue
        lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh")); tf = os.path.join(work, "hits.txt")
        if os.path.exists(tf): os.remove(tf)
        ENV.update(MUT_TRACE_SCRIPT=s, MUT_TRACE_LINE=str(site[0]), MUT_TRACE_OUT=tf, PYTHONPATH=tdir)
        base = run_lines(dst, lines)
        for k in ("MUT_TRACE_SCRIPT", "MUT_TRACE_LINE", "MUT_TRACE_OUT", "PYTHONPATH"): ENV.pop(k, None)
        hits = sum(int(x) for x in open(tf).read().split()) if os.path.exists(tf) else 0
        open(path, "w").write(mutate(src, site)); mut = run_lines(dst, lines); open(path, "w").write(src)
        r.update(line=site[0], op=r0["op"], compare=text, gate_lines=[re.match(r'echo "(\S+)', l).group(1) for l in lines if re.match(r'echo "(\S+)', l)],
                 reach_hits=hits, reach="REACHED" if hits else "UNREACHED", base_fail=base["fail"], outcome=score(base, mut), base_s=round(base["s"], 1), mut_s=round(mut["s"], 1))
        rows.append(r); print(s, r["outcome"], r["reach"], hits, "line", r["line"], flush=True)
        json.dump(dict(rule="the v0+45 second faults, refound by exact comparison text and operator in the v0+46 source (the last on its v0+45 line; same position among identical texts); reach counted in the unmutated base run", rows=sorted(keep + rows, key=lambda x: x["script"])), open(OUT3, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        d = tempfile.mkdtemp(); os.makedirs(f"{d}/scripts"); os.makedirs(f"{d}/lean")
        toy = 'import sys\ndef unused(x):\n    return x > 3\ndef main():\n    v = 7\n    print("TOY: PASS" if v >= 5 else "TOY: FAIL")\nmain()\n'
        # first comparison in source order is in unused(); the second is on the printed path
        open(f"{d}/scripts/toy.py", "w").write(toy)
        line = 'echo "9z toy"; t=$(python3 ../scripts/toy.py); grep -q "TOY: PASS" <<<"$t" || fail=1'
        base = run_lines(d, [line]); site = first_compare(toy)
        silent = score(base, (open(f"{d}/scripts/toy.py", "w").write(mutate(toy, site)), run_lines(d, [line]))[1])
        tree = ast.parse(toy); cmps = [n for n in ast.walk(tree) if isinstance(n, ast.Compare)]; cmps.sort(key=lambda n: (n.lineno, n.col_offset))
        c2 = cmps[1]; site2 = (c2.lineno, c2.col_offset, c2.end_lineno, c2.end_col_offset, type(c2.ops[0]))
        caught = score(base, (open(f"{d}/scripts/toy.py", "w").write(mutate(toy, site2)), run_lines(d, [line]))[1])
        u = 'x = 1\nprint(f"·· {x > 0} ·· {x > 5}")\n'; uc = all_compares(u); um = mutate(u, uc[0])   # v0+46 KB: two-byte characters before the site
        utf = um == 'x = 1\nprint(f"·· {x <= 0} ·· {x > 5}")\n'
        shutil.rmtree(d); ok = silent == "SILENT" and caught == "CAUGHT" and utf
        print("MUTATE GATE SELF-TEST:", f"PASS (dead-code mutant {silent}, printed-path mutant {caught}, the intended site flipped after two-byte characters)" if ok else f"FAIL ({silent}, {caught}, utf {utf})"); sys.exit(0 if ok else 1)
    if "--build-second" in sys.argv: build_second(); sys.exit(0)
    if "--build-refix" in sys.argv: build_refix(); sys.exit(0)
    if "--refix" in sys.argv:   # v0+46: gate line 4bb prints the record
        R = json.load(open(OUT3))["rows"]; c = {}
        for r in R: c[r["outcome"]] = c.get(r["outcome"], 0) + 1
        print("MUTATE GATE 2nd after fixes (v0+46): " + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + f" of {len(R)} · reached {sum(r.get('reach') == 'REACHED' for r in R)} of {sum(1 for r in R if r.get('line'))}")
        for r in R:
            if r.get("v45_outcome") != r["outcome"]: print(f"   {r['script']}:{r.get('line')} {r.get('op')} · v0+45 {r['v45_outcome']} ({r.get('v45_reach') or '-'}) → {r['outcome']} ({r.get('reach')}, {r.get('reach_hits')} hits)")
        sys.exit(0)
    if "--second" in sys.argv:
        R = json.load(open(OUT2))["rows"]; c = {}; c1 = {}
        for r in R: c[r["outcome"]] = c.get(r["outcome"], 0) + 1; c1[r.get("outcome_lines_only", r["outcome"])] = c1.get(r.get("outcome_lines_only", r["outcome"]), 0) + 1
        print("MUTATE GATE 2nd (v0+45): " + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + f" of {len(R)} · gate lines alone: " + " · ".join(f"{k} {v}" for k, v in sorted(c1.items())))
        for r in R:
            if r["outcome"] in ("SILENT", "VISIBLE"): print(f"   {r['outcome']:8s} {r['script']}:{r.get('line')} {r.get('op')} · {r.get('reach', '?')} ({r.get('reach_hits', '?')} hits)" + (f" · after fix: {r['after_fix']}" if r.get('after_fix') else "") + f" · lines {','.join(r['gate_lines'])}")
        sys.exit(0)
    if "--build" in sys.argv:
        only = [a for a in sys.argv[2:] if a.endswith(".py")]
        scripts = only or sorted({m for m in re.findall(r"scripts/([a-z_0-9]+\.py)", open(os.path.join(ROOT, "scripts", "check.sh")).read())} - {"mutate_gate.py"})
        work = tempfile.mkdtemp(prefix="mut44_"); dst = os.path.join(work, "analytical-cubit")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".lake")); os.symlink(os.path.join(REPO, ".git"), os.path.join(work, ".git"))
        rows = json.load(open(OUT))["rows"] if os.path.exists(OUT) and only else []
        rows = [r for r in rows if r["script"] not in scripts]
        for s in scripts:
            path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh"))
            site = first_compare(src); r = dict(script=s, gate_lines=[re.match(r'echo "(\S+)', l).group(1) if re.match(r'echo "(\S+)', l) else "?" for l in lines])
            if not lines: r.update(outcome="NO LINE"); rows.append(r); print(s, "NO LINE", flush=True); continue
            if site is None: r.update(outcome="NO SITE"); rows.append(r); print(s, "NO SITE", flush=True); continue
            mt = mutate(src, site)
            if mt is None: r.update(outcome="NO SITE", why="multi-line comparison"); rows.append(r); continue
            base = run_lines(dst, lines); open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
            r.update(line=site[0], op=SYM[site[4]] + " → " + SYM[FLIP[site[4]]], code=src.split("\n")[site[0] - 1].strip()[:120], base_fail=base["fail"],
                     outcome=score(base, mut), base_s=round(base["s"], 1), mut_s=round(mut["s"], 1))
            rows.append(r); print(s, r["outcome"], r["line"], r["op"], f'{r["base_s"]}s/{r["mut_s"]}s', flush=True)
            prev = json.load(open(OUT)) if os.path.exists(OUT) else {}
        json.dump(dict(prev, rule="first numeric comparison flipped", rows=rows), open(OUT, "w"), indent=1)
        shutil.rmtree(work, ignore_errors=True); sys.exit(0)
    R = json.load(open(OUT))["rows"]; c = {}
    for r in R: c[r["outcome"]] = c.get(r["outcome"], 0) + 1
    print("MUTATE GATE (v0+44): " + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + f" of {len(R)} scripts")
    for r in R:
        if r["outcome"] in ("SILENT", "VISIBLE"): print(f"   {r['outcome']:8s} {r['script']}:{r.get('line')} {r.get('op')} · lines {','.join(r['gate_lines'])} · {r.get('code','')[:70]}")
