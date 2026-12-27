# M1-D1: is the gas the star loses at the split bound to it? One dump: rings about the densest cell, each with its mass, radial
# speed, escape speed, and the mass with 1/2 v^2 + e + phi > 0 (e: all internal energy; phi: 1/r kernel over the whole world,
# 2x-padded FFT, independent of the engine's own). Also: with no heat counted (ballistic), and the member blocks' ring gap.
import json,struct,sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
def load(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[8:12])[0]; h=json.loads(b[12:12+n]); W,H=h['width'],h['height']
    return h,np.frombuffer(b,'<f4',14*W*H,12+n).reshape(14,H,W).astype(float)
def phi(s,soft=1.0):
    H,W=s.shape; y=np.minimum(np.arange(2*H),2*H-np.arange(2*H)); x=np.minimum(np.arange(2*W),2*W-np.arange(2*W))
    k=-1/np.sqrt(x[None,:]**2+y[:,None]**2+soft**2)
    return np.fft.irfft2(np.fft.rfft2(s,(2*H,2*W))*np.fft.rfft2(k),(2*H,2*W))[:H,:W]
def run(p):
    h,c=load(p); s=c[0]; m=np.maximum(s,1e-30); vx,vy=c[1]/m,c[2]/m; ke=(vx**2+vy**2)/2; e=np.maximum(c[3]/m-ke,0); f=phi(s)
    cy,cx=np.unravel_index(s.argmax(),s.shape); Y,X=np.indices(s.shape); dx,dy=X-cx,Y-cy; r=np.hypot(dx,dy); vr=(vx*dx+vy*dy)/np.maximum(r,.5)
    out=[f"== step {h['step']} t {h['sim_time']:.3f} centre {cx},{cy} total {s.sum():.0f}"]
    B=4; mb=s.reshape(s.shape[0]//B,B,-1,B).max((1,3))>=1e-3; rb=np.hypot(*(np.indices(mb.shape)*B+1.5-np.array([cy,cx])[:,None,None]))
    for a,z in zip([0,8,16,32,64,128,192,256,320,400],[8,16,32,64,128,192,256,320,400,600]):
        q=(r>=a)&(r<z); M=s[q].sum(); w=lambda g:(g[q]*s[q]).sum()/max(M,1e-30); qb=(rb>=a)&(rb<z)
        out.append(f"r {a:3d}-{z:3d} M {M:8.2f} vr {w(vr):7.2f} vesc {np.sqrt(max(-2*w(f),0)):6.2f} e {w(e):8.2f} phi {w(f):8.2f} unbound {s[q&(ke+e+f>0)].sum():7.1f} ballistic {s[q&(ke+f>0)&(vr>0)].sum():7.1f} infalling {s[q&(vr<0)].sum():7.1f} smax {s[q].max():.2e} blocks_over {mb[qb].mean():.3f}")
    q=r>=16; o=s[q]; E=(ke+e+f)[q]; out.append(f"outside 16: M {o.sum():.1f} unbound {o[E>0].sum():.1f} bound {o[E<=0].sum():.1f}; ballistic unbound {o[((ke+f)[q]>0)].sum():.1f}")
    return '\n'.join(out)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as x:
        for t in x.map(run,sys.argv[1:]): print(t)
