import csv,sys
S=[dict(step=int(r['step']),t=float(r['sim_time']),id=r['id'],stage=r['stage'],banked=r['banked'],age=float(r['age_years']),x=float(r['x_h_c']),k=float(r['burn_clock']),m=float(r['mass_sb'])) for r in csv.DictReader(open(sys.argv[1]))]
end=next((i for i,s in enumerate(S) if s['stage']=='core_collapse'),len(S))
def med(v):
    v=sorted(v);n=len(v);return v[n//2] if n%2 else (v[n//2-1]+v[n//2])/2
def bound(r):
    m=med(r)
    if m>0:return m
    p=[x for x in r if x>0]
    return med(p) if p else None
V=[];op={}
for a,b in zip(S[:end],S[1:end]):
    if a['id']!=b['id']: op={};continue
    if b['age']>a['age']: op={k:v for k,v in op.items() if k==a['banked']}
    dt=b['t']-a['t']
    if dt<=0: continue
    v=op.get(a['banked'])
    if v is None: v=dict(stage=a['banked'],shown=set(),rows=[]);V.append(v);op[a['banked']]=v
    v['shown'].add(a['stage']);v['rows'].append((a['step'],b['step'],(b['age']-a['age'])/dt,a['k']>1,b['x'],b['age']-a['age']))
for v in V:
    r=v['rows']
    if len(r)<8: continue
    m=bound([x[2] for x in r])
    if not m: continue
    free=[x for x in r if not x[3]]; bad=[x for x in free if x[2]>10*m]
    w=max(r,key=lambda x:x[2]); wf=max(free,key=lambda x:x[2]) if free else None
    print(f"{v['stage']:14} {r[0][0]}-{r[-1][1]} n={len(r)} clocked={sum(x[3] for x in r)} years={sum(x[5] for x in r):.3e} median={m:.4e} worst_all={w[2]/m:.2f}x@{w[1]}"+(f" worst_unskipped={wf[2]/m:.2f}x@{wf[1]}" if wf else '')+f" over10={[x[1] for x in bad]} shown={sorted(v['shown'])}")
if len(sys.argv)>3:
    for a,b in zip(S,S[1:]):
        if int(sys.argv[2])<=b['step']<=int(sys.argv[3]) and b['t']>a['t']:
            print(f"{b['step']} t={b['t']:.3f} dt={b['t']-a['t']:.4f} shown={a['stage']} clock={a['banked']} k={a['k']:.4g} M={b['m']:.0f} X={b['x']:.6f} +{b['age']-a['age']:.3e} pace={(b['age']-a['age'])/(b['t']-a['t']):.4e}")
