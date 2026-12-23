#!/usr/bin/env python3
"""v0+76: the long-list yardstick, gate line 4cx's whole job. v0+75's profile put 4d's extra CPU on the runners in np.trapezoid over
200,001 points, called about 36,000 times from implied_offset's F: large-array work, which no other yardstick does. This makes that
same call 4800 times on a fixed array. It prints no measured number, only whether the result matches its closed form,
∫₀¹ cos 3s ds = sin 3 / 3, within 1e-9."""
import math
import numpy as np
N, M = 4800, 200001
ss = np.linspace(0.0, 1.0, M); JJ = np.cos(3.0 * ss)
tot = 0.0
for _ in range(N): tot += np.trapezoid(JJ, ss)
print(f"CALIB LONGLIST v0+76: {N} trapezoids over {M} points, the same call 4d's F makes, the mean within 1e-9 of sin 3 / 3: {abs(tot / N - math.sin(3.0) / 3.0) < 1e-9}")
