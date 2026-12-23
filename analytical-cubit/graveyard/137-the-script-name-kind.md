# 137 · the script-name kind

**WHAT IT WAS.** My call (H1) that the simulator gate lines are exactly the lines that run a run_calls script or five_level: a kind read from file names.

**KILLED BY.** The exit hook asked every Python process in the hooked gate whether it had loaded sim/dot5.py. Four lines disagree with the names: 4w (precision_probe.py) and 4ap (kernel_probe.py, kernel_variants.py) load the stepper without a run_calls name; 4ad runs five_level through a launcher whose argv reads "x"; and gate line 4 runs run_calls.py, the v0 simulator, which never loads dot5.

**CAUSE.** A name says where code starts, not what it loads. The stepper is a module, and other scripts import it.

**REPLACED BY.** The kind from the hook: simulator if any process in the line loaded dot5. 33 lines, 4cr among them.

**WHY IT'S KEPT.** The gate's KINDS line still prints both lists against the name rule, so a script renamed or a new caller of dot5 shows up as a difference, not as a silent relabel.
