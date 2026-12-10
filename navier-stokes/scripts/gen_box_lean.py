"""v0+6 generator: writes the Lean proof that the averaged 2D carrying term keeps energy and enstrophy on ANY
n×n wrapped box. Cell centred at offset (1,1); offsets 0..2. Every product is expanded, shifted to its
canonical position, and grouped. Prints the groups, then emits Lean."""
import sys, collections
def J_terms():
    # list of (sign, A, B) meaning sign * A * B, atoms are (field, dx, dy); order exactly as the formula
    T = []
    def diff_prod(s, a, b, c, d):   # s*(a − b)*(c − d) -> a c − a d − b c + b d
        T.extend([(s, a, c), (-s, a, d), (-s, b, c), (s, b, d)])
    def lin(s, x, c, d):            # s*x*(c − d)
        T.extend([(s, x, c), (-s, x, d)])
    p = lambda i, j: ('p', i, j); w = lambda i, j: ('w', i, j)
    diff_prod(1, p(2,1), p(0,1), w(1,2), w(1,0)); diff_prod(-1, p(1,2), p(1,0), w(2,1), w(0,1))            # J1
    lin(1, p(2,1), w(2,2), w(2,0)); lin(-1, p(0,1), w(0,2), w(0,0)); lin(-1, p(1,2), w(2,2), w(0,2)); lin(1, p(1,0), w(2,0), w(0,0))   # J2
    lin(1, w(1,2), p(2,2), p(0,2)); lin(-1, w(1,0), p(2,0), p(0,0)); lin(-1, w(2,1), p(2,2), p(2,0)); lin(1, w(0,1), p(0,2), p(0,0))   # J3
    return T
def groups(center, which):
    T = [t for t in J_terms() if which is None or t in which]
    mons = []
    for s, a, b in T:
        atoms = (center, a, b); mx = min(x[1] for x in atoms); my = min(x[2] for x in atoms)
        canon = tuple(sorted((f, x-mx, y-my) for f, x, y in atoms))
        mons.append((s, atoms, mx, my, canon))
    G = collections.defaultdict(int)
    for s, atoms, mx, my, canon in mons: G[canon] += s
    return mons, G
for name, c in (('enstrophy (ω·J)', ('w',1,1)), ('energy (ψ·J)', ('p',1,1))):
    mons, G = groups(c, None); nz = {k: v for k, v in G.items() if v}
    print(f"{name}: {len(mons)} products, {len(G)} shapes, shapes not cancelling: {len(nz)}")

# ---------------- Lean emission ----------------
EXPAND_ARGS = {'Z2': 'Int.mul_sub, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero', 'K3': 'Int.mul_sub, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero', 'Z': 'Int.mul_sub, Int.sub_mul, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero', 'K': 'Int.mul_sub, Int.sub_mul, Int.mul_add, Nat.add_assoc, Nat.reduceAdd, Nat.add_zero'}
def idx(v, k): return v if k == 0 else f"({v}+{k})"
def at(a, v='i', u='j'): f, x, y = a; return f"{f} {idx(v, x)} {idx(u, y)}"
J1 = "((p (i+2) (j+1) - p i (j+1)) * (w (i+1) (j+2) - w (i+1) j) - (p (i+1) (j+2) - p (i+1) j) * (w (i+2) (j+1) - w i (j+1)))"
J2 = "(p (i+2) (j+1) * (w (i+2) (j+2) - w (i+2) j) - p i (j+1) * (w i (j+2) - w i j) - p (i+1) (j+2) * (w (i+2) (j+2) - w i (j+2)) + p (i+1) j * (w (i+2) j - w i j))"
J3 = "(w (i+1) (j+2) * (p (i+2) (j+2) - p i (j+2)) - w (i+1) j * (p (i+2) j - p i j) - w (i+2) (j+1) * (p (i+2) (j+2) - p (i+2) j) + w i (j+1) * (p i (j+2) - p i j))"
def emit(tag, center, Jexpr, which, known_bad=False):
    mons, G = groups(center, which)
    out = [f"def E{tag} (w p : Nat → Nat → Int) (i j : Nat) : Int := {at(center)} * {Jexpr}"]
    terms = []
    for s, atoms, a, b, canon in mons:
        offs = ' '.join(f"{x-a} {y-b}" for _, x, y in atoms)
        fs = ' '.join(f for f, _, _ in atoms)
        terms.append((s, f"T {fs} {offs} (i+{a}) (j+{b})", f"T {fs} {offs}", canon, tuple(atoms)))
    rhs = ''.join((' + ' if s > 0 else ' - ') + t for s, t, *_ in terms).lstrip(' +')
    if rhs.startswith('- '): rhs = '-' + rhs[2:]
    out.append(f"theorem E{tag}_expand (w p : Nat → Nat → Int) (i j : Nat) :\n    E{tag} w p i j = {rhs} := by\n"
               f"  simp only [E{tag}, T, {EXPAND_ARGS.get(tag, EXPAND_ARGS[tag[0]])}]\n  omega")
    # the box sum
    reps = {}; haves = []; k = 0
    for s, t, base, canon, atoms in terms:
        if canon not in reps: reps[canon] = base
        elif base != reps[canon]:
            k += 1; haves.append(f"  have c{k} : tsum2 n ({base}) = tsum2 n ({reps[canon]}) := tsum2_congr (fun x y => by simp only [T]; ac_rfl)")
    rws = [f"c{m}" for m in range(1, k+1)]
    name = f"E{tag}_box_total_is_zero"
    out.append(f"theorem {name} (w p : Nat → Nat → Int) (n : Nat) (hw : Per n w) (hp : Per n p) :\n    tsum2 n (E{tag} w p) = 0 := by\n"
               f"  rw [tsum2_congr (fun i j => E{tag}_expand w p i j)]\n"
               f"  simp only [tsum2_add, tsum2_sub, {', '.join(f'shift2_T h{x} h{y} h{z}' for x, y, z in sorted({tuple(t[1].split()[1:4]) for t in terms}))}]\n"
               + '\n'.join(haves) + ("\n  rw [" + ', '.join(rws) + "]" if rws else "") + "\n  omega")
    return '\n\n'.join(out)
if __name__ == '__main__' and len(sys.argv) > 1:
    T_all = J_terms(); J1s = T_all[:8]; J2s = T_all[8:16]; J3s = T_all[16:]
    W, P = ('w',1,1), ('p',1,1); JA = f"({J1} + {J2} + {J3})"
    if sys.argv[1] == 'good':     # all true: the average keeps both; J2 alone keeps enstrophy; J3 alone keeps energy
        print('\n\n'.join([emit('Z', W, JA, None), emit('K', P, JA, None), emit('Z2', W, J2, J2s), emit('K3', P, J3, J3s)]))
    else:                         # known-bads: each must FAIL
        print('\n\n'.join([emit('Z1', W, J1, J1s), emit('K1', P, J1, J1s), emit('K2', P, J2, J2s), emit('Z3', W, J3, J3s)]))
