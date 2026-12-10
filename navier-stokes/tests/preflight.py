"""v0+6: preflight. Import every package named in a requirements file; exit 1 naming any that is missing
or at the wrong version. Run on ../requirements.txt (must pass) and on a known-bad list (must fail)."""
import importlib, importlib.metadata as md, sys
bad = []
for line in open(sys.argv[1]):
    line = line.split('#')[0].strip()
    if not line: continue
    name, _, want = line.partition('==')
    try:
        importlib.import_module(name.replace('-', '_'))
        have = md.version(name)
        if want and have != want: bad.append(f'{name} {have} (wanted {want})')
    except Exception as e:
        bad.append(f'{name} missing')
print('preflight:', 'all present' if not bad else '; '.join(bad)); sys.exit(1 if bad else 0)
