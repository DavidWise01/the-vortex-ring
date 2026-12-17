"""The noise-floor rule (v0+14): a comparison of two peak P values is a TIE unless |ΔP| exceeds the sum of their ripple amplitudes."""
class TieVerdict(str):
    """v0+26: compares exactly like the plain string 'LIT' / 'TIE' / 'DEAD', but carries the numbers that decided it (ΔP and the floor)"""
    def __new__(cls, v, dP, floor, amps=None):
        o = str.__new__(cls, v); o.tie_dP = float(dP); o.tie_floor = float(floor); o.tie_amps = tuple(map(float, amps)) if amps else None; return o
def carry_pick(v, ties):
    """v0+27: a choice made by a chain of tie-rule comparisons, carried as the plain number (int stays int, so it prints the same)
    plus the TieVerdicts that made it. If none of them changes, the choice can't change."""
    base = int if isinstance(v, int) and not isinstance(v, bool) else float
    o = type("Pick" + base.__name__, (base,), {})(v); o.pick_ties = list(ties); return o
def compare(p_a, p_b, amp_a, amp_b, want="greater"):
    """want='greater': the call was p_b > p_a. Returns 'TIE', 'LIT' or 'DEAD' (as a TieVerdict carrying ΔP and the floor)."""
    d = p_b - p_a
    if abs(d) <= amp_a + amp_b: return TieVerdict("TIE", d, amp_a + amp_b, (amp_a, amp_b))
    return TieVerdict("LIT" if (d > 0) == (want == "greater") else "DEAD", d, amp_a + amp_b, (amp_a, amp_b))

# v0+19 (written before the next comparison): the margin A passed to compare() is the ENVELOPE, max |residual| over the fold's
# declared ±1e-3 class (tests/run_calls_v18.py), the worst wobble an operator can meet. rms·√2 is recorded beside it, not used.
MARGIN = "envelope"
