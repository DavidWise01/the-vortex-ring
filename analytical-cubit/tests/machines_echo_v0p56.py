#!/usr/bin/env python3
"""v0+56b known-bad for machines.classify: run 50643347769's gate failed before the CLEAN step, and its log's only "CLEAN: FAIL" sat
inside score.py's self-test line, echoed by the gate. That was read as a machine disagreement. A quoted CLEAN line must not count;
a real one, at the start of its line (bare or after a CI timestamp), must."""
import os, sys
import re
SRC = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "machines.py")).read()
ns = {"re": re}; exec(SRC[SRC.index("def classify(log):"):SRC.index("def check(d):")], ns); classify = ns["classify"]   # the function alone: importing machines.py runs its harvest
FP = "FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\n"
echo = classify(FP + "2026-12-20T15:32:38.8Z    SCORE SELF-TEST (…): PASS · CLEAN: FAIL twice: FAIL vs CACHE\n2026-12-20T15:42:24.6Z GATE: FAIL\n")
real = classify(FP + "2026-12-20T15:42:30.1Z CLEAN: FAIL, the gate changed tracked records:\n   analytical-cubit/records/r.json: changed (value)\n##[error]x")
bare = classify(FP + "CLEAN: FAIL, the gate changed tracked records:\n   analytical-cubit/records/r.json: changed (value)\n")
ok = echo["clean"] is None and real["clean"] == "FAIL" and bare["clean"] == "FAIL"
print(f"MACHINES ECHO SELF-TEST (a quoted clean-step failure line is not the clean step; a real one is, after a timestamp or bare): {'PASS' if ok else 'FAIL'} · read as: quoted {str(echo['clean']).lower()}, timestamped {str(real['clean']).lower()}, bare {str(bare['clean']).lower()}")
sys.exit(0 if ok else 1)
