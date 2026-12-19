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
        ok = (not rule(rec, base, {"v": {"X": (True, 0.9)}})["X"]["cleared"]) and (not rule(rec, base, {"v": {"X": (False, 2.0)}})["X"]["cleared"]) \
             and rule(rec, base, {"v": {"X": (True, 1.0)}, "w": {"X": (True, 1.5)}})["X"]["cleared"] \
             and not rule(rec, base, {"v": {"X": (True, 1.5)}, "w": {"X": (True, 0.5)}})["X"]["cleared"] \
             and verdicts({"S2": [1.0, 20.0, 0.5], "S3": (1, 3)}, 2.0) == {"S1": (True, 1.0), "S2": (False, 10.0), "S3": (True, 1)}   # v0+47 KB: one value out of band (20) and one in (0.5); the real data never leaves the band
        print("VARIANT VERDICT SELF-TEST (slack shrank, flipped, one bad variant of two: not cleared; held and grew: cleared; one value out of band):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    R = json.load(open(os.path.join(REC, "results-v0p21b.json"))); bound = R["bound"]["-16000"]
    K = json.load(open(os.path.join(REC, "kernel-variants-v0p36.json")))["values"]
    recorded = {t: bool(R[t]) for t in ("S1", "S2", "S3")}
    base = verdicts(K["V0"], bound); out = rule(recorded, base, {n: verdicts(K[n], bound) for n in ("V1", "V2")})
    for t, o in out.items():
        print(f"VARIANT VERDICT {t}: recorded {o['recorded']} · slack {o['slack0']:.3e} · " + " · ".join(f"{x['variant']} {'kept' if x['kept'] else 'FLIPPED'} slack {x['slack']:.3e} ({'grew' if x['grew'] else 'SHRANK'})" for x in o["variants"]) + f" → {'cleared' if o['cleared'] else 'NOT cleared'}")
    if "--write" in a: json.dump(out, open(os.path.join(REC, "variant-verdict-v0p37.json"), "w"), indent=1)
