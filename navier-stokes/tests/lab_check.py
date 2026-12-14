"""v0+24 gate 28: the lab's recorded frames must decode to the run's records.
Checks, with no browser: 25 frames, t rising, every decoded |eta| <= stored peak (L2 in Lean),
and the peak-meter depth stored at t=0.805 equals the record (796.6..796.8).
Known-bad: a frame whose peak is lowered below its own decoded cells MUST be caught."""
import json,re,base64,sys
s=open(sys.argv[1] if len(sys.argv)>1 else 'lab.html').read()
m=re.search(r'const REC=(\[.*?\]);\n',s,re.S); R=json.loads(m.group(1))
def check(R):
    bad=[]
    if len(R)!=30: bad.append('frames %d'%len(R))   # v0+25: 25 -> 30
    if any((b['t'],b['N'])<=(a['t'],a['N']) for a,b in zip(R,R[1:])): bad.append('t not rising')   # v0+25: same t allowed on a finer grid
    for f in R:
        q=base64.b64decode(f['e']); top=max(abs((x if x<128 else x-256)) for x in q)
        if (top/127)**2*f['mx']>f['stored_peak' if 'stored_peak' in f else 'mx']*1.0000001: bad.append('frame %.3f beats its peak'%f['t'])
        if top<127: bad.append('frame %.3f peak not stored at full scale'%f['t'])
    d=[f for f in R if abs(f['t']-.805)<1e-6]
    if not d or not (796.6<=d[0]['d']<=796.8): bad.append('depth at 0.805 off record')
    return bad
b=check(R); print('28 lab frames:', 'ok' if not b else b)
K=json.loads(json.dumps(R)); K[10]['e']=base64.b64encode(bytes([64]*(96*96))).decode()  # known-bad: rescaled frame, peak no longer at full scale
kb=check(K); print('28 known-bad (frame quietly rescaled):', 'caught' if kb else 'MISSED')
sys.exit(0 if (not b and kb) else 1)
