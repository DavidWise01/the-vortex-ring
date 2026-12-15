# c-for-speed  (v0+31 recommendation, measured v0+33)
WHAT IT WAS   The plan: port the solver to C for about a 3× speed-up before the next long run.
KILLED BY     C2: C 102.5 s vs Node 156.5 s at N = 192 (1.53×); 1.81× at N = 96; -Ofast changes little.
CAUSE         The time goes to the over-relaxed stream-function sweeps. They are serial and memory-bound, and V8's JIT already runs
              them near native speed.
REPLACED BY   The C port stays: it is exact (gate 35) and somewhat faster, and it's a base for the real fix, a multigrid solve.
WHY IT'S KEPT "Rewrite it in C" is the reflex. The measurement says the algorithm is the bottleneck, not the language.
