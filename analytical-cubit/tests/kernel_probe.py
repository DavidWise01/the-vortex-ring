"""v0+21 Rec 2: P at a few folds, under a forced CPU kernel (OPENBLAS_CORETYPE set by the caller). Prints JSON {eoff: {f: P}}."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
V17 = open(os.path.join(HERE, "run_calls_v17.py")).read()
exec(V17[:V17.index("\nok = True; res = {}")])
use_shape("soft"); out = {}
for E in (-4000.0, -16000.0):
    P, _ = make(E, 6); out[str(int(E))] = {str(f): P(f) for f in (12.0, 20.0, 25.75, 26.0)}
print(json.dumps(out))
