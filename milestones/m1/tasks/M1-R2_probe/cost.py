from draw import *
m1=C["young"][1]["m"]; m2=C["natural"][1]["m"]
jobs=[]
for k,m in (("young",m1),("natural",m2),("young",2*m1)):
    tag=f"{k}{int(m)}"
    for name,th,span,W,H in (("above_800",0,80,800,800),("above_1080",0,80,1080,1080),("tilt_800",75,72,800,622),("tilt_1920",75,128,1920,1080),("window_320",75,50,320,190)):
        for ss in ((1,2) if k=="young" and m==m1 else (1,)):
            jobs.append(job(f"c_{tag}_{name}_ss{ss}",k,m,th,span,W,H,ss=ss))
run(jobs, adapter="Quadro", bench=200)
