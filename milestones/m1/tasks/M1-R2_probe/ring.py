from draw import *
head,h=C["young"]; W=head["width"]
y,x=np.mgrid[0:W,0:W]; r=np.hypot(x+0.5-h["x"], y+0.5-h["y"])
M=2.0; jobs=[]
for k,rm in (("r6",6),("r10",10),("r20",20)):
    S=np.where(np.abs(r-rm*M)<0.75,5.0,0.0)
    np.stack([np.full(r.shape,6000.0),S,np.ones(r.shape),np.zeros(r.shape)],-1).astype("<f4").tofile(f"lensdata/cells_{k}.bin")
    C[k]=(head,h); jobs.append(job(k,k,0,0.0,100,1000,1000,ss=1,exposure=1.0,M=M))
o=run(jobs)
for k,rm in (("r6",6),("r10",10),("r20",20)):
    a=o[k]; yy,xx=np.mgrid[0:1000,0:1000]; b=np.hypot(xx+0.5-500, yy+0.5-500)*0.1
    lum=a.sum(2); prof=np.where((b>rm*M-1)&(b<rm*M+5)&(lum>lum.max()*0.3))
    print(f"ring r={rm}M: drawn at b={b[prof].mean()/M:.2f}M")
