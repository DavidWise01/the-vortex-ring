"""v0+72: put on PYTHONPATH with KIND72_OUT set, every Python process writes one line as it exits: its exit time, whether numpy and
scipy are loaded, its script, and (v0+73) whether sim/dot5.py, the simulator stepper, is loaded. Used once, in this turn's first full gate, to label each gate line python or numeric. Silent
otherwise: nothing on stdout or stderr, and nothing at all without KIND72_OUT.
v0+74 appends, after the five fields: when the process was exec'd (from /proc/self/stat), when this hook loaded, its own CPU (user + system),
its waited children's CPU, the bytes it read and wrote (/proc/self/io; -1 where unreadable), its pid and its parent's pid.
v0+78 appends its minor and major page faults (ru_minflt, ru_majflt)."""
import atexit, os, sys, time
_out = os.environ.get("KIND72_OUT")
if _out:
    _hook = time.time()
    def _exec_start():
        try:
            st = open("/proc/self/stat").read().rsplit(")", 1)[1].split()
            up = float(open("/proc/uptime").read().split()[0])   # 10 ms resolution; /proc/stat's btime is whole seconds
            return _hook - up + int(st[19]) / os.sysconf("SC_CLK_TCK")
        except Exception: return -1.0
    _ex = _exec_start()
    def _io():
        try:
            d = dict(l.split(":") for l in open("/proc/self/io")); return int(d["read_bytes"]), int(d["write_bytes"])
        except Exception: return -1, -1
    def _flt():
        try:
            import resource; r = resource.getrusage(resource.RUSAGE_SELF); return f"{r.ru_minflt} {r.ru_majflt}"
        except Exception: return "-1 -1"
    def _w():
        try:
            with open(_out, "a") as f: f.write(f"{time.time():.6f} {int('numpy' in sys.modules)} {int('scipy' in sys.modules)} {(sys.argv[0] or '-').replace(' ', '_')} {int('dot5' in sys.modules)} {_ex:.3f} {_hook:.6f} {sum(os.times()[:2]):.3f} {sum(os.times()[2:4]):.3f} {' '.join(map(str, _io()))} {os.getpid()} {os.getppid()} {_flt()}\n")   # v0+73: and whether the simulator's stepper was loaded
        except Exception: pass
    atexit.register(_w)
