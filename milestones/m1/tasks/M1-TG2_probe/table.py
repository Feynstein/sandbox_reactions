# how coarse may the path table's integration be? the prototype used 24 substeps an entry
import numpy as np, time, sys
sys.path.insert(0,'/home/ybelanger/private/sandbox_reactions/milestones/m1/tasks/M1-R2_probe')
from build_tables import integrate, b_of, NB, NPSI, PSIMAX, BC
bs=b_of(np.arange(NB))
ref,_,_=integrate(bs,sub=24)
for sub in (1,2,4,8):
    t0=time.time(); t,_,_=integrate(bs,sub=sub); dt=time.time()-t0
    live=(ref>0)&(ref<0.5)&(t>0)&(t<0.5)
    flips=((ref<0)!=(t<0))|((ref>=0.5)!=(t>=0.5))
    d=np.abs(t-ref)[live]
    print(f"sub {sub}: max |du| {d.max():.2e}  p99.9 {np.quantile(d,0.999):.2e}  entries whose fate differs {flips.sum()} of {t.size}  numpy {dt:.2f} s, {NB*(NPSI-1)*sub*4/1e6:.0f} M evaluations")
# closed forms the twin can be held to
_,e,_=integrate([100.,30.,10.],sub=40)
for b,x in zip((100.,30.,10.),e): print("deflection b",b,round(x-np.pi,5),"second order",round(4/b+15*np.pi/(4*b*b),5))
j=(NPSI-1)*(np.pi/2)/PSIMAX; j0=int(j); f=j-j0
uu=ref[:,j0]*(1-f)+ref[:,j0+1]*f; m=(bs>BC+0.05)&(uu>0)&(uu<0.4)
print("face-on rings", [(r, round(float(np.interp(1/r,uu[m][::-1],bs[m][::-1])),3)) for r in (6,10,20)])
c=12800.; print("drawn over true size:", round((3/7000)/(2/c**2)))
