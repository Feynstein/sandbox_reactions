# Light round a Schwarzschild hole (G = c = M = 1): u = M/r, psi the angle swept from the observer's direction,
# u'' + u = 3u^2, u(0) = 0, u'(0) = M/b. Table u(b, psi): -1 = escaped, 1 = captured (u >= 0.5, r <= 2M).
import numpy as np
BC = 3*np.sqrt(3); DELTA=0.05; BMIN=0.05; BMAX=60.0; NB=1536; NPSI=512; PSIMAX=3*np.pi; SUB=24
def b_of(i):
    s0,s1=np.arcsinh((BMIN-BC)/DELTA), np.arcsinh((BMAX-BC)/DELTA)
    return BC+DELTA*np.sinh(s0+(s1-s0)*i/(NB-1))
def integrate(b, npsi=NPSI, sub=SUB, psimax=PSIMAX):
    b=np.asarray(b,float); u=np.zeros_like(b); w=1.0/b; state=np.zeros(b.shape,int)
    out=np.empty((b.size,npsi)); out[:,0]=0; esc_psi=np.full(b.shape,np.nan); h=psimax/(npsi-1)/sub; psi=0.0
    acc=lambda u: 3*u*u-u
    for j in range(1,npsi):
        for _ in range(sub):
            k1u,k1w=w,acc(u); k2u,k2w=w+h/2*k1w,acc(u+h/2*k1u)
            k3u,k3w=w+h/2*k2w,acc(u+h/2*k2u); k4u,k4w=w+h*k3w,acc(u+h*k3u)
            un=u+h/6*(k1u+2*k2u+2*k3u+k4u); wn=w+h/6*(k1w+2*k2w+2*k3w+k4w)
            live=state==0
            e=live&(un<0); c=live&(un>=0.5)
            esc_psi[e]=psi+h*u[e]/(u[e]-un[e])
            u=np.where(live,un,u); w=np.where(live,wn,w); state[e]=1; state[c]=2; psi+=h
        out[:,j]=np.where(state==1,-1.0,np.where(state==2,1.0,u))
    return out, esc_psi, state
if __name__=="__main__":
    # checks against what is known in closed form
    _,_,st=integrate([BC-0.01,BC+0.01],npsi=2,sub=200000,psimax=8*np.pi); 
    print("capture: b_c-0.01 ->",["live","escaped","captured"][st[0]],"| b_c+0.01 ->",["live","escaped","captured"][st[1]])
    for b in (100.,30.):
        _,e,_=integrate([b],npsi=512,sub=40)
        print(f"deflection b={b:.0f}: integrated {e[0]-np.pi:.5f} rad, weak-field 4M/b {4/b:.5f}, 2nd order {4/b+15*np.pi/(4*b*b):.5f}")
    t,_,_=integrate(b_of(np.arange(NB)))
    t.astype("<f4").tofile("lensdata/table.bin")
    # face-on: apparent radius b of a ring at radius r (first crossing at psi = pi/2)
    j=(NPSI-1)*(np.pi/2)/PSIMAX; j0=int(j); f=j-j0
    bs=b_of(np.arange(NB)); uu=t[:,j0]*(1-f)+t[:,j0+1]*f
    m=(bs>BC+0.05)&(uu>0)&(uu<0.4)
    for r in (6,10,20,50): print(f"face-on ring r={r}M appears at b={np.interp(1/r,uu[m][::-1],bs[m][::-1]):.2f}M")
