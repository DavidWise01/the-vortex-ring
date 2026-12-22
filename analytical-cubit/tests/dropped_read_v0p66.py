#!/usr/bin/env python3
"""v0+66: every named loss read (calls R1–R3). A dropped caught mutant whose counterpart survives is a LOSS only if the counterpart is
the same mutant in the same role: the same text replaced, with the same 6 characters on each side of it. Otherwise it is a ROLE CHANGE:
the token is somewhere else in the rewritten code and what the old check guarded is guarded another way. Each named one also carries a
reading, written by hand from the two sources, in records/dropped-read-v0p66.json; the rule and the reading must agree.
  dropped_read_v0p66.py               every named one in the history, read (gate line 4ch)
  dropped_read_v0p66.py --self-test   known-bad: a planted rewrite (spacing only) whose counterpart is made to survive with the same
                                      surroundings is read as a LOSS and fails; the control, its surroundings changed, is a role change"""
import difflib, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts"))
import score as SC, mutate_gate as M
COMMIT = {"v0p56": "36c8a9f", "v0p57": "8e70c8c", "v0p58": "87ee7ad", "v0p59": "4fe165f", "v0p60": "9416b04", "v0p61": "112034b", "v0p62": "0fca805",
          "v0p63": "78b6d74", "v0p64": "fcccba2", "v0p66": "5be3da9"}   # v0+67: v0+66 is committed; read its source from git
READ = os.path.join(AC, "records", "dropped-read-v0p66.json"); K = 6
def source(tag):
    if COMMIT[tag] is None: return open(os.path.join(AC, "scripts", "check_clean.py")).read()
    return subprocess.run(["git", "-C", AC, "show", f"{COMMIT[tag]}:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
def muts_of(src, rows):
    ms = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(ms) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, ms)); return ms
def span(src, m):
    """the replaced text and the K characters on each side of it, on the mutated line"""
    a = src.split("\n")[m[4] - 1]; b = M.apply_kind(src, m).split("\n")[m[4] - 1]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False); ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    i, j = ops[0][1], ops[-1][2]
    return a[i:j], a[max(0, i - K):i], a[j:j + K]
def rule(old_src, old_m, new_src, new_m):
    o, n = span(old_src, old_m), span(new_src, new_m); return "loss" if o == n else "role change", o, n
