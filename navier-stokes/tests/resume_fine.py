"""v0+16: resume a FINER gentle grid from a coarser grid's snapshot (sloped, total-keeping remap), log width + length.
Usage: python3 resume_fine.py SNAP.npz NOLD NNEW T TAG"""
import numpy as np, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
w = {'__file__': os.path.join(HERE, 'sheet_fwhm.py'), '__name__': 'lib3'}; _sv = sys.argv; sys.argv = ['x']
_s = open(w['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], w); sys.argv = _sv
f, g2, ip = w['f'], w['g'], w['g']['g']
snap, No, Nn, T, tag = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
lib = f['g']['build'](); co = f['focused'](No, lib); cn = f['focused'](Nn, lib); z = np.load(snap); t = float(z['t'])
G, E = ip['regrid'](co, cn, z['G'], z['E'], mode='plm')
print(f"resume N={No} -> {Nn} at t={t:.3f} (plm remap): total {co.total(z['G']):.12f} -> {cn.total(G):.12f}; "
      f"width {w['fwhm'](co, z['E'])[0]:.6f} -> {w['fwhm'](cn, E)[0]:.6f}; energy {co.energy(z['G'], z['E']):.9f} -> {cn.energy(G, E):.9f}", flush=True)
e0 = cn.energy(G, E); hmin = min(np.diff(cn.r).min(), np.diff(cn.z).min()); n_sub = max(1, int(math.ceil(0.025/(0.1*hmin)))); dt = 0.025/n_sub
sd = f"/home/claude/states/snap_{tag}"; os.makedirs(sd, exist_ok=True); w0 = time.time(); print(f"dt={dt:.2e}", flush=True)
while t < T-1e-9:
    for _ in range(n_sub): G, E = f['g']['step'](cn, G, E, dt)
    t += 0.025; np.savez(f"{sd}/t{t:.3f}.npz", G=G, E=E, t=t, N=Nn)
    sh = g2['sheet2'](cn, E); wd, dp = w['fwhm'](cn, E)
    print(f"  t={t:.3f} thick {sh['thick']:.6f} long2 {sh['length2']:.4f} ends {sh['ends']} fwhm {wd:.6f} depth {dp:8.2f} "
          f"energy {cn.energy(G, E)/e0:.9f} | {time.time()-w0:.0f}s", flush=True)
