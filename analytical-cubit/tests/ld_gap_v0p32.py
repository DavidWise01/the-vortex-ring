"""v0+32: double vs long double, verdict by verdict. For each numeric verdict, gap(R) = largest |double − long double| over its operands
at CUBIT_REFINE R (records from tests/margins.py; long double via CUBIT_LD=1 in sim/dot5.py). A verdict's gap GROWS WITH N if
gap(32)/gap(16) ≥ 1.5 and gap(32) > 1e-13 (well above the last digit of a number near 1).
  ld_gap_v0p32.py D16 D32 L16 L32 OUT.json scorer...   (D = double records, L = long-double records)
  ld_gap_v0p32.py --self-test   a growing synthetic gap must be flagged; a constant one and a tiny one must not"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from margins import classify
FLOOR, GROW, STAKE = 1e-13, 1.5, 0.1   # v0+33: stake = gap(32) / long-double step move(16→32); matters if grows and stake > 0.1
def grows(g16, g32): return g32 > FLOOR and g16 > 0 and g32 / g16 >= GROW
def matters(g16, g32, move): return grows(g16, g32) and move > 0 and g32 / move > STAKE
def gaps(D16, D32, L16, L32, s):
    J = lambda d: json.load(open(os.path.join(d, s + ".json"))); D = {16: J(D16), 32: J(D32)}; L = {16: J(L16), 32: J(L32)}; out = []
    for tag, c in D[16].items():
        if classify(c) != "numeric" or any(tag not in X[R] or len(X[R][tag]) != len(c) for X in (D, L) for R in (16, 32)): continue
        g = {R: max(max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in zip(D[R][tag], L[R][tag]) if x["numeric"]) for R in (16, 32)}
        res = lambda X, R: [x["result"] for x in X[R][tag]]
        mv = max(max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in zip(L[16][tag], L[32][tag]) if x["numeric"])
        out.append(dict(scorer=s, tag=tag, gap16=g[16], gap32=g[32], ratio=(g[32] / g[16] if g[16] else None), grows=grows(g[16], g[32]),
                        step_move=mv, stake=(g[32] / mv if mv else None), matters=matters(g[16], g[32], mv),
                        operand=max(abs(x["a"]) for x in D[32][tag] if x["numeric"]), flips=any(res(D, R) != res(L, R) for R in (16, 32))))
    return out
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        ok = grows(1e-10, 2e-10) and not grows(1e-10, 1e-10) and not grows(1e-15, 2e-15) and not grows(0.0, 1e-10)
        ok = ok and not matters(1e-10, 2e-10, 4e-9) and matters(1e-10, 2e-10, 4e-10)   # v0+33 M2: stake 0.05 not flagged, 0.5 flagged
        print("LD GAP SELF-TEST (growing flagged; constant, tiny and from-zero not; stake 0.05 not, 0.5 yes):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    D16, D32, L16, L32, OUT = sys.argv[1:6]; rows = [r for s in sys.argv[6:] for r in gaps(D16, D32, L16, L32, s)]
    json.dump(rows, open(OUT, "w"), indent=1)
    for r in rows:
        ratio = "—" if r["ratio"] is None else f"{r['ratio']:.2f}"
        print(f"   {r['scorer']:13s} {r['tag']:12s} gap16 {r['gap16']:.2e}  gap32 {r['gap32']:.2e}  ratio {ratio}  operand {r['operand']:.2e}{'  GROWS' if r['grows'] else ''}{'  stake %.2g' % r['stake'] if r['grows'] and r['stake'] is not None else ''}{'  MATTERS' if r['matters'] else ''}{'  FLIP' if r['flips'] else ''}")
    print(f"LD GAP: {len(rows)} numeric verdicts · {sum(r['grows'] for r in rows)} grow with N · {sum(r['matters'] for r in rows)} matter (stake > {STAKE}) · {sum(r['flips'] for r in rows)} sub-comparisons differ")
