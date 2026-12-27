# M1-D1: «Mass» in Suns as today and with the unbound gas left out, over the kept snapshots; biggest move between neighbours.
import json,glob,re,math
src=open('crates/sr-physics/src/observe/translate.rs').read(); S=[float(x) for x in re.search(r'MASS_SUNS[^=]*=\s*\[([^\]]*)\]',src).group(1).split(',') if x.strip()]
c=json.load(open('assets/calibration.json')); A=[c[k] for k in ('m_ign_sb','m_ch_sb','m_up_sb','m_bh_sb')]
def suns(m):
    i=max([k for k in range(3) if A[k]<=m] or [0]); return S[i]*math.exp(math.log(S[i+1]/S[i])*math.log(m/A[i])/math.log(A[i+1]/A[i]))
def rows(d):
    for p in sorted(glob.glob(d+'/*.observers.json')):
        j=json.load(open(p)); o=[x for x in j['watch']['tracker']['objects'] if x['id']==1][0]; yield j['step'],float(o['mass']),float(o['unbound'])
for d in ('build/m1-d1/replay/dumps','build/d296/gpu/life28400/dumps'):
    R=list(rows(d)); print(d)
    for n,f in (('today',lambda m,u:m),('held only',lambda m,u:m-u)):
        V=[(s,f(m,u)) for s,m,u in R]; k=max(range(1,len(V)),key=lambda i:abs(V[i][1]/V[i-1][1]-1)); k2=sorted((abs(suns(b[1])/suns(a[1])-1) for a,b in zip(V,V[1:])))
        print(f"  {n:9s} {V[0][0]}: {suns(V[0][1]):.2f} Suns -> {V[-1][0]}: {suns(V[-1][1]):.2f}; biggest move at {V[k][0]}: {V[k-1][1]:.0f} -> {V[k][1]:.0f} ({100*(V[k][1]/V[k-1][1]-1):.1f} %), {suns(V[k-1][1]):.2f} -> {suns(V[k][1]):.2f} Suns; median move in Suns {100*k2[len(k2)//2]:.2f} %, max {100*k2[-1]:.1f} %")
for p in ('build/m0-d208/keep/massive_s_12500.observers.json','build/kept_d286_d287/d287/dumps/s_23700.observers.json'):
    o=json.load(open(p))['watch']['tracker']['objects'][0]; m,u=float(o['mass']),float(o['unbound']); print(p,f"M {m:.0f} unb {u:.0f}: {suns(m):.2f} vs held {suns(m-u):.2f} Suns")
