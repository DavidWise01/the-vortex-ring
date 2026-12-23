# 139 · the subnormal guess

**WHAT IT WAS.** My v0+74 guess for why 4d spends 1.65× to 2.21× more CPU on AMD runners than here, while the stepper it calls spends 1.09× to 1.87×: subnormal floats (values below 2.2e-308, which some CPUs handle slowly), driven by the ramp's offset of −4000.

**KILLED BY.** v0+75's count, two ways: numpy's error handler counting every operation whose result underflowed, and a census of every array 4d's script holds. 0 and 0, in three runs here and on both CI jobs (an EPYC 9V74 and a Xeon 8573C). The counter is not blind: a planted array of 1000 values of 1e-310 is counted as 1000, a planted underflow is counted, and 1000 values of 1e-300 are counted as 0, on every machine.

**CAUSE.** I named a mechanism before looking at where the time goes. The profile, which looked, puts 4d's extra CPU in `np.trapezoid`: about 36,000 passes over 200001-point arrays inside `implied_offset`. Large-array work, which the stepper yardstick never does.

**REPLACED BY.** The profile (gate line 4cv), which prints each function's CPU on every machine, unpinned.

**WHY IT'S KEPT.** The count stays in 4cv. LAPACK's `eigh` reports to neither counter, so subnormals inside it are still unseen; the tombstone says so rather than letting "0" read wider than it is.
