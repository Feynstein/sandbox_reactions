import json,glob
n=0
for p in sorted(glob.glob('build/**/*.observers.json',recursive=True)):
    if p.startswith('build/target'): continue
    try: d=json.load(open(p))
    except Exception as e: continue
    t=d['watch'].get('tracker',{})
    objs=t.get('objects',[])
    n+=1
    ls=[(o['id'],float(o['luminosity']),float(o.get('luminosity_own','nan')),round(float(o['mass']))) for o in objs]
    if len(ls)>1 or any(l[1]<=0 for l in ls): print(p,d['step'],[s.get('shown') for s in d['watch']['stages']],ls,'pending rad',d['ledger']['radiated'])
print('snapshots',n)
