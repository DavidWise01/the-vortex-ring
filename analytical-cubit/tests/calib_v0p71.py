#!/usr/bin/env python3
"""v0+71: a fixed workload, the whole job of gate line 4cm, so its time on any machine is that machine's scale: ten Python starts and
a pure-Python loop of three million squares. It prints no time (the gate pins its words); the time is read from the log's timestamps."""
import subprocess, sys
for _ in range(10): subprocess.run([sys.executable, "-c", "pass"], check=True)
t = sum(i * i for i in range(3_000_000))
print(f"CALIB v0+71: the fixed workload ran: ten Python starts and a loop of three million squares, sum {t}")
