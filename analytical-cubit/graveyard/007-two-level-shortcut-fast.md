# 007 · "the 2-level shortcut tracks five-level to < 5e-3" on fast ramps  (died 2026-12-15, v0+3)
WHAT IT WAS   the premise of R6's first scoring: the dressed 2-level model stands in for the five-level one.
KILLED BY     the instrument check in run_calls_v3b.py: 3.7e-2 apart on the T = 4 landing ramp.
CAUSE         a fast ramp turns the dressed basis quickly; the (0,2) admixture rides along and shifts the phase.
              On the slow arctan ramp the shortcut held to 4.8e-3; on the fast one it does not.
REPLACED BY   R6 rescored directly in five levels (0.907).
WHY IT'S KEPT a shortcut validated on one ramp is not validated on another.
