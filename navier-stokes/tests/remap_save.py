"""v0+23: move a snapshot onto a finer gentle grid (sloped, total-keeping remap) and SAVE it, so any runner can continue.
Usage: python3 remap_save.py SNAP.npz NOLD NNEW OUT.npz"""
import numpy as np, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
pm = {'__file__': os.path.join(HERE, 'peak_meter.py'), '__name__': 'l6'}; _sv = sys.argv; sys.argv = ['x']
_s = open(pm['__file__']).read(); exec(_s[:_s.rindex("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], pm); sys.argv = _sv
f, ip = pm['f'], pm['w']['g']['g']
snap, No, Nn, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
lib = f['g']['build'](); co = f['focused'](No, lib); cn = f['focused'](Nn, lib); z = np.load(snap)
G, E = ip['regrid'](co, cn, z['G'], z['E'], mode='plm'); np.savez(out, G=G, E=E, t=float(z['t']), N=Nn)
w0 = pm['peak_read'](co, z['E']); w1 = pm['peak_read'](cn, E)
print(f"remap {No} -> {Nn} at t={float(z['t']):.4f}: total {co.total(z['G']):.12f} -> {cn.total(G):.12f}; peak width {w0[0]:.6f} -> {w1[0]:.6f}; "
      f"depth {w0[1]:.2f} -> {w1[1]:.2f}; energy {co.energy(z['G'], z['E']):.9f} -> {cn.energy(G, E):.9f}", flush=True)
