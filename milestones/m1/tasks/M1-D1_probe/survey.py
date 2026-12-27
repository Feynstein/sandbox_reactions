# M1-D1: over every kept snapshot, the heaviest object's unbound share by shown stage: what "Mass = bound gas only" would take off.
import json,glob,collections
from concurrent.futures import ProcessPoolExecutor
def one(p):
    try:
        w=json.load(open(p))['watch']; o=max(w['tracker']['objects'],key=lambda o:float(o['mass'])); s=[x for x in w['stages'] if isinstance(x,dict)]
        st=[x.get('shown') for x in s if x.get('id',x.get('object'))==o['id']] or [x.get('shown') for x in s][:1] or ['?']
        return str(st[0]),float(o['unbound'])/float(o['mass']),p
    except Exception as e: return None
if __name__=='__main__':
    P=[p for p in glob.glob('build/**/*.observers.json',recursive=True) if not p.startswith('build/target')]
    g=collections.defaultdict(list)
    with ProcessPoolExecutor(8) as x:
        R=list(x.map(one,P,chunksize=8))
    for r in R:
        if r: g[r[0]].append(r[1:])
    print('snapshots',len(P),'unread',sum(r is None for r in R))
    for s,v in sorted(g.items()):
        q=sorted(a for a,_ in v); print(f"{s:16s} n {len(q):4d} median {q[len(q)//2]:.4f} p90 {q[int(.9*(len(q)-1))]:.4f} max {q[-1]:.4f} {max(v)[1]}")
