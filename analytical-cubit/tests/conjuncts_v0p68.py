#!/usr/bin/env python3
"""v0+68: rerun on v0+68's source (the sweeps stop early). v0+67: rerun on v0+67's source (an outside-edge probe). v0+66: rerun on v0+66's source (a margin probe in the class sweeps). v0+64: v0+63's one-part measurement with the fault model WIDENED where each claim was narrowest (calls T1–T4).
Every claim that backed a survivor held only for the faults in its own family. Each now also meets a targeted input that makes ITS two
parts differ and nothing else:
   mask-83       len-first   the first length difference is named "len": line 83's second part False, line 85's still True
   mask-85       len-second  only the second length difference is named "len": line 85's second part False, line 83's still True
   together-97   msg-one     "key only on one side" is worded otherwise: a plant still gives one difference, its message no longer matches
   implied-322   tail#k      on run k, the first row that left loses its last character: it no longer ends in the old verdict, and the
                             arrived row still pairs with it (cut the verdict off, add the new one)
   classes-104/108/109       a grid of synthetic classes (abs × rel, rel below 1, never both zero) beside precision.json's classes
A claim "still holds" only if it holds under its family AND the targeted inputs. A broken claim backs nothing: each survivor it backed
must be killed by a targeted input, or it is open. (The two survivors on line 108 are killed by the gate itself now: check_clean's
class sweeps carry the two synthetic classes that broke classes-108.)
  conjuncts_v0p68.py --measure LOG      write records/conjuncts-v0p68.json
  conjuncts_v0p68.py --print            the summary line
  conjuncts_v0p68.py --claims           every claim, live, under its family and widened (gate line 4cf)
  conjuncts_v0p68.py --self-test        known-bads: the family alone keeps mask-83, the widened model breaks it; on v0+63's own source
                                        (from git) classes-108 holds over precision.json and breaks over the grid; control: classes-104
                                        holds over the grid"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
CC = os.path.join(AC, "scripts", "check_clean.py"); OUT = os.path.join(AC, "records", "conjuncts-v0p68.json")
REC = os.path.join(AC, "records", "mutants-v0p68-kinds.json"); REC63 = os.path.join(AC, "records", "mutants-v0p63-kinds.json")
import conjuncts_v0p63 as C63, conjuncts_v0p61 as C61
apply, run2, parts, instrument = C63.apply, C63.run2, C63.parts, C63.instrument
FAULTS, FAMILY, RUNS, SLOT_MODES, args_for, ok_mode, slots = C63.FAULTS, C63.FAMILY, C63.RUNS, C63.SLOT_MODES, C63.args_for, C63.ok_mode, C63.slots
LEN_FIRST = C63.LEN_FIRST
LEN_SECOND = [(a, b.replace("LF[0] == 1", "LF[0] == 2")) for a, b in LEN_FIRST]
MSG_ONE = [('out.append(f"{path}.{k}: key only on one side")', 'out.append(f"{path}.{k}: key on one side")')]
def tail(k):
    tick = C61.GOT.replace("    got =", "    RC_N[0] += 1; got =")
    return C61.COUNTER + [(C61.GOT, tick), (C61.CNT, "counts = tuple(len(x) for x in moved); LAST_MOVED[:] = [[(l[:-1] + 'x') if (RC_N[0] == %d and i == 0 and j == 0) else l for j, l in enumerate(x)] for i, x in enumerate(moved)]" % k)]
TARGETED = {"len-first": LEN_FIRST, "len-second": LEN_SECOND, "msg-one": MSG_ONE, **{f"tail#{k}": tail(k) for k in range(1, max(RUNS["--self-test-table"], RUNS["--self-test-verdict"]) + 1)}}
SHORTER_T = ["len-first", "len-second", "msg-one"]
GRID = {f"g{a:g}/{r:g}": dict(([("abs", a)] if a else []) + ([("rel", r)] if r else []))
        for a in (0, 1e-14, 1e-7, 1e-3, 0.005, 0.02, 0.5, 4.0, 100.0) for r in (0, 1e-15, 0.01, 0.1, 0.5, 0.9, 0.99) if a or r}
def declared():
    p = json.load(open(os.path.join(AC, "records", "precision.json"))); return {c: t for c, t in p["classes"].items() if not t.get("none")}
def claims(src, widened=True):
    """the four fault claims, live; with widened, each also meets the targeted faults. Returns (holds, the faults that break each)"""
    fam = {k: FAULTS[k] for k in FAMILY}
    if widened: fam.update({k: TARGETED[k] for k in SHORTER_T})
    runs = {"none": parts(run2(instrument(src), ["--self-test-shorter"])[1])}
    for k, e in fam.items(): runs[k] = parts(run2(instrument(apply(src, e)), ["--self-test-shorter"])[1])
    br = {"mask-83": [k for k, r in runs.items() if not all(a == b or not m for a, b, m in r.get("PART83", [[False, True, True]]))],
          "mask-85": [k for k, r in runs.items() if not all(a == b or not m for a, b, m in r.get("PART85", [[False, True, True]]))],
          "together-97": [k for k, r in runs.items() if not all(a == b for a, b in r.get("PART97", [[False, True]]))],
          "seen": [k for k, r in runs.items() if not (len(r.get("PART83", [])) == 1 and len(r.get("PART97", [])) == 8)]}
    import tempfile
    fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name; subprocess.run([sys.executable, CC, "--fixture-log", fx], capture_output=True)
    tr = {}
    for mode, ar in (("--self-test-table", ["--self-test-table"]), ("--self-test-verdict", ["--self-test-verdict", fx])):
        ks = [f"{nm}@{j}" for nm in ("left", "arrived") for j in range(1, RUNS[mode] + 1)] + ([f"tail#{j}" for j in range(1, RUNS[mode] + 1)] if widened else [])
        tr[("none", mode)] = parts(run2(instrument(src), ar)[1])
        for k in ks: tr[(k, mode)] = parts(run2(instrument(apply(src, FAULTS.get(k) or TARGETED[k])), ar)[1])
    os.unlink(fx)
    br["implied-322"] = sorted({k for (k, md), r in tr.items() if not all(a or not b for a, b in r.get("PART322", []))})
    tested = all(len(r.get("PART322", [])) >= 3 for r in tr.values()) and any(not a for r in tr.values() for a, b in r.get("PART322", []))
    if not tested: br["implied-322"].append("(untested)")
    return {k: not v for k, v in br.items()}, br
def class_count(src, lines, classes):
    """the given statements run for every class; the counts they make"""
    ns = {}; w = re.search(r"^def within\(.*?(?=^\S)", src, re.M | re.S).group(0); exec(w, ns)
    def count(stmts):
        n = {"inout": 0, "inout2": 0}
        for c, t in classes.items():
            loc = dict(ns, t=t, inout=0, inout2=0)
            for s_ in stmts: exec(s_.strip(), loc)
            n["inout"] += loc["inout"]; n["inout2"] += loc["inout2"]
        return n
    return count
def classes_claims(src, rows, muts, M, classes):
    """per surviving mutant on lines 104, 108, 109 (by text): its statements against the original ones, for every class given"""
    sl = src.split("\n"); out = {}
    for r, m in zip(rows, muts):
        if r["mark"] != "code" or r["outcome"] == "CAUGHT": continue
        code = sl[r["line"] - 1]
        if not any(p in code for p, c in C63.CLAIM_OF if c.startswith("classes")): continue
        L = r["line"]; pair = [L - 1, L] if "inout" in code else [L, L + 1]
        ml = M.apply_kind(src, m).split("\n"); cnt = class_count(src, pair, classes)
        out[(r["line"], r["change"], M.surv_index(rows, r))] = cnt([sl[j - 1] for j in pair]) == cnt([ml[j - 1] for j in pair])
    return out
def classes_by_claim(src, rows, M, only=None):
    """per claim, over the logic survivors it backs (only: their survivor indices; the data survivors on these lines are another class)"""
    muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
    dec = declared(); fam = classes_claims(src, rows, muts, M, dec); wid = classes_claims(src, rows, muts, M, {**dec, **GRID})
    sl = src.split("\n"); per = {}
    for key in fam:
        if only is not None and key[2] not in only: continue
        c = next(c for p, c in C63.CLAIM_OF if p in sl[key[0] - 1]); f, w = per.get(c, (True, True)); per[c] = (f and fam[key], w and wid[key])
    return per, fam, wid, muts
def LOGIC63(): return {o["i"] for o in json.load(open(os.path.join(AC, "records", "conjuncts-v0p63.json")))["rows"]}
if __name__ == "__main__":
    a = sys.argv[1:]
    import mutate_gate as M
    if a[:1] == ["--claims"]:
        src = open(CC).read(); res0, _ = claims(src, False); res, br = claims(src, True)
        d = json.load(open(OUT)) if os.path.exists(OUT) else None
        backing = sorted({o["claim"] for o in d["rows"] if not o["killed_by"] and o["claim"]}) if d else []
        cls = {}
        try: M.kind_mutants(src) and classes_by_claim(src, json.load(open(REC))["scripts"]["check_clean.py"]["after_fix"], M, set())
        except AssertionError:   # v0+66: check_clean changed; v0+64's rows no longer pair with it
            print("CLAIMS v0+68: carried to v0+69 (check_clean changed, so v0+68's rows no longer pair with it)"); sys.exit(0)
        if os.path.exists(REC):
            per, _, _, _ = classes_by_claim(src, json.load(open(REC))["scripts"]["check_clean.py"]["after_fix"], M, {o["i"] for o in d["rows"]} if d else set())
            cls = {c: w for c, (f, w) in per.items()}
        allres = {**res, **cls}
        ok = d is not None and all(allres.get(c, False) for c in backing) and all(res0.values())
        print(f"CLAIMS v0+68: {'PASS' if ok else 'FAIL'} · under the family alone: {'all hold' if all(res0.values()) else 'BROKEN'} · widened: "
              + " · ".join(f"{k} {'holds' if v else 'BROKEN by ' + ', '.join(br[k])}" for k, v in res.items())
              + "".join(f" · {c} {'holds' if w else 'BROKEN by the grid'}" for c, w in sorted(cls.items())) + f" · backing a survivor: {', '.join(backing) or 'none'}")
        sys.exit(0 if ok else 1)
    if a[:1] == ["--print"]:
        d = json.load(open(OUT)); c = d["counts"]
        print(f"CONJUNCTS v0+68: {d['survivors']} logic survivors of check_clean · killed by a one-part fault {c['killed']} (of them by a targeted fault {c['targeted']}; "
              f"{', '.join(f'{k} {v}' for k, v in sorted(d['by_fault'].items()))}) · backed by a claim that holds widened {c['claimed']} · neither {c['neither']} · "
              f"claims broken by a targeted input {', '.join(d['broken']) or 'none'} · (mode, slot) pairs {d['slots_total']}, unseen in their own mode {len(d['slots_nothing'])}")
        sys.exit(0 if c["neither"] == 0 and not d["slots_nothing"] else 1)
    if a[:1] == ["--self-test"]:
        src = open(CC).read(); f0, _ = claims(src, False); w1, br1 = claims(src, True)
        old = subprocess.run(["git", "-C", AC, "show", "78b6d74:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
        per63, _, _, _ = classes_by_claim(old, json.load(open(REC63))["scripts"]["check_clean.py"]["after_fix"], M, LOGIC63())
        ok = all(f0.values()) and not w1["mask-83"] and per63["classes-108"] == (True, False) and per63["classes-104"] == (True, True)
        print(f"CONJUNCTS v0+68 SELF-TEST (the family alone against the widened model; v0+63's own source over precision.json and over the grid): {'PASS' if ok else 'FAIL'} · "
              f"family alone, every fault claim holds: {all(f0.values())} · widened, mask-83: {'holds' if w1['mask-83'] else 'broken by ' + ', '.join(br1['mask-83'])} · "
              f"v0+63's source, classes-108: {'holds' if per63['classes-108'][0] else 'broken'} over precision.json, {'holds' if per63['classes-108'][1] else 'broken'} over the grid · "
              f"control classes-104 over the grid: {'holds' if per63['classes-104'][1] else 'broken'}")
        sys.exit(0 if ok else 1)
    if a[:1] == ["--measure"]:
        log = os.path.abspath(a[1]); src = open(CC).read(); sl = src.split("\n")
        rows = json.load(open(REC))["scripts"]["check_clean.py"]["after_fix"]
        h0 = next(j for j, l in enumerate(sl, 1) if l.startswith("def rows_paired(")); h1 = next(j for j in range(h0 + 1, len(sl) + 1) if not sl[j - 1].startswith((" ", "\t")) and sl[j - 1].strip())
        HELPER = set(range(h0, h1))
        ft = {x["i"]: x for x in json.load(open(os.path.join(AC, "records", "fixture-trips-v0p68.json")))["rows"]}
        per, _, cc, muts = classes_by_claim(src, rows, M, {i for i, x in ft.items() if x["outcome"] == "same" and not x["data"]})
        res0, _ = claims(src, False); res, br = claims(src, True)
        ALL = {**FAULTS, **TARGETED}
        noticed = {}; alone = {}; out = []; by = {}
        for r, m in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] == "CAUGHT": continue
            i = M.surv_index(rows, r); x = ft.get(i); helper = r["line"] in HELPER
            if not helper and (not x or x["outcome"] != "same" or x["data"]): continue
            modes = SLOT_MODES if helper else [x["mode"]]; killed = None; tried = []; mode = modes[0]
            for md in modes:
                for name, edits in ALL.items():
                    if not ok_mode(md, name): continue
                    mode = md; ar = args_for(md, log); fsrc = apply(src, edits)
                    if fsrc is None: continue
                    if (name, md) not in noticed: alone[(name, md)] = run2(fsrc, ar); noticed[(name, md)] = alone[(name, md)][0] != 0
                    if not noticed[(name, md)]: continue
                    both = apply(M.apply_kind(src, m), edits)
                    if both is None: continue
                    rc, so = run2(both, ar); tried.append(name)
                    if rc == 0: killed = f"{name} (exit)"; break
                    if so != alone[(name, md)][1]: killed = f"{name} (output)"; break
                if killed: break
            code = sl[r["line"] - 1].strip(); claim = None; holds = None
            if not killed:
                claim = next((c for p, c in C63.CLAIM_OF if p in code), None)
                holds = cc.get((r["line"], r["change"], i)) if claim and claim.startswith("classes") else res.get(claim) if claim else None
            out.append(dict(i=i, line=r["line"], change=r["change"], kind=r["kind"], mode=mode, code=code[:160], killed_by=killed, targeted=bool(killed) and killed.split(" ")[0] in TARGETED,
                            tried=tried, claim=claim, claim_holds=holds, helper=helper))
            if killed: by[killed.split(" ")[1].strip("()")] = by.get(killed.split(" ")[1].strip("()"), 0) + 1
        old = subprocess.run(["git", "-C", AC, "show", "78b6d74:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
        per63, _, _, _ = classes_by_claim(old, json.load(open(REC63))["scripts"]["check_clean.py"]["after_fix"], M, LOGIC63())
        mat, nothing = slots(src, log)
        widened = {**res, **{c: w for c, (f, w) in per.items()}}; family = {**res0, **{c: f for c, (f, w) in per.items()}}
        c = dict(killed=sum(1 for o in out if o["killed_by"]), targeted=sum(1 for o in out if o["targeted"]), claimed=sum(1 for o in out if not o["killed_by"] and o["claim_holds"]),
                 neither=sum(1 for o in out if not o["killed_by"] and not o["claim_holds"]))
        json.dump(dict(about="v0+64: each logic survivor of check_clean against one-part faults and each claim's targeted input; a survivor no fault kills is backed only by a claim that holds widened",
                       log=os.path.basename(log), survivors=len(out), counts=c, by_fault=by, claims_family=family, claims_widened=widened, breakers=br,
                       broken=sorted(k for k, v in widened.items() if not v), classes_v0p63_source={c: dict(family=f, widened=w) for c, (f, w) in per63.items()}, grid=len(GRID), slots_total=len(mat), slots_nothing=nothing,
                       slots={f"{k} {md}": v for (k, md), v in mat.items()}, rows=out), open(OUT, "w"), indent=1)
        print(f"wrote {OUT}: {c} {by} · slots {len(mat)}, unseen {nothing} · family {family} · widened {widened} · breakers {br}")
