#!/usr/bin/env python3
"""v0+73: the simulator yardstick, gate line 4cr's whole job. The nine gate lines that ran about 2.4x slower on an EPYC 7763 all step
the state through sim/dot5.py: many 5x5 steps inside a Python loop. This runs that stepper on a fixed linear ramp for a fixed number of
steps. It prints no number from the physics, only whether the state's norm stayed within 1e-6 of 1."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim"))
import dot5 as d
N, T = 250000, 60.0
eps = lambda s: -40.0 + 40.0 * s / T
psi = d.run([(eps, T, 1.0, 0.01)], d.adiabatic_singlet(-40.0, 1.0), T / N)
print(f"CALIB SIMULATOR v0+73: {N} steps of the 5x5 stepper on a fixed ramp, the norm within 1e-6 of 1: {abs(np.vdot(psi, psi).real - 1) < 1e-6}")
