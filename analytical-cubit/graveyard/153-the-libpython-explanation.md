# 153 · the libpython explanation

**WHAT IT WAS.** My reading at the end of v0+84, turned into calls H1 and H5 of v0+85: numpy reuses a scratch array under a Python whose binary has the interpreter built in, and can't under one that loads libpython as a shared library, so the runners' setup-python Python makes three fresh arrays per expression and this sandbox's one.

**KILLED BY.** Gate line 4dq here, before the gate (records/interp-local-v0p85.json): Ubuntu's own /usr/bin/python3, 3.13.18, with `ldd` listing **no** libpython and the same numpy 2.5.3 as /usr/local/bin/python3, makes **3.030** fresh arrays per expression with the operator form. /usr/local/bin/python3 makes 1.012 and uv's standalone CPython 3.13.14 makes 1.020; neither loads libpython either. Three Pythons, none with libpython, and one of them doesn't elide.

**CAUSE.** I picked the one difference I could see between here and the runners (ldd's libpython line) and called it the cause. I didn't try a second Python here before calling it. /usr/bin/python3 was on this machine with numpy the whole time.

**REPLACED BY.** The row: path, version, ldd, numpy, both counts, side by side for every Python, here and on both jobs (4dq and the new CI step). What separates the eliding Pythons from the others is still unmeasured. The two that elide are both python-build-standalone builds (their CONFIG_ARGS carry `--with-openssl=/tools/deps`); Ubuntu's is built differently.

**WHY IT'S KEPT.** The v0+85 calls already doubted it in their flags (a check that compares "same library as the interpreter's own functions" would pass a shared build too), and the doubt went into the calls rather than into a test run first. The test was one extra `--python` argument.

**v0+85b · appended after CI (the tombstone above is unchanged).** On the runners the pattern held both times: setup-python's Python, which loads libpython3.13.so.1.0, made 3.026; the runner's Ubuntu 3.12.3, which loads none, made 0.988 and 1.000. And a swap here ruled the numpy copy out: Ubuntu's 3.13 makes three with either of this machine's two numpy copies, whose multiarray binaries are identical. So what died is "no libpython means numpy can reuse". Loading libpython has stopped elision every time it has been tried (2 of 2 rows, one Python on two machines), and Ubuntu's 3.13 here stops it without libpython. The cause is something about the interpreter build that libpython often comes with, and it is still unmeasured.
