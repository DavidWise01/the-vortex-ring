#!/usr/bin/env python3
"""v0+63: v0+62's measurement with the STRICT slot rule: a (mode, slot) pair passes only if that mode notices that slot on that run; a slot noticed in another mode no longer counts. The 12 blind runs v0+62 named (untracked 1–4, the table's run 5) now read every list.
v0+62: the one-part fault measurement again (v0+61's, on v0+62's source), with three changes (calls R1–R3, S1–S2):
1. SLOTS. Every fault slot (output@k, counts@k, which@k) is run alone in EVERY self-test mode, with k only up to that mode's number of
   child runs (table 5, untracked 7, verdict 3, verdict-flip 1). A slot "lands on nothing" if no mode notices it. v0+61 stopped at each
   survivor's first kill and filled this in patchily.
2. CLAIMS. A survivor no fault kills is backed only by a CLAIM that runs, never by a sentence alone:
   mask      (lines 83, 85) under every fault in the shorter's family, the line's two parts are equal, or a later conjunct that also
             feeds `ok` is False, so `and` and `or` give the same verdict. Read from a copy of check_clean that prints the parts.
   together  (line 97) under every fault, in every planted leaf, `len(got) == 1` and the message match are equal.
   implied   (rows_paired) "every row that left ends in old" is implied by "the rows that arrived pair with them", on every call, under
             every one-list fault on the table's runs: so dropping the first part (0 → -1 reads the always-empty missing list) changes nothing.
   classes   (lines 104, 108, 109) the mutated statements, run beside the original ones for every class in records/precision.json,
             give the same count; ± is symmetric under within's abs, and an outside move made bigger stays outside.
   The shorter's fault family: length, zero, and `lies` (diffs reports a difference between two equal top-level records).
3. The claims run in the gate (--claims), and a known-bad breaks one (--self-test-claims).
  Also measured: survivors in rows_paired (a helper every self-test calls), against the faults in every mode that calls it.
  conjuncts_v0p63.py --measure LOG      write records/conjuncts-v0p63.json
  conjuncts_v0p63.py --print            the summary line
  conjuncts_v0p63.py --claims           every claim, run now (gate line 4cd)
  conjuncts_v0p63.py --slots LOG        the full slot matrix (written into the record by --measure, printed here)
  conjuncts_v0p63.py --self-test        known-bads: (R2) a fault making only line 83's second part False breaks 83's claim; (S2) an untracked
                                        self-test that ignores run 6's rows leaves which@6 landing on nothing; controls hold"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
CC = os.path.join(AC, "scripts", "check_clean.py"); OUT = os.path.join(AC, "records", "conjuncts-v0p63.json")
import conjuncts_v0p61 as C61, fixture_trips_v0p59 as F59
apply, run2 = C61.apply, C61.run2
RUNS = {"--self-test-table": 5, "--self-test-untracked": 7, "--self-test-verdict": 3, "--self-test-verdict-flip": 1}
SLOT_MODES = ["--self-test-table", "--self-test-untracked", "--self-test-verdict", "--self-test-verdict-flip"]
FAULTS = {k: v for k, v in C61.FAULTS.items() if "@" not in k or int(k.split("@")[1]) <= max(RUNS.values())}   # k = 8 removed: no mode has 8 runs
LIES = [('    """every leaf that differs beyond its declared class (not just the first)"""\n    out = []',
         '    """every leaf that differs beyond its declared class (not just the first)"""\n    out = []\n    if a == b and path == "" and fname == "results-v0.json": return ["planted lie"]')]
FAULTS["lies"] = LIES
# v0+62: "which" split by list. which@k puts an extra row into all four lists at once, so a check of one list can't be told from a check of
# all four; a mutant that turns one of rows_paired's ands into or survived it. Each of these puts the extra row into ONE list only.
for k in range(1, max(RUNS.values()) + 1):
    tick = C61.GOT.replace("    got =", "    RC_N[0] += 1; got =")
    for nm, j in (("left", 0), ("arrived", 1), ("new", 2), ("missing", 3)):
        FAULTS[f"{nm}@{k}"] = C61.COUNTER + [(C61.GOT, tick), (C61.CNT, "counts = tuple(len(x) for x in moved); LAST_MOVED[:] = [x + (['?'] if (RC_N[0] == %d and i == %d) else []) for i, x in enumerate(moved)]" % (k, j))]
FAMILY = ["length", "zero", "lies"]
LEN_FIRST = [('        if len(a) != len(b): out.append(f"{path}: length {len(a)} vs {len(b)}")',
              '        if len(a) != len(b): LF[0] += 1; out.append(f"{path}: " + ("len" if LF[0] == 1 else "length") + f" {len(a)} vs {len(b)}")'),
             ('def diffs(a, b, fname, path=""):', 'LF = [0]\ndef diffs(a, b, fname, path=""):')]   # known-bad: 'len' on the first length diff only (out), 'length' on the rest (out2)
def ok_mode(mode, k): return "@" not in k or int(k.split("@")[1]) <= RUNS.get(mode, 0)
def instrument(src):
    """a copy of check_clean whose shorter self-test prints the parts each claim is about"""
    sl = src.split("\n"); ins = []
    def after(pat, text, before=False):
        i = next(j for j, l in enumerate(sl) if pat in l); ind = sl[i][:len(sl[i]) - len(sl[i].lstrip())]; ins.append((i if before else i + 1, ind + text))
    after('got = diffs(L, M2, "results-v0.json"); leaf = leaf and len(got) == 1', 'print("PART97", len(got) == 1, bool(got) and (got[0] == want if want.endswith("]") else got[0].startswith(want)))')
    after("    ok = ok and leaf", 'print("PART83", same == [], any("st0" in x and "length" in x for x in out), any("st0" in x and "length" in x for x in out2) and leaf); '
                                   'print("PART85", same == [] and any("st0" in x and "length" in x for x in out), any("st0" in x and "length" in x for x in out2), leaf)', before=True)
    after("    L = LAST_MOVED", 'print("PART322", all(l.endswith(old) for l in L[0]), L[1] == sorted(l[:len(l) - len(old)] + new for l in L[0]))')
    for i, t in sorted(ins, reverse=True): sl.insert(i, t)
    return "\n".join(sl)
def parts(out):
    d = {}
    for l in out.split("\n"):
        m = re.match(r"(PART\d+) (.*)", l)
        if m: d.setdefault(m.group(1), []).append([w == "True" for w in m.group(2).split()])
    return d
def class_claim(src, lines):
    """the given statements, original and each surviving mutant's, run for every class; True if every mutant gives the original's count"""
    sys.argv = [sys.argv[0]]; ns = {}
    w = re.search(r"^def within\(.*?(?=^\S)", src, re.M | re.S).group(0); exec(w, ns)
    prec = json.load(open(os.path.join(AC, "records", "precision.json"))); cls = {c: t for c, t in prec["classes"].items() if not t.get("none")}
    def count(stmts):
        n = {"inout": 0, "inout2": 0}
        for c, t in cls.items():
            loc = dict(ns, t=t, inout=0, inout2=0)
            for s_ in stmts: exec(s_.strip(), loc)
            n["inout"] += loc["inout"]; n["inout2"] += loc["inout2"]
        return n
    return count
def claims(src, extra=None):
    """every claim, evaluated now; extra = one more fault for the shorter's family (the known-bad)"""
    fam = {k: FAULTS[k] for k in FAMILY}
    if extra: fam["extra"] = extra
    runs = {"none": parts(run2(instrument(src), ["--self-test-shorter"])[1])}
    for k, e in fam.items(): runs[k] = parts(run2(instrument(apply(src, e)), ["--self-test-shorter"])[1])
    res = {}
    res["mask-83"] = all(a == b or not m for r in runs.values() for a, b, m in r.get("PART83", [[False, True, True]]))
    res["mask-85"] = all(a == b or not m for r in runs.values() for a, b, m in r.get("PART85", [[False, True, True]]))
    res["together-97"] = all(a == b for r in runs.values() for a, b in r.get("PART97", [[False, True]]))
    res["seen"] = all(len(r.get("PART83", [])) == 1 and len(r.get("PART97", [])) == 8 for r in runs.values())   # the instrument ran in every copy
    # implied-322: in rows_paired, "every row that left ends in old" is implied by "the rows that arrived are those rows with new": on every
    # call, in the table self-test (synthetic log) under every one-list fault on rows that left or arrived, and with none
    import tempfile
    fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name; subprocess.run([sys.executable, CC, "--fixture-log", fx], capture_output=True)
    tr = {}
    for mode, ar in (("--self-test-table", ["--self-test-table"]), ("--self-test-verdict", ["--self-test-verdict", fx])):   # the table short-circuits rows_paired when its rows are wrong; the verdict self-test calls it on every run
        tr[("none", mode)] = parts(run2(instrument(src), ar)[1])
        for k in [f"{nm}@{j}" for nm in ("left", "arrived") for j in range(1, RUNS[mode] + 1)]: tr[(k, mode)] = parts(run2(instrument(apply(src, FAULTS[k])), ar)[1])
    os.unlink(fx)
    res["implied-322"] = all(a or not b for r in tr.values() for a, b in r.get("PART322", [])) and all(len(r.get("PART322", [])) >= 3 for r in tr.values()) \
        and any(not a for r in tr.values() for a, b in r.get("PART322", []))   # and the first part was False at least once, so the claim was tested
    return res, list(fam)
