"""v0+15: thickness against cell size, at each time. d(h) = d0 + C h^p through three grids, checked on a fourth.
'Levels off' = the observed order p is near the scheme's formal order 2 (1.5-3: the asymptotic range), the 4th grid
lands within 10% of the curve, and 2% read error leaves < 20% of jittered fits without a solution.
Usage: python3 extrapolate.py fit FINE384 FINE512 FINE768 LOG256   — the real fit (fine re-reads + the 256 log)
       python3 extrapolate.py                                       — gate: planted converging data recovers d0 and p;
                                                                       planted straight-line growth is called NOT RESOLVED"""
import numpy as np, sys, re
H = dict(n256=1.0375e-3, n384=6.954e-4, n512=5.210e-4, n768=3.477e-4)
def solve(h, d):
    """exact d0, C, p through three (h, d); None if the three are not monotone in h (no such curve)"""
    (h1, h2, h3), (d1, d2, d3) = h, d
    if (d1-d2)*(d2-d3) <= 0: return None
    target = (d1-d2)/(d2-d3); f = lambda p: (h1**p-h2**p)/(h2**p-h3**p)-target
    lo, hi = 0.02, 8.0
    if f(lo)*f(hi) > 0: return None
    for _ in range(100):
        mid = (lo+hi)/2; (lo, hi) = (mid, hi) if f(lo)*f(mid) > 0 else (lo, mid)
    p = (lo+hi)/2; C = (d1-d2)/(h1**p-h2**p); return d2-C*h2**p, C, p
def verdict(hs, ds, h4, d4, rel=0.02, n=400, seed=1):
    base = solve(hs, ds); rng = np.random.default_rng(seed); d0s, ps, fails = [], [], 0
    for _ in range(n):
        r = solve(hs, [d*(1+rng.uniform(-rel, rel)) for d in ds])
        if r is None: fails += 1
        else: d0s.append(r[0]); ps.append(r[2])
    if base is None:
        mono = (ds[0]-ds[1])*(ds[1]-ds[2]) > 0
        return dict(ok=False, why='steps GROW as cells shrink (no limit at any order)' if mono else 'not monotone across grids', fails=fails/n)
    d0, C, p = base; pred4 = d0+C*h4**p; chk = abs(pred4-d4)/d4
    lev = 1.5 <= p <= 3.0 and chk < 0.10 and fails/n < 0.2          # asymptotic range: observed order near the scheme's 2
    return dict(ok=lev, d0=d0, p=p, lo=np.percentile(d0s, 10) if d0s else np.nan, hi=np.percentile(d0s, 90) if d0s else np.nan,
                pred4=pred4, chk=chk, fails=fails/n, why='levels off' if lev else (f'order {p:.2f}, not near 2' if not 1.5 <= p <= 3.0 else '4th grid off' if chk >= 0.10 else 'unstable under 2% read error'))
if len(sys.argv) > 1 and sys.argv[1] == 'fit':
    rd = lambda f: {round(float(a), 3): float(b) for a, b in re.findall(r't=([\d.]+) thick [\d.]+ fine ([\d.]+)', open(f).read())}
    A, B, C = rd(sys.argv[2]), rd(sys.argv[3]), rd(sys.argv[4])
    L = {round(float(a), 3): float(b)+0.5e-4 for a, b in re.findall(r't=([\d.]+) thick ([\d.]+)', open(sys.argv[5]).read())}   # 256 log, half-step bias added
    print("  t      d384     d512     d768  | d0 (10-90%)              p     256: pred / read  verdict")
    for t in sorted(C):
        if t < 0.374: continue
        v = verdict([H['n384'], H['n512'], H['n768']], [A[t], B[t], C[t]], H['n256'], L[t])
        s = f"  {t:.3f} {A[t]:.5f} {B[t]:.5f} {C[t]:.5f} | "
        if 'd0' in v: s += f"{v['d0']:.5f} ({v['lo']:.5f}-{v['hi']:.5f})  {v['p']:5.2f}  {v['pred4']:.5f} / {L[t]:.5f}  "
        else: s += " "*52
        print(s + ("LEVELS OFF" if v['ok'] else "NOT RESOLVED: "+v['why']) + f"  [{v['fails']*100:.0f}% of jittered fits fail]")
    sys.exit(0)
ok = True; hs = [H['n384'], H['n512'], H['n768']]
d = lambda h: 0.0050 + 2000.0*h**2                                                  # planted: converges at second order to 0.0050
v = verdict(hs, [d(h) for h in hs], H['n256'], d(H['n256']), rel=0.002)
print(f"1 planted converging sheet (d0 0.00500, p 2): d0 {v['d0']:.5f}, p {v['p']:.2f} -> {'LEVELS OFF' if v['ok'] else 'NOT RESOLVED'}"); ok &= v['ok'] and abs(v['d0']-0.005) < 1e-4
d = lambda h: 0.0060 - 4.0*h                                                       # known-bad: thickness still growing linearly as h -> 0... 
v = verdict(hs, [d(h) for h in hs], H['n256'], d(H['n256']), rel=0.002)
print(f"2 known-bad, growth straight in h (p = 1 exactly, no curvature to hint at a limit): p {v.get('p', float('nan')):.2f} -> {'LEVELS OFF' if v['ok'] else 'NOT RESOLVED: '+v['why']}"); ok &= not v['ok']
d = lambda h: 0.0060 - 0.25*h**0.3                                                 # known-bad: very slow approach
v2 = verdict(hs, [d(h) for h in hs], H['n256'], d(H['n256']), rel=0.002)
print(f"3 known-bad, growth like h^0.3 (the limit is far below the grids): p {v2['p']:.2f} -> {'LEVELS OFF' if v2['ok'] else 'NOT RESOLVED: '+v2['why']}"); ok &= not v2['ok']
v4 = verdict(hs, [0.0050, 0.0052, 0.0056], H['n256'], 0.0049, rel=0.002)
print(f"5 known-bad, steps growing with refinement: {'LEVELS OFF' if v4['ok'] else 'NOT RESOLVED: '+v4['why']}"); ok &= not v4['ok'] and 'GROW' in v4['why']
d = [0.0050, 0.0047, 0.0049]
v3 = verdict(hs, d, H['n256'], 0.005, rel=0.002)
print(f"4 known-bad, not monotone across grids: {'LEVELS OFF' if v3['ok'] else 'NOT RESOLVED: '+v3['why']}"); ok &= not v3['ok']
print("EXTRAPOLATE TEST: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