def named(tag0, tag1, old_src=None, new_src=None, old_rows=None, new_rows=None):
    old_rows = old_rows if old_rows is not None else SC.cc_rows(tag0); new_rows = new_rows if new_rows is not None else SC.cc_rows(tag1)
    old_src = old_src or source(tag0); new_src = new_src or source(tag1); om, nm = muts_of(old_src, old_rows), muts_of(new_src, new_rows); out = []
    for d in SC.dropped(old_rows, new_rows):
        if d["status"] != "survives": continue
        v, o, n = rule(old_src, om[d["o_index"]], new_src, nm[d["c_index"]])
        out.append(dict(pair=f"{tag0} → {tag1}", line=d["line"], new_line=d["new_line"], change=d["change"], o_index=d["o_index"], rule=v, old=o, new=n))
    return out
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        src = source("v0p66"); rows = SC.cc_rows("v0p66"); sl = src.split("\n")
        L = next(r["line"] for r in rows if r["change"] == "drop not" and r["outcome"] == "CAUGHT" and r["mark"] == "code" and "on purpose" in sl[r["line"] - 1])
        def plant(edit):
            s2 = sl[:]; s2[L - 1] = edit(s2[L - 1]); src2 = "\n".join(s2); r2 = json.loads(json.dumps(rows))
            for r in r2:
                if r["line"] == L: r["code"] = s2[L - 1].strip()
            c = next(r for r in r2 if r["line"] == L and r["change"] == "drop not"); c["outcome"] = "SILENT"
            return named("v0p66", "planted", src, src2, rows, r2)
        loss = plant(lambda l: l.replace("on purpose", "on  purpose"))                          # spacing only, in the comment: the check that caught it is gone, nothing else moved
        ctrl = plant(lambda l: l.replace(") and not within(t, 10.0", ") and  not within(t, 10.0"))  # the token's surroundings changed
        ok = len(loss) == 1 and loss[0]["rule"] == "loss" and len(ctrl) == 1 and ctrl[0]["rule"] == "role change"
        print(f"DROPPED READ SELF-TEST (a planted rewrite whose counterpart survives in the same role; the control with its surroundings changed): {'PASS' if ok else 'FAIL'} · "
              f"planted on line {L} (drop not): {loss[0]['rule'] if loss else 'not named'} · control: {ctrl[0]['rule'] if ctrl else 'not named'}"); sys.exit(0 if ok else 1)
    if sys.argv[1:] == ["--current"]:   # v0+64 → v0+66: every dropped caught mutant has a caught twin, by the rule or by a reading that names it
        rec = json.load(open(READ)); old_src, new_src = source("v0p64"), source("v0p66"); orows, nrows = SC.cc_rows("v0p64"), SC.cc_rows("v0p66")
        om, nm = muts_of(old_src, orows), muts_of(new_src, nrows); d = SC.dropped(orows, nrows); bad = []; moved = 0
        for x in d:
            if x["status"] == "caught": continue
            r = next((m for m in rec["moved"] if m["pair"] == "v0p64 → v0p66" and m["line"] == x["line"] and m["change"] == x["change"]), None)
            if r is None: bad.append(f"line {x['line']} {x['change']}: no twin and no reading"); continue
            tw = [i for i, y in enumerate(nrows) if y["line"] == r["twin"]["line"] and y["change"] == r["twin"]["change"]][r["twin"]["place"]]
            same = span(old_src, om[x["o_index"]])[0] == span(new_src, nm[tw])[0]; caught = nrows[tw]["outcome"] == "CAUGHT" and nrows[tw]["mark"] == "code"
            if same and caught: moved += 1
            else: bad.append(f"line {x['line']} {x['change']}: the named twin is {'not the same token' if not same else 'not caught'}")
        ok = not bad
        print(f"DROPPED v0+66: {'PASS' if ok else 'FAIL'} · v0p64 → v0p66: caught mutants dropped because their line changed {len(d)} · a caught twin on the aligned line {sum(x['status'] == 'caught' for x in d)} · "
              f"moved to another line, its twin read, the same token and caught {moved} · unaccounted {len(bad)}" + "".join(f" · {b}" for b in bad)); sys.exit(0 if ok else 1)
    rec = json.load(open(READ)); got = []
    for x, y in zip(SC.HISTORY66, SC.HISTORY66[1:]): got += named(x, y)
    key = lambda d: f"{d['pair']} · line {d['line']} → {d['new_line']} · {d['change']} · old row {d['o_index']}"
    readings = {r["key"]: r for r in rec["readings"]}
    unread = [key(d) for d in got if key(d) not in readings]; disagree = [key(d) for d in got if key(d) in readings and readings[key(d)]["verdict"] != d["rule"]]
    losses = [key(d) for d in got if d["rule"] == "loss"]
    for d in got:
        r = readings.get(key(d)); print(f"   {key(d)}: {d['rule']} · old {d['old'][1]!r}[{d['old'][0]}]{d['old'][2]!r} · new {d['new'][1]!r}[{d['new'][0]}]{d['new'][2]!r}".replace('"', "'"))
    ok = not unread and not disagree
    print(f"DROPPED READ v0+66: {'PASS' if ok else 'FAIL'} · named in the history {len(got)} · read {len(got) - len(unread)} · by the rule: loss {len(losses)}, role change {len(got) - len(losses)} · "
          f"each reading agrees with the rule: {not disagree}"); sys.exit(0 if ok else 1)
