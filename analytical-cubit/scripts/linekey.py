#!/usr/bin/env python3
"""v0+69: a line's normalized text, the key the mutation records match on. Python's tokenizer reads the whole source; a line's text is the
tokens that start on it, minus COMMENT, NL, NEWLINE, INDENT and DEDENT, joined by one space. So a comment or spacing edit leaves it
alone, and any edit to code (a string's contents included) changes it.
  linekey.py FILE LINE    prints that line's normalized text and its SHA-256"""
import hashlib, io, sys, tokenize
SKIP = {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER}
def norm_lines(src):
    """{line number: normalized text} for every line on which a code token starts"""
    out = {}
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type in SKIP: continue
        out.setdefault(t.start[0], []).append(t.string)
    return {k: " ".join(v) for k, v in out.items()}
def nsha(text): return hashlib.sha256(text.encode()).hexdigest()
if __name__ == "__main__":
    n = norm_lines(open(sys.argv[1]).read()).get(int(sys.argv[2]), ""); print(n); print(nsha(n))
