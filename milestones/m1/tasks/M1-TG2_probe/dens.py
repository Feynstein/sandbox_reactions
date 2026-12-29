"""Draw log10 sigma in a 100-cell box round the hole, 8 px a cell, viridis-like, and measure streaks: the spread of
sigma with angle at a given radius, upper half against lower half. usage: dens.py <dump> <out.png> [lo hi]"""
import json, struct, sys
import numpy as np
from PIL import Image
raw=open(sys.argv[1],"rb").read()
n=struct.unpack("<I",raw[8:12])[0]; head=json.loads(raw[12:12+n]); w,h=head["width"],head["height"]
s=max(head["sinks"],key=lambda s:s["m"]); print("step",head.get("step"),"t",round(head["sim_time"],2),"hole",round(s["m"]),"at",round(s["x"],2),round(s["y"],2))
S=np.frombuffer(raw,dtype="<f4",count=w*h,offset=12+n).reshape(h,w).astype(float)
y,x=np.mgrid[0:h,0:w]+0.5; dx,dy=x-s["x"],y-s["y"]; r=np.hypot(dx,dy); th=np.degrees(np.arctan2(-dy,dx))%360
for R0,R1 in ((8,12),(16,20),(24,28),(36,40),(60,64)):
    m=(r>=R0)&(r<R1); L=np.log(np.maximum(S[m],1e-12)); L-=np.polyval(np.polyfit(np.log(r[m]),L,1),np.log(r[m]))
    up=dy[m]<0
    # streaks: residual after a smooth fit in angle (first 3 harmonics)
    a=np.radians(th[m]); A=np.column_stack([np.ones_like(a)]+[f(k*a) for k in (1,2,3) for f in (np.cos,np.sin)])
    res=L-A@np.linalg.lstsq(A,L,rcond=None)[0]
    print(f"  r {R0:>2}-{R1:<2} rms of ln sigma: whole {L.std():.4f} | fine, up {res[up].std():.4f} down {res[~up].std():.4f}")
cx,cy=int(s["x"]),int(s["y"]); B=50
box=np.log10(np.maximum(S[cy-B:cy+B,cx-B:cx+B],1e-9))
lo,hi=(np.log10(float(sys.argv[3])),np.log10(float(sys.argv[4]))) if len(sys.argv)>4 else (np.percentile(box,0.5),box.max())
stops=np.array([[0x44,0x01,0x54],[0x3B,0x52,0x8B],[0x21,0x91,0x8C],[0x5E,0xC9,0x62],[0xFD,0xE7,0x25]],float)
p=np.clip((box-lo)/(hi-lo),0,1)*4; i=np.minimum(p.astype(int),3); f=(p-i)[...,None]
img=(stops[i]*(1-f)+stops[i+1]*f).astype(np.uint8)
Image.fromarray(img).resize((800,800),Image.NEAREST).save(sys.argv[2])
