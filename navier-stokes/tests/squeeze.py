"""v0+18: the squeeze across the sheet — compressive strain -d(u_n)/dn, u = (-psi_z/r, psi_r/r), sampled along the
sheet's normal and averaged over the trough's half-depth width.
Usage: python3 squeeze.py              — gate: a planted stagnation flow of known strain S reads S (2%), at two angles;
                                         a planted shear with no stretch along the normal must read ~0
       python3 squeeze.py read DIR     — squeeze, width, depth and opposite-layer strength at every snapshot"""
import numpy as np, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
w = {'__file__': os.path.join(HERE, 'sheet_fwhm.py'), '__name__': 'lib3'}; _sv = sys.argv; sys.argv = ['x']
_s = open(w['__file__']).read(); exec(_s[:_s.index("if len(sys.argv) > 1 and sys.argv[1] == 'read':")], w); sys.argv = _sv
f, B = w['f'], w['B']
def strain_field(c, p):
    rr = np.maximum(c.r, 1e-12)[:, None]; pr_, pz_ = np.gradient(p, c.r, c.z)
    ur, uz = -pz_/rr, pr_/rr; urr, urz = np.gradient(ur, c.r, c.z); uzr, uzz = np.gradient(uz, c.r, c.z)
    return urr, 0.5*(urz+uzr), uzz
def squeeze_at(c, p, pr, pz, nv, half):
    a, b, d = strain_field(c, p); s = np.linspace(-half, half, 41); R = np.clip(pr+s*nv[0], 0, 1); Z = np.clip(pz+s*nv[1], 0, 1)
    nn = nv[0]**2*B(c, a, R, Z)+2*nv[0]*nv[1]*B(c, b, R, Z)+nv[1]**2*B(c, d, R, Z); return -nn.mean()
def locate(c, E):
    I = c.I; er = (E[2:, I]-E[:-2, I])/(c.r[2:]-c.r[:-2])[:, None]; ez = (E[I, 2:]-E[I, :-2])/(c.z[2:]-c.z[:-2])[None, :]
    zi = c.z[1:c.N]; A = np.abs(E[I, I]); k = np.unravel_index(A.argmax(), A.shape); lobe = (zi >= 0.5) if zi[k[1]] >= 0.5 else (zi < 0.5)
    gm = np.sqrt(er**2+ez**2)*lobe[None, :]; q = np.unravel_index(gm.argmax(), gm.shape)
    nv = np.array([er[q], ez[q]]); nv /= np.linalg.norm(nv); pr, pz = c.r[q[0]+1], c.z[q[1]+1]
    s = np.linspace(-0.03, 0.03, 6001); prof = B(c, E, np.clip(pr+s*nv[0], 0, 1), np.clip(pz+s*nv[1], 0, 1))
    sg = np.sign(prof[np.abs(prof).argmax()]); p = sg*prof; j = p.argmax()
    opp = -min(p[:j].min(), p[j:].min())
    return pr+s[j]*nv[0], pz+s[j]*nv[1], nv, p[j], max(opp, 0.0)
if len(sys.argv) > 1 and sys.argv[1] == 'read':
    d = sys.argv[2]; c = None
    for fn in sorted(os.listdir(d)):
        z = np.load(os.path.join(d, fn)); c = c or f['focused'](int(z['N']), f['g']['build']()); E = z['E']
        wd, _ = w['fwhm'](c, E); cr, cz, nv, dep, opp = locate(c, E); S = squeeze_at(c, c.psi(E), cr, cz, nv, wd/2)
        print(f"  t={float(z['t']):.3f} squeeze {S:8.3f} width {wd:.6f} depth {dep:7.1f} ridge {opp/dep*100:5.1f}% at r={cr:.4f} z={cz:.4f} n=({nv[0]:+.2f},{nv[1]:+.2f})", flush=True)
    sys.exit(0)
ok = True; c = f['focused'](512, f['g']['build']()); R, Z = np.meshgrid(c.r, c.z, indexing='ij'); S = 7.0
for ang in (0.0, 0.6):                                     # strain axes rotated in the (r,z) plane: psi built from u directly is awkward,
    p = -S*(Z-0.4)*R**2/2                                   # so check the z-normal case exactly and a tilted normal against the tensor
    a, b, d = strain_field(c, p); n = np.array([math.sin(ang), math.cos(ang)])
    exact = -(n[0]**2*(S/2)+n[1]**2*(-S))
    got = squeeze_at(c, p, 0.7, 0.4, n, 0.003)
    print(f"1 planted stagnation flow, strain S = {S}, normal at {ang:.1f} rad from z: squeeze {got:.4f} (exact {exact:.4f}, {abs(got-exact)/abs(exact)*100:.2f}% off)"); ok &= abs(got-exact)/abs(exact) < 0.02
p = 3.0*R**4/4                                              # known-bad: solid-body-like u_z ~ r^2, u_r = 0 — shear, no squeeze along z
got = squeeze_at(c, p, 0.7, 0.4, np.array([0.0, 1.0]), 0.003)
print(f"2 known-bad, a shear with no squeeze along the normal: squeeze {got:.2e} (must be ~0)"); ok &= abs(got) < 1e-6
print("SQUEEZE TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
