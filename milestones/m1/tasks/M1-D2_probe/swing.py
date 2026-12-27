# M1-D2: the largest ratio of two reads 100 steps apart, the panel's text cap (3.3e9 K) applied, for the centre and for the disk r <= 2;
# "from,to" limits the steps. usage: swing.py name:file[:from:to]...
import sys
CAP=3.3e9
for a in sys.argv[1:]:
    n,f,*w=a.split(':'); lo,hi=(int(w[0]),int(w[1])) if w else (0,10**9)
    R={int(l.split()[0]):l.split() for l in open(f)}; R={s:r for s,r in R.items() if lo<=s<=hi}
    out=[]
    for name,ck,ct in (('centre',8,7),('disk r2',11,10),('disk r4',13,12)):
        best=(1,)
        k=0; over=0
        for s in R:
            if s+100 in R:
                x,y=(min(float(R[q][ck]),CAP) for q in (s,s+100)); q=max(x/y,y/x); k+=1; over+=q>=2
                best=max(best,(q,s,float(R[s][ct]),float(R[s+100][ct])))
        out.append(f"{name}: pairs {k} over x2 {over} worst x{best[0]:.3g} {best[1:]}")
    rel=sum(1 for a,b in zip(sorted(R),sorted(R)[1:]) if R[a][3]!=R[b][3])
    print(f"{n:22s} dumps {len(R):3d} sigma changes {rel:2d} | "+' | '.join(out))
