"""The noise-floor rule (v0+14): a comparison of two peak P values is a TIE unless |ΔP| exceeds the sum of their ripple amplitudes."""
def compare(p_a, p_b, amp_a, amp_b, want="greater"):
    """want='greater': the call was p_b > p_a. Returns 'TIE', 'LIT' or 'DEAD'."""
    d = p_b - p_a
    if abs(d) <= amp_a + amp_b: return "TIE"
    return "LIT" if (d > 0) == (want == "greater") else "DEAD"
