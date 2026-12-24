#!/usr/bin/env python3
"""v0+81 · wrapper for gate line 4di: allocate one numpy array of S bytes, write it, free it, then run a script unchanged.
  heap_pre_v0p81.py S SCRIPT     (S in bytes; SCRIPT runs as __main__ with sys.argv = [SCRIPT])"""
import runpy, sys
import numpy as np
S, script = int(sys.argv[1]), sys.argv[2]
a = np.ones(S // 8); del a                      # a fresh mapping of about S bytes on glibc's defaults, written, then freed
sys.argv = [script]; runpy.run_path(script, run_name="__main__")
