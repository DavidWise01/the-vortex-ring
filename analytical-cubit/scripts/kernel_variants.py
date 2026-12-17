#!/usr/bin/env python3
"""v0+36: a real second way for v0+21b's S2 and S3. Reruns v0+21b's kernel probes (same forced kernels, same child env recipe as
tests/run_calls_v21b.py) under three PARENT environments, and compares S2/S3's operands with kernel_spreads.compare (< 1% of bar):
  V0  the gate's env (OPENBLAS_CORETYPE=Haswell, NPY_ENABLE_CPU_FEATURES=X86_V3)
  V1  V0 without OPENBLAS_CORETYPE   (rec 1 as asked; run_calls_v21b pops it per child, so this must be a no-op)
  V2  V0 without NPY_ENABLE_CPU_FEATURES (numpy's own SIMD dispatch, e.g. AVX-512: the pin that DOES reach the children)
  kernel_variants.py              print one line per variant (gate line 4ap); exit 1 only if V1 is not bit-identical to V0
  kernel_variants.py --write      also write records/kernel-variants-v0p36.json
  kernel_variants.py --self-test  a planted 2% change must not clear; a bit-identical rerun must"""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from kernel_spreads import operands, compare, cpu, BAR
CORES = ["Haswell", "Sandybridge", "Prescott"]   # the same three as run_calls_v21b
def probe(base, core):
    env = dict(base, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"); env.pop("OPENBLAS_CORETYPE", None); env["OPENBLAS_CORETYPE"] = core
    return json.loads(subprocess.run([sys.executable, os.path.join(ROOT, "tests", "kernel_probe.py")], env=env, capture_output=True, text=True, check=True).stdout)
def spreads(base):
    runs = {c: probe(base, c) for c in CORES}
    return {E: {f: float(np.ptp([runs[c][E][f] for c in CORES])) for f in runs[CORES[0]][E]} for E in runs[CORES[0]]}
def variants():
    v0 = dict(os.environ, OPENBLAS_CORETYPE="Haswell", NPY_ENABLE_CPU_FEATURES="X86_V3")
    v1 = {k: v for k, v in v0.items() if k != "OPENBLAS_CORETYPE"}; v2 = {k: v for k, v in v0.items() if k != "NPY_ENABLE_CPU_FEATURES"}
    return {n: operands(spreads(e)) for n, e in (("V0", v0), ("V1", v1), ("V2", v2))}
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        x = {"S2": [1e-15, 2e-14], "S3": [1e-13, 2e-13]}; y = {"S2": [1e-15, 2e-14 + 0.02 * BAR["S2"]], "S3": [1e-13, 2e-13]}
        ok = compare(x, dict(x))["S2"]["cleared"] and not compare(x, y)["S2"]["cleared"]
        print("KERNEL VARIANTS SELF-TEST (planted 2% not cleared, identical cleared):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    V = variants(); out = {"cpu": cpu(), "values": V}
    for n in ("V1", "V2"):
        c = compare(V["V0"], V[n]); same = V[n] == V["V0"]; out[n] = dict(c, identical=same)
        print(f"KERNEL VARIANT {n} cpu={cpu()} identical={same} " + " ".join(f"{t}: change {c[t]['change']:.2e} vs 1% of bar {0.01*BAR[t]:.1e} {'cleared' if c[t]['cleared'] else 'NOT cleared'}" for t in ("S2", "S3")))
    print(f"KERNEL VARIANT V2 values S2={json.dumps(V['V2']['S2'])} S3={json.dumps(V['V2']['S3'])}")
    if "--write" in a: json.dump(out, open(os.path.join(ROOT, "records", "kernel-variants-v0p36.json"), "w"), indent=1)
    sys.exit(0 if out["V1"]["identical"] else 1)
