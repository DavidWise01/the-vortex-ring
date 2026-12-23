"""v0+72: put on PYTHONPATH with KIND72_OUT set, every Python process writes one line as it exits: its exit time, whether numpy and
scipy are loaded, its script, and (v0+73) whether sim/dot5.py, the simulator stepper, is loaded. Used once, in this turn's first full gate, to label each gate line python or numeric. Silent
otherwise: nothing on stdout or stderr, and nothing at all without KIND72_OUT."""
import atexit, os, sys, time
_out = os.environ.get("KIND72_OUT")
if _out:
    def _w():
        try:
            with open(_out, "a") as f: f.write(f"{time.time():.6f} {int('numpy' in sys.modules)} {int('scipy' in sys.modules)} {(sys.argv[0] or '-').replace(' ', '_')} {int('dot5' in sys.modules)}\n")   # v0+73: and whether the simulator's stepper was loaded
        except Exception: pass
    atexit.register(_w)
