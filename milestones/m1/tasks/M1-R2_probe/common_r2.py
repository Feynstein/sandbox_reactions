import json, struct, numpy as np
from PIL import Image
HEAT = np.array([[0,0,0x04],[0x3B,0x0F,0x70],[0x8C,0x29,0x81],[0xDE,0x49,0x68],[0xFE,0x9F,0x6D],[0xFC,0xFD,0xBF]])/255.
def s2l(c): return np.where(c<=0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def l2s(c):
    c=np.clip(c,0,1); return np.where(c<=0.0031308, 12.92*c, 1.055*c**(1/2.4)-0.055)
def read(path):
    raw=open(path,"rb").read(); n=struct.unpack("<I",raw[8:12])[0]
    head=json.loads(raw[12:12+n]); a=np.frombuffer(raw[12+n:],dtype="<f4")
    return head, a.reshape(-1,head["height"],head["width"]).astype(float)
def heat_to_log10T(png):
    rgb=np.asarray(Image.open(png).convert("RGB")).astype(float)/255.
    l=np.linspace(1,10,9001); p=(l-1)/9*5; i=np.minimum(p.astype(int),4); f=(p-i)[:,None]
    lut=l2s(s2l(HEAT[i])*(1-f)+s2l(HEAT[i+1])*f)
    flat=rgb.reshape(-1,3); key,inv=np.unique((flat*255).round().astype(np.uint8),axis=0,return_inverse=True)
    k=key/255.
    best=np.concatenate([l[((k[j:j+2000,None,:]-lut[None])**2).sum(2).argmin(1)] for j in range(0,len(k),2000)])
    return best[inv].reshape(rgb.shape[:2])
def cells(dump, png):
    head,P=read(dump); w,h=head["width"],head["height"]
    s=head["sinks"][0]
    y,x=np.mgrid[0:h,0:w]; dx,dy=x+0.5-s["x"], y+0.5-s["y"]; r=np.hypot(dx,dy)
    S=P[0]; safe=np.maximum(S,1e-30); u,v=P[1]/safe,P[2]/safe
    order=np.argsort(r,axis=None); menc=np.zeros(r.size); menc[order]=np.cumsum(S.ravel()[order]); menc=menc.reshape(r.shape)
    vc=np.sqrt(s["m"]*r**2/(r**2+4.0)**1.5 + menc/np.maximum(r,1.0))
    fz=-(dx*v-dy*u)/np.maximum(r,0.5)/np.maximum(vc,1e-9)   # + = anticlockwise on screen (rows run down)
    T=10**heat_to_log10T(png)
    return head, dict(T=T, S=S, XH=P[4], f=np.where(S>1e-6, np.clip(fz,-1.2,1.2), 0), r=r, hole=s)
