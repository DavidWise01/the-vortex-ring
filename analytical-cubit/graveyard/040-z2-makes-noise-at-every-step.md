# 040 · "No verdict line flips at 16× or 32× in the covered scorers" (v0+28 call K5)
WHAT IT WAS: The call that every printed verdict in the 20 covered scorers keeps its answer when the step is 16× and 32× finer.
KILLED BY: the precision probe's own known-bad, Z2. It must show both amplitude spreads above 1e-3 when the anchor moves 1e-6. At 1× and 8× it did (3.3e-3 / 6.2e-3, 4.2e-3 / 3.1e-3). At 16×: 1.4e-3 / 8.7e-4. At 32×: 9.3e-4 / 3.0e-3.
CAUSE: The known-bad's noise was calibrated at one step size and sits only 1–6× above its own bar. A finer step smooths the scan, and the noise it must make shrinks under the bar.
REPLACED BY: nothing yet. Recommendation: a known-bad with a bigger shift (1e-5), or a bar set from the 32× spread, checked at every step size.
WHY IT'S KEPT: A known-bad that goes quiet under a finer step tells you nothing at that step. Here, refining the step turned the alarm off.
