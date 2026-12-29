# which numbers the friction blocks can be graded on: the closed forms, on a grid like the game's (f64, numpy)
import numpy as np
from math import gamma
def I14(z):  # I_{1/4}(z) exp(-z)
    z=np.asarray(z,float); out=np.empty_like(z); s=z<12
    x=z[s]; t=(x/2)**0.25/gamma(1.25); tot=t.copy()
    for k in range(1,60):
        t=t*(x/2)**2/(k*(k+0.25)); tot+=t
    out[s]=tot*np.exp(-x); x=z[~s]; mu=0.25; a=1-(mu-1)/(8*x)+(mu-1)*(mu-9)/(2*(8*x)**2)-(mu-1)*(mu-9)*(mu-25)/(6*(8*x)**3)
    out[~s]=a/np.sqrt(2*np.pi*x); return out
def ring(r,tau,r0): x=r/r0; return np.where(x>0, x**-0.25/(np.pi*r0**2*tau)*np.exp(-(1-x)**2/tau)*I14(2*x/tau),0)   # mass 1
r=np.linspace(0.05,250,500000); dr=r[1]-r[0]
def stat(tau,r0):
    s=ring(r,tau,r0)*2*np.pi*r*dr; m=s.sum(); rm=(s*r).sum()/m; return m,rm,np.sqrt((s*(r-rm)**2).sum()/m)
for r0 in (25.,40.):
    print("r0",r0,[(t,)+tuple(round(v,3) for v in stat(t,r0)) for t in (0.01,0.02,0.04,0.06,0.1,0.2)])
# operator on Kepler rotation, constant nu*Sigma: force/area f_phi = -(3/4) nu S sqrt(M) r^-5/2 ; heat 9/4 nu S Omega^2
M=6881.; n=160; c=n/2
y,x=np.mgrid[0:n,0:n]; dx=x+0.5-c; dy=y+0.5-c; rr=np.hypot(dx,dy); om=np.sqrt(M/np.maximum(rr,.5)**3); u=-om*dy; v=om*dx; S=1.;nu=1.
def F(u,v):
    ux=np.roll(u,-1,1)-u; vx=np.roll(v,-1,1)-v; cy=lambda a:(np.roll(a,-1,0)-np.roll(a,1,0))/2; cx=lambda a:(np.roll(a,-1,1)-np.roll(a,1,1))/2
    ay=lambda a:0.5*(a+np.roll(a,-1,1)); ax=lambda a:0.5*(a+np.roll(a,-1,0))
    txx=ux-ay(cy(v)); txy=vx+ay(cy(u)); wx=txx*ay(u)+txy*ay(v)
    uy=np.roll(u,-1,0)-u; vy=np.roll(v,-1,0)-v; tyy=vy-ax(cx(u)); tyx=uy+ax(cx(v)); wy=tyx*ax(u)+tyy*ax(v)
    d=lambda a:a-np.roll(a,1,1); e=lambda a:a-np.roll(a,1,0)
    return d(txx)+e(tyx), d(txy)+e(tyy), d(wx)+e(wy)
fx,fy,w=F(u,v); fphi=(-dy*fx+dx*fy)/rr; heat=w-(u*fx+v*fy)
for a,b in ((6,8),(10,12),(15,20),(25,30),(50,60)):
    m=(rr>a)&(rr<b); print("r",a,b,"torque/closed",round((fphi[m]/(-0.75*np.sqrt(M)*rr[m]**-2.5)).mean(),4),"heat/closed",round((heat[m]/(2.25*om[m]**2)).mean(),4))
fx,fy,w=F(-dy*0.7,dx*0.7); k=rr<70; print("solid turn: worst force",np.abs(fx[k]).max(),np.abs(fy[k]).max())
# the couple friction passes across radius R on Lynden-Bell & Pringle's ring: 3 pi nu S(R) sqrt(M R), by the pass's own force
def P(S,nu,u,v,rmax=64.0,hold=None):
    ok=(S>1e-6)&(rr<=rmax); hm=lambda a,b:2*a*b/np.maximum(a+b,1e-300)
    def face(ax):
        sh=lambda a:np.roll(a,-1,ax); o=1-ax
        g=ok&sh(ok); k=np.where(g,hm(S,sh(S))*0.5*(nu+sh(nu)),0)
        c=lambda a:(np.roll(a,-1,o)-np.roll(a,1,o))/2; gg=np.roll(ok,-1,o)&np.roll(ok,1,o); cc=lambda a:np.where(gg&sh(gg),0.5*(c(a)+sh(c(a))),0)
        n,t=(u,v) if ax==1 else (v,u)
        tn=k*((sh(n)-n)-cc(t)); tt=k*((sh(t)-t)+cc(n)); w=0.5*(tn*(n+sh(n))+tt*(t+sh(t)))
        return tn,tt,w
    a=face(1); b=face(0); d=lambda q,ax:q-np.roll(q,1,ax)
    return d(a[0],1)+d(b[1],0), d(a[1],1)+d(b[0],0), d(a[2],1)+d(b[2],0)
print("couple across R, pass over 3 pi nu S sqrt(M R), ring r0 25")
for tau in (0.02,0.04,0.1):
    S=1250*ring(rr,tau,25.0)*0.04; nu=np.full_like(S,0.15); fx,fy,w=P(S,nu,u,v); T=dx*fy-dy*fx; heat=w-(u*fx+v*fy)
    row=[]
    for R in (18,20,22,25,28,30,32):
        s0=1250*ring(np.array([float(R)]),tau,25.0)[0]*0.04; row.append((R,round(float(-T[rr<R].sum()/(3*np.pi*0.15*s0*np.sqrt(M*R))),3)))
    print(" tau",tau,row,"| heat, whole ring:",round(float(heat.sum()/(2.25*0.15*S*om**2).sum()),4),"| momentum left",f"{abs(fx.sum())/np.abs(fx).sum():.1e}","| turning left",f"{abs(T.sum())/np.abs(T).sum():.1e}","| energy left",f"{abs(w.sum())/np.abs(w).sum():.1e}")
S=np.full_like(rr,0.05); c2=1.0; nu=0.1*c2/np.maximum(om,1e-9); fx,fy,w=P(S,nu,u,v); T=dx*fy-dy*fx
print("alpha 0.1, c 1, even gas, gate 64: couple at R over 3 pi alpha c2 S R^2:",[(R,round(float(-(T[rr<R].sum()-T[rr<5].sum())/(3*np.pi*0.1*S[0,0]*(R*R))),3)) for R in (12,20,30,50)],"| turning left",f"{abs(T.sum())/np.abs(T).sum():.1e}")
