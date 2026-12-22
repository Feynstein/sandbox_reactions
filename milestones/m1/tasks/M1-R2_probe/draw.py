import json, struct, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from common_r2 import *
EXE="target_r2/release/examples/lens"
DUMPS={"young":("young15",15001),"natural":("natural",37001)}
C={}
for k,(n,st) in DUMPS.items():
    head,c=cells(f"heat_{n}/dumps/s_{st}.bin", f"heat_{n}/frames/f_{st}.png")
    np.stack([c["T"],c["S"],c["XH"],c["f"]],-1).astype("<f4").tofile(f"lensdata/cells_{k}.bin")
    C[k]=(head,c["hole"])
M_OF=lambda m: 1.5*m/7000.0          # GM/c^2 drawn, cells: r_s = 3 cells for a 7,000 sb hole (the one free number)
def job(name, key, m_sb, theta_deg, span, W, H, ss=2, s_glow=3000, exposure=0.75, centre=(0,0), M=None):
    head,h=C[key]; M=M_OF(m_sb) if M is None else M
    p=struct.pack("<8f4IIffI", M, np.radians(theta_deg), span/W, centre[0], centre[1], h["x"], h["y"], exposure,
                  W,H,head["width"],head["height"], ss, 10.0, s_glow, 0)
    open(f"lensdata/p_{name}.bin","wb").write(p)
    return f"lensdata/p_{name}.bin lensdata/cells_{key}.bin lensdata/table.bin lensdata/bb.bin lensdata/dim_{int(s_glow)}.bin lensdata/{name}.raw", (name,W,H,span)
def run(jobs, adapter="5090", bench=0):
    open("lensdata/jobs.txt","w").write("\n".join(j[0] for j in jobs)+"\n")
    print(subprocess.run([EXE,adapter,str(bench),"lensdata/jobs.txt"],capture_output=True,text=True,check=True).stdout)
    return {j[1][0]: np.fromfile(f"lensdata/{j[1][0]}.raw",np.uint8).reshape(j[1][2],j[1][1],4)[...,:3].astype(float)/255 for j in jobs}
def bloom(img, ppc):
    # glow.wgsl's passes, on the image brought down to one texel a cell
    h,w=img.shape[:2]; cw,ch=max(2,round(w/ppc))//2*2, max(2,round(h/ppc))//2*2
    small=np.asarray(Image.fromarray((img*255).astype(np.uint8)).resize((cw,ch),Image.BOX)).astype(float)/255
    br=np.where(small.max(2,keepdims=True)>0.8, small, 0)
    half=br.reshape(ch//2,2,cw//2,2,3).mean((1,3))
    k=np.exp(-np.arange(-4,5)**2/18.0); k/=k.sum()
    for ax in (0,1):
        pad=[(4,4) if a==ax else (0,0) for a in range(3)]; q=np.pad(half,pad)
        half=sum(k[i]*np.take(q, np.arange(half.shape[ax])+i, axis=ax) for i in range(9))
    up=np.stack([np.asarray(Image.fromarray(half[...,i].astype(np.float32),"F").resize((w,h),Image.BILINEAR)) for i in range(3)],-1)
    return np.clip(img+0.6*up,0,1)
def to_img(a): return Image.fromarray((a*255+0.5).astype(np.uint8))
def label(im, text):
    d=ImageDraw.Draw(im); f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",15)
    for i,t in enumerate(text.split("\n")):
        d.text((8,6+19*i), t, font=f, fill=(235,235,235), stroke_width=2, stroke_fill=(0,0,0))
    return im
