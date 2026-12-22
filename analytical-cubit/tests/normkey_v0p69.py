#!/usr/bin/env python3
"""v0+69: the records keyed on the normalized line (calls H3, H4). v0+68 keyed on the whole stripped line, so a comment or spacing edit
dropped that line's mutants from the fixed set and sent them hunting for twins. Here a row's text is its line's normalized text
(scripts/linekey.py: the code tokens that start on it, one space apart), from that round's source in git. From v0+69 on each row also
carries line_nsha, checked against the source. The fixed set and the twin search then run as before.
  normkey_v0p69.py               every round since v0+56: whole lines against normalized lines (gate line 4ck)
  normkey_v0p69.py --self-test   known-bads: a comment-only edit to a caught mutant's line drops 0 under the normalized key (and drops
                                 under the whole line); a code edit past character 140, inside a string, drops that line's caught
                                 mutants under the normalized key, each needing a twin, and finds one"""
import hashlib, io, json, os, sys, tokenize
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
import score as SC, linekey as LK, twins_v0p67 as T, fullkey_v0p68 as FK
T.COMMIT.update(v0p68="8d6f08f", v0p69=None)
HISTORY = FK.HISTORY + ["v0p69"]
def norm(rows, src):
    """the rows with code = the normalized line; a row's line_nsha, where it has one, must be that text's hash"""
    nl = LK.norm_lines(src); out = []
    for r in rows:
        t = nl.get(r["line"], "")
        if "line_nsha" in r: assert r["line_nsha"] == LK.nsha(t), f"line {r['line']}: line_nsha is not its normalized line's hash"
        out.append(dict(r, code=t))
    return out
def drops(xs, ys, xr, yr, key):
    fx, fy = key(xr, xs), key(yr, ys); d = T.twins(xs, ys, fx, fy); return d, SC.fixed(fx, fy)   # the v0+67 twin rule, as fullkey_v0p68
def pair(x, y, xs=None, ys=None, xr=None, yr=None):
    xs = xs or T.source(x); ys = ys or T.source(y); xr = xr if xr is not None else FK.rows_of(x); yr = yr if yr is not None else FK.rows_of(y)
    dw, fw = drops(xs, ys, xr, yr, FK.full); dn, fn = drops(xs, ys, xr, yr, norm)
    kn = {(d["line"], d["change"], d["o_index"]) for d in dn}; only_whole = [d for d in dw if (d["line"], d["change"], d["o_index"]) not in kn]
    return dict(dw=dw, dn=dn, fn=fn, fw=fw, only_whole=only_whole, lines=sorted({d["line"] for d in only_whole}))
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        src = T.source("v0p69"); rows = FK.rows_of("v0p68"); sl = src.split("\n"); nl = LK.norm_lines(src)
        bare = [{k: v for k, v in r.items() if k not in ("line_sha", "line_nsha")} for r in rows]   # the planted source's rows: same mutants, no stored hash
        caught = lambda L: sum(1 for r in rows if r["line"] == L and r["mark"] == "code" and r["outcome"] == "CAUGHT")
        # 1: a comment-only edit (a comment appended to a caught mutant's line that has none)
        L1 = next(r["line"] for r in rows if r["mark"] == "code" and r["outcome"] == "CAUGHT" and "#" not in sl[r["line"] - 1])
        s1 = sl[:]; s1[L1 - 1] += "   # planted comment"; p1 = pair("v0p68", "c", src, "\n".join(s1), rows, bare)
        on_n1 = [d for d in p1["dn"] if d["line"] == L1]; on_w1 = [d for d in p1["dw"] if d["line"] == L1]
        # 2: a code edit past character 140: a string token that runs past column 140, one character past 140 changed
        L2 = col = None
        for t in tokenize.generate_tokens(io.StringIO(src).readline):
            if t.type == tokenize.STRING and t.start[0] == t.end[0] and t.end[1] - 1 > 141 and caught(t.start[0]):
                ind = len(sl[t.start[0] - 1]) - len(sl[t.start[0] - 1].lstrip()); c = max(t.start[1] + 1, ind + 141)
                if c < t.end[1] - 1 and sl[t.start[0] - 1][c].isalpha(): L2, col = t.start[0], c; break
        s2 = sl[:]; ln = s2[L2 - 1]; s2[L2 - 1] = ln[:col] + ("Q" if ln[col] != "Q" else "R") + ln[col + 1:]
        p2 = pair("v0p68", "k", src, "\n".join(s2), rows, bare); on_n2 = [d for d in p2["dn"] if d["line"] == L2]
        ok1 = not on_n1 and len(on_w1) == caught(L1) > 0
        ok2 = len(on_n2) == caught(L2) > 0 and all(d["status"] == "caught" for d in on_n2) and sl[L2 - 1].strip()[:140] == s2[L2 - 1].strip()[:140]
        print(f"NORMKEY SELF-TEST (comment-only and code past 140): {'PASS' if ok1 and ok2 else 'FAIL'} · a comment added to line {L1}: normalized key dropped {len(on_n1)}, "
              f"whole line dropped {len(on_w1)} of its {caught(L1)} caught · line {L2}, a string's character {col - (len(sl[L2 - 1]) - len(sl[L2 - 1].lstrip())) + 1} of the stripped line changed: "
              f"the first 140 characters unchanged {sl[L2 - 1].strip()[:140] == s2[L2 - 1].strip()[:140]}, the normalized key dropped {len(on_n2)} of its {caught(L2)} caught, "
              f"each with a caught twin {sum(d['status'] == 'caught' for d in on_n2)}"); sys.exit(0 if ok1 and ok2 else 1)
    bad = 0; tot = 0
    for x, y in zip(HISTORY, HISTORY[1:]):
        p = pair(x, y); fn = p["fn"]; key = lambda d: (d["line"], d["change"], d["o_index"])
        named_w = {key(d) for d in p["dw"] if d["status"] != "caught"}; new_named = [d for d in p["dn"] if d["status"] != "caught" and key(d) not in named_w]   # named under whole lines already: read on record (v0+66/67)
        ok = not fn["lost"] and not new_named; bad += not ok; tot += len(p["only_whole"])
        print(f"NORMKEY {x} → {y}: normalized matched {fn['matched']} (whole line {p['fw']['matched']}) · lost {len(fn['lost'])} · caught mutants dropped: whole line {len(p['dw'])}, "
              f"normalized {len(p['dn'])}, named that the whole line did not name {len(new_named)}" + (f" · back in the fixed set {len(p['only_whole'])}, on line{'s' if len(p['lines']) > 1 else ''} {', '.join(map(str, p['lines']))}" if p["lines"] else ""))
    sh = FK.rows_of("v0p69"); run = [r for r in sh if r["outcome"] != "NOT VALID"]; hashed = sum("line_nsha" in r for r in run); norm(sh, T.source("v0p69"))
    print(f"NORMKEY v0+69: {'PASS' if bad == 0 and hashed == len(run) else 'FAIL'} · {len(HISTORY) - 1} rounds on normalized lines, each with lost 0 and no dropped caught mutant named that whole lines did not name: {bad == 0} · "
          f"caught mutants back in the fixed set (whole line dropped them, normalized does not) {tot} · v0+69's rows with line_nsha: {hashed} of {len(run)}, each equal to its normalized line's"); sys.exit(0 if bad == 0 and hashed == len(run) else 1)
