# 154 · the one-flag explanation

**WHAT IT WAS.** v0+86's call F1, my next move after tombstone 153: if libpython alone isn't why numpy reuses its scratch array under some Pythons, one of the build flags each Python records (CONFIG_ARGS, CFLAGS) is, and comparing five Pythons would show it as the one flag whose value splits them.

**KILLED BY.** tests/flags_v0p86.py over all five (records/flags-local-v0p86.json, records/flags-ci-v0p86.json): 0 flags separate the three that reuse (/usr/local 3.13.18, uv's standalone 3.13.14, the runners' Ubuntu 3.12.3) from the two that don't (Ubuntu's 3.13.18 here, setup-python's 3.13.18). Over the three Pythons here alone, 27 did. Adding the runners' two took every one of them out. 21 are right for four of five; 19 of those fail on Ubuntu 3.12, which reuses with Debian's flags.

**CAUSE.** Recorded flags are a thin record of a build. setup-python's lists 10. The compiler's defaults, the linker's choices and the Python version itself (3.12 against 3.13) aren't flags, and a comparison over what sysconfig happens to record can't see them. Five Pythons from three build families also differ in too many things at once for any one difference to stand out.

**REPLACED BY.** A built comparison instead of a read one: build the same CPython source twice here, identical except for one choice, and count. That changes one thing and holds everything else, which no set of found Pythons can do.

**WHY IT'S KEPT.** The 27-to-0 drop is a worked example of why a separation over three found samples means little. The calls warned about it before the run; the warning was right, and the call was made anyway because the recommendation it came from (mine, from v0+85) asked for exactly this test.
