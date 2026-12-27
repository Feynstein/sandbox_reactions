import csv,sys
def load(p):
    S=[dict(step=int(r['step']),t=float(r['sim_time']),id=r['id'],stage=r['stage'],banked=r['banked'],age=float(r['age_years']),k=float(r['burn_clock'])) for r in csv.DictReader(open(p))]
    e=next((i for i,s in enumerate(S) if s['stage']=='core_collapse'),len(S)); return S[:e]
def med(v):
    v=sorted(v);n=len(v);return v[n//2] if n%2 else (v[n//2-1]+v[n//2])/2
def visits(S):
    V=[];op={}
    for a,b in zip(S,S[1:]):
        if a['id']!=b['id']: op={};continue
        if b['age']>a['age']: op={k:v for k,v in op.items() if k==a['banked']}
        dt=b['t']-a['t']
        if dt<=0: continue
        if a['banked'] not in op: op[a['banked']]=dict(stage=a['banked'],rows=[]);V.append(op[a['banked']])
        g=b['age']-a['age']; op[a['banked']]['rows'].append((b['step'],g/dt,a['k']>1,g/b['age'],g))
    return [v for v in V if len(v['rows'])>=8]
for p in sys.argv[1:]:
    print(p)
    for v in visits(load(p)):
        r=v['rows'];al=[x[1] for x in r];pos=[x for x in al if x>0]
        if not pos: continue
        m=med(al) or med(pos); f=[x for x in r if not x[2]]
        if not f: continue
        w=max(f,key=lambda x:x[1])
        print(f"  {v['stage']:13} {r[0][0]:>5}-{r[-1][0]:<5} n={len(r):3} zeros={len(al)-len(pos):2}  today {w[1]/m:5.2f}x  positives-only {w[1]/med(pos):5.2f}x  at {w[0]}: +{w[4]:.3g} yr = {100*w[3]:.3f} % of the age")
