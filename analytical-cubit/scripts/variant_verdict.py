#!/usr/bin/env python3
"""v0+37: the variant-verdict rule for verdicts that MEASURE rounding (v0+21b S1, S2, S3). The 1% rule asks how far an operand moved;
for a quantity that is itself round-off, that is the wrong question. This asks instead, for every variant on record:
  (a) does the verdict keep its RECORDED result (S3 is recorded false: it must stay false), and
  (b) is its slack at least the original slack (distance to flipping, measured the same way)?
Cleared only if (a) and (b) hold for every variant (Lean L131/L132: then any later change toward the bar smaller than the original
slack keeps the variant on its side too). Variants: V1, V2 from records/kernel-variants-v0p36.json (this machine, AVX-512);
CI v0+36b: Zen 3 V2 == V0 and Zen 4 V2 == this machine's V2, digit for digit, so those add no new values.
  variant_verdict.py              print one line per verdict (gate line 4aq); exit 1 if the self-test inputs aren't caught
  variant_verdict.py --write      also write records/variant-verdict-v0p37.json
  variant_verdict.py --self-test  KB: held-but-slack-shrank is not cleared; flipped is not cleared; held-and-grew is"""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records")
def verdicts(op, bound):
    s1, others = op["S2"][0], op["S2"][1:]; m4, m16 = op["S3"]
    return {"S1": (s1 <= bound, abs(bound - s1)),
            "S2": (all(s1 / 10 <= o <= s1 * 10 for o in others), min(min(o - s1 / 10, s1 * 10 - o) for o in others) if all(s1 / 10 <= o <= s1 * 10 for o in others) else min(max(s1 / 10 - o, o - s1 * 10, 0) for o in others if not (s1 / 10 <= o <= s1 * 10))),
            "S3": (m16 >= 2 * m4, abs(m16 - 2 * m4))}
def rule(recorded, base, variants):
    out = {}
    for t, rec in recorded.items():
        r0, s0 = base[t]; rows = []
        for n, v in variants.items():
            r, s = v[t]; rows.append(dict(variant=n, result=r, slack=s, kept=(r == rec), grew=(s >= s0)))
        out[t] = dict(recorded=rec, slack0=s0, variants=rows, cleared=(r0 == rec) and all(x["kept"] and x["grew"] for x in rows))
    return out
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        rec = {"X": True}; base = {"X": (True, 1.0)}
        # v0+48: a counted list (an `and` chain flipped to `or` dropped checks silently), plus known inputs at the edges the real data never touches
        checks = [not rule(rec, base, {"v": {"X": (True, 0.9)}})["X"]["cleared"], not rule(rec, base, {"v": {"X": (False, 2.0)}})["X"]["cleared"],
                  rule(rec, base, {"v": {"X": (True, 1.0)}, "w": {"X": (True, 1.5)}})["X"]["cleared"],
                  not rule(rec, base, {"v": {"X": (True, 1.5)}, "w": {"X": (True, 0.5)}})["X"]["cleared"],
                  verdicts({"S2": [1.0, 20.0, 0.5], "S3": (1, 3)}, 2.0) == {"S1": (True, 1.0), "S2": (False, 10.0), "S3": (True, 1)},   # v0+47: one value out of band
                  verdicts({"S2": [1.0, 10.0], "S3": (1, 2)}, 0.5)["S2"] == (True, 0.0),                # v0+48: the top edge is inside, slack 0 (one edge per case)
                  verdicts({"S2": [1.0, 0.1], "S3": (1, 2)}, 0.5)["S2"] == (True, 0.0),                 # the bottom edge is inside, slack 0
                  verdicts({"S2": [1.0, 10.5], "S3": (1, 2)}, 0.5)["S2"] == (False, 10.5 - 1.0 * 10),   # just above the top edge: out, by 0.5
                  verdicts({"S2": [1.0, 0.095], "S3": (1, 2)}, 0.5)["S2"] == (False, 1.0 / 10 - 0.095), # just below the bottom edge: out, by 0.005
                  verdicts({"S2": [1.0, 10.5, 9.5], "S3": (1, 2)}, 0.5)["S2"] == (False, 10.5 - 1.0 * 10),   # an in-band 9.5 beside an out one must not count (filter edge)
                  verdicts({"S2": [1.0, 0.095, 0.105], "S3": (1, 2)}, 0.5)["S2"] == (False, 1.0 / 10 - 0.095),  # an in-band 0.105 beside an out one must not count
                  verdicts({"S2": [1.0, 2.0, 5.0], "S3": (1, 2)}, 0.5)["S2"] == (True, min(2.0 - 1.0 / 10, 1.0 * 10 - 2.0, 5.0 - 1.0 / 10, 1.0 * 10 - 5.0)),   # s1 itself is not an "other"
                  verdicts({"S2": [1.0, 2.0], "S3": (1, 2)}, 0.5)["S3"] == (True, 0),                       # S3 at its boundary: 2 ≥ 2·1
                  verdicts({"S2": [1.0, 2.0], "S3": (1, 1.5)}, 0.5)["S3"] == (False, 0.5),                  # just under it
                  verdicts({"S2": [1.0, 2.0], "S3": (2, 3)}, 0.5)["S3"] == (False, 1)]                      # 3 < 2·2
        ok = all(checks)
        print("VARIANT VERDICT SELF-TEST (slack shrank, flipped, one bad variant of two: not cleared; held and grew: cleared; one value out of band; band edges; S3 boundary):", ("PASS" if ok else "FAIL") + f" · {sum(checks)} of {len(checks)} checks"); sys.exit(0 if ok else 1)
    R = json.load(open(os.path.join(REC, "results-v0p21b.json"))); bound = R["bound"]["-16000"]
    K = json.load(open(os.path.join(REC, "kernel-variants-v0p36.json")))["values"]
    recorded = {t: bool(R[t]) for t in ("S1", "S2", "S3")}
    base = verdicts(K["V0"], bound); out = rule(recorded, base, {n: verdicts(K[n], bound) for n in ("V1", "V2")})
    for t, o in out.items():
        print(f"VARIANT VERDICT {t}: recorded {o['recorded']} · slack {o['slack0']:.3e} · " + " · ".join(f"{x['variant']} {'kept' if x['kept'] else 'FLIPPED'} slack {x['slack']:.3e} ({'grew' if x['grew'] else 'SHRANK'})" for x in o["variants"]) + f" → {'cleared' if o['cleared'] else 'NOT cleared'}")
    if "--write" in a: json.dump(out, open(os.path.join(REC, "variant-verdict-v0p37.json"), "w"), indent=1)
