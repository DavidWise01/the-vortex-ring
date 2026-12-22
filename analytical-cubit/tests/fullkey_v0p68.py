#!/usr/bin/env python3
"""v0+68: the records keyed on the whole line (calls H1–H3). The mutation record keeps a line's first 140 characters as its "code", and
the fixed set and the twin search key on it, so a line edited only past character 140 looked unchanged. Here every row's text is its
line's whole stripped text from that round's source (from git, by line number). From v0+68 on, each row also carries line_sha, the
SHA-256 of that text, checked against the source. Then the fixed set and the twin search run as before, on whole lines.
  fullkey_v0p68.py               every round since v0+56, whole lines against 140 characters; and v0+67 → v0+68 (gate line 4cj)
  fullkey_v0p68.py --self-test   known-bad: a planted edit past character 140 on one line of v0+67's source is unchanged under the
                                 140-character key and changed under the whole line; each of its caught mutants then needs a twin"""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
import score as SC, twins_v0p67 as T
T.COMMIT.update(v0p67="34a2a25", v0p68=None)
HISTORY = T.HISTORY + ["v0p68"]
def rows_of(tag): return json.load(open(os.path.join(AC, "records", f"mutants-{tag}-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
def full(rows, src):
    """the rows with code = the whole stripped line; a row's line_sha, where it has one, must be that line's hash"""
    sl = src.split("\n"); out = []
    for r in rows:
        line = sl[r["line"] - 1].strip()
        if "line_sha" in r: assert r["line_sha"] == hashlib.sha256(line.encode()).hexdigest(), f"line {r['line']}: line_sha is not its line's hash"
        out.append(dict(r, code=line))
    return out
def pair(x, y, xs=None, ys=None, xr=None, yr=None):
    xs = xs or T.source(x); ys = ys or T.source(y); xr = xr if xr is not None else rows_of(x); yr = yr if yr is not None else rows_of(y)
    fx, fy = full(xr, xs), full(yr, ys)
    short = {(d["line"], d["change"], d["o_index"]) for d in SC.dropped(xr, yr)}
    tw = T.twins(xs, ys, fx, fy); extra = [t for t in tw if (t["line"], t["change"], t["o_index"]) not in short]   # dropped only under whole lines
    f = SC.fixed(fx, fy)
    return dict(f=f, tw=tw, extra=extra, past140=sorted({t["line"] for t in extra}))
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        src = T.source("v0p67"); rows = rows_of("v0p67"); sl = src.split("\n")
        L = next(r["line"] for r in rows if r["mark"] == "code" and r["outcome"] == "CAUGHT" and len(sl[r["line"] - 1].strip()) > 200)
        s2 = sl[:]; s2[L - 1] = s2[L - 1] + " (planted)"; src2 = "\n".join(s2)   # past character 140: the comment's tail
        short = [d for d in SC.dropped(rows, rows) if d["line"] == L]           # the 140-character key: the same rows, so nothing dropped
        p = pair("v0p67", "planted", src, src2, rows, rows)
        on = [t for t in p["tw"] if t["line"] == L]; caught_on = sum(1 for r in rows if r["line"] == L and r["mark"] == "code" and r["outcome"] == "CAUGHT")
        ok = not short and len(on) == caught_on > 0 and all(t["status"] == "caught" and not t["moved"] for t in on)
        print(f"FULLKEY SELF-TEST (a planted edit past character 140): {'PASS' if ok else 'FAIL'} · line {L}: under the 140-character key dropped {len(short)} · under the whole line "
              f"dropped {len(on)} of its {caught_on} caught mutants, each needing a twin · twins found caught on the same line {sum(t['status'] == 'caught' for t in on)}"); sys.exit(0 if ok else 1)
    bad = 0
    for x, y in zip(HISTORY, HISTORY[1:]):
        p = pair(x, y); f = p["f"]; e = p["extra"]
        ok = not f["lost"] and all(t["status"] == "caught" for t in e); bad += not ok
        print(f"FULLKEY {x} → {y}: whole-line matched {f['matched']} · lost {len(f['lost'])} · lines edited only past character 140: {len(p['past140'])}"
              + (f" ({', '.join(map(str, p['past140']))}), their caught mutants dropped {len(e)}, with a caught twin {sum(t['status'] == 'caught' for t in e)}" if e else ""))
    sh = rows_of("v0p68"); hashed = sum("line_sha" in r for r in sh if r["outcome"] not in ("NOT VALID",))
    full(sh, T.source("v0p68"))   # every line_sha checked
    print(f"FULLKEY v0+68: {'PASS' if bad == 0 else 'FAIL'} · {len(HISTORY) - 1} rounds on whole lines, each with lost 0 and every newly dropped caught mutant twinned: {bad == 0} · "
          f"v0+68's rows with a line hash: {hashed} of {sum(r['outcome'] != 'NOT VALID' for r in sh)}, each equal to its line's"); sys.exit(0 if bad == 0 else 1)