CLAIM_OF = [("return all(l.endswith(old) for l in L[0])", "implied-322"), ("ok = same == [] and any(\"st0\"", "mask-83"), ("ok = ok and any(\"st0\"", "mask-85"), ("got = diffs(L, M2", "together-97"),
            ("inout += within(t, 10.0", "classes-104"), ("tol2 = t.get(\"abs\", 0)", "classes-108"), ("inout2 += within(t, 0.5", "classes-109")]
def classes_claims(src, rows, muts, M):
    """per surviving mutant on lines 104, 108, 109: its statements against the original ones, for every class"""
    sl = src.split("\n"); out = {}
    for r, m in zip(rows, muts):
        if r["mark"] != "code" or r["outcome"] == "CAUGHT": continue
        code = sl[r["line"] - 1]
        if not any(p in code for p, c in CLAIM_OF if c.startswith("classes")): continue
        L = r["line"]; pair = [L - 1, L] if "inout" in code else [L, L + 1]   # the line that computes the moves, and the line that counts
        ml = M.apply_kind(src, m).split("\n"); count = class_claim(src, pair)
        out[(r["line"], r["change"], M.surv_index(rows, r))] = count([sl[j - 1] for j in pair]) == count([ml[j - 1] for j in pair])
    return out
FULL_SLOTS = [True]   # the per-list slots too
def args_for(mode, log): return [mode] + ([log] if log and mode in F59.LOGGED else [])
def slots(src, log, modes=SLOT_MODES, edits=None):
    """a slot is noticed in a mode if, with that fault alone, the self-test exits otherwise or prints otherwise than with no fault"""
    base = apply(src, edits) if edits else src; mat = {}
    for mode in modes:
        ar = args_for(mode, log); clean = run2(base, ar)
        for k, e in FAULTS.items():
            if "@" not in k or not ok_mode(mode, k): continue
            if any(k.startswith(w) for w in ("left@", "arrived@", "new@", "missing@")) and not FULL_SLOTS[0]: continue
            f = apply(base, e); r = run2(f, ar) if f is not None else clean; mat[(k, mode)] = f is not None and r != clean
    return mat, sorted(f"{k} {md}" for (k, md), v in mat.items() if not v)   # v0+63, strict: every unseen pair, in its own mode
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--claims"]:
        src = open(CC).read(); res, fam = claims(src)
        ok = all(res.values())
        print(f"CLAIMS v0+63: {'PASS' if ok else 'FAIL'} · under the shorter's faults ({', '.join(fam)}) and with none: " + " · ".join(f"{k} {'holds' if v else 'BROKEN'}" for k, v in res.items()))
        sys.exit(0 if ok else 1)
    if a[:1] == ["--print"]:
        d = json.load(open(OUT)); c = d["counts"]
        print(f"CONJUNCTS v0+63: {d['survivors']} logic survivors of check_clean · killed by a one-part fault {c['killed']} ({', '.join(f'{k} {v}' for k, v in sorted(d['by_fault'].items()))}) · "
              f"backed by a claim that holds {c['claimed']} · neither {c['neither']} · (mode, slot) pairs {d['slots_total']}, unseen in their own mode {len(d['slots_nothing'])}")
        sys.exit(0 if c["neither"] == 0 and not d["slots_nothing"] else 1)
    if a[:1] == ["--self-test"]:
        import tempfile
        src = open(CC).read(); res0, _ = claims(src); res1, _ = claims(src, LEN_FIRST)
        # B2: run 2 (the planted lowercase line) ignores the verdict rows; S1: v0+62's own source, from git, under the strict rule
        ign = [("right = (LAST_MOVED[2] + LAST_MOVED[3]) == w and not LAST_MOVED[0] + LAST_MOVED[1];", "right = (LAST_MOVED[2] + LAST_MOVED[3]) == w and (RC_N[0] != 2 and not LAST_MOVED[0] + LAST_MOVED[1] or RC_N[0] == 2);"),
               ("LAST_MOVED = []\n", "LAST_MOVED = []\nRC_N = globals().get('RC_N', [0])\n")]
        _, unseen0 = slots(src, None, ["--self-test-untracked"]); m1, _ = slots(src, None, ["--self-test-untracked"], ign)
        l2 = m1.get(("left@2", "--self-test-untracked"))
        old = subprocess.run(["git", "-C", AC, "show", "0fca805:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
        _, unseen62 = slots(old, None, ["--self-test-table", "--self-test-untracked"])
        ok = all(res0.values()) and not res1["mask-83"] and res1["seen"] and l2 is False and not unseen0 and len(unseen62) == 12
        print(f"CONJUNCTS v0+63 SELF-TEST (a fault making only line 83's second part False; run 2 ignoring the verdict rows; v0+62's own source under the strict rule): {'PASS' if ok else 'FAIL'} · "
              f"every claim holds on the unchanged copy: {all(res0.values())} · with the known-bad fault, mask-83: {'holds' if res1['mask-83'] else 'broken'} · "
              f"left@2 in untracked, run 2 ignoring the verdict rows: {'noticed' if l2 else 'unseen'} · unchanged, unseen pairs in untracked: {len(unseen0)} · "
              f"v0+62's source, unseen pairs in table and untracked: {len(unseen62)}")
        sys.exit(0 if ok else 1)
    if a[:1] in (["--measure"], ["--slots"]):
        import mutate_gate as M
        log = os.path.abspath(a[1]); src = open(CC).read(); sl = src.split("\n")
        if a[0] == "--slots":
            mat, nothing = slots(src, log); print(f"slots {len(mat)} · landing on nothing {nothing}"); sys.exit(0)
        rows = json.load(open(os.path.join(AC, "records", "mutants-v0p63-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
        h0 = next(j for j, l in enumerate(sl, 1) if l.startswith("def rows_paired(")); h1 = next(j for j in range(h0 + 1, len(sl) + 1) if not sl[j - 1].startswith((" ", "\t")) and sl[j - 1].strip())
        HELPER = set(range(h0, h1)); CUR = [None]
        def setmode(md): CUR[0] = md
        muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
        ft = {x["i"]: x for x in json.load(open(os.path.join(AC, "records", "fixture-trips-v0p63.json")))["rows"]}
        res, fam = claims(src); cc = classes_claims(src, rows, muts, M)
        noticed = {}; alone = {}; out = []; by = {}
        for r, m in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] == "CAUGHT": continue
            i = M.surv_index(rows, r); x = ft.get(i); helper = r["line"] in HELPER
            if not helper and (not x or x["outcome"] != "same" or x["data"]): continue
            modes = SLOT_MODES if helper else [x["mode"]]; killed = None; tried = []; mode = modes[0]
            for name, edits in ((nm, e) for md in modes for nm, e in FAULTS.items() if ok_mode(md, nm) and (setmode(md) or True)):
                mode = CUR[0]; ar = args_for(mode, log)
                fsrc = apply(src, edits)
                if fsrc is None: continue
                if (name, mode) not in noticed: alone[(name, mode)] = run2(fsrc, ar); noticed[(name, mode)] = alone[(name, mode)][0] != 0
                if not noticed[(name, mode)]: continue
                both = apply(M.apply_kind(src, m), edits)
                if both is None: continue
                rc, so = run2(both, ar); tried.append(name)
                if rc == 0: killed = f"{name} (exit)"; break
                if so != alone[(name, mode)][1]: killed = f"{name} (output)"; break
            code = sl[r["line"] - 1].strip(); claim = None; holds = None
            if not killed:
                claim = next((c for p, c in CLAIM_OF if p in code), None)
                holds = cc.get((r["line"], r["change"], i)) if claim and claim.startswith("classes") else res.get(claim) if claim else None
            out.append(dict(i=i, line=r["line"], change=r["change"], kind=r["kind"], mode=mode, code=code[:160], killed_by=killed, tried=tried, claim=claim, claim_holds=holds, helper=helper))
            if killed: by[killed.split(" ")[1].strip("()")] = by.get(killed.split(" ")[1].strip("()"), 0) + 1
        mat, nothing = slots(src, log)
        c = dict(killed=sum(1 for o in out if o["killed_by"]), claimed=sum(1 for o in out if not o["killed_by"] and o["claim_holds"]), neither=sum(1 for o in out if not o["killed_by"] and not o["claim_holds"]))
        json.dump(dict(about="v0+62: each logic survivor of check_clean against one-part faults; a survivor no fault kills is backed only by a claim that runs",
                       log=os.path.basename(log), survivors=len(out), counts=c, by_fault=by, claims=res, family=fam, slots_total=len(mat), slots_nothing=nothing,
                       slots={f"{k} {md}": v for (k, md), v in mat.items()}, rows=out), open(OUT, "w"), indent=1)
        print(f"wrote {OUT}: {c} {by} · slots {len(mat)}, landing on nothing {nothing} · claims {res}")
