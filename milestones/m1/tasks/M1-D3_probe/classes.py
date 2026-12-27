# M1-D3: the cold readings of `m1-d3-probe cold` by the cell's mass and state. usage: classes.py <cold_*.txt>...
import re,sys,collections
R=re.compile(r'\(([+-]\d),([+-]\d)\) S(\d+) T([\d.]+) (\d+)K Xn([\d.]+) Fe([\d.]+) th/c(\S+) \|u\|([\d.]+) hn(\d) (\w)')
B=[(0,1),(1,20),(20,100),(100,1e9)]
for p in sys.argv[1:]:
    n=0; by=collections.Counter(); dumps=collections.defaultdict(set); dense=[]
    for l in open(p):
        m=re.match(r'\s*(\d+) centre',l)
        if not m: continue
        n+=1
        for q in R.finditer(l.split('|',1)[1]):
            s=float(q[3]); b=next(i for i,(a,c) in enumerate(B) if a<=s<c); k=(b,q[11],'floor' if float(q[4])<=0.051 else 'cold'); by[k]+=1; dumps[k].add(m[1])
            if s>=20: dense.append((m[1],q[1]+','+q[2],q[3],q[5]+'K','hn'+q[10],q[11],'u'+q[9]))
    print('==',p,'dumps listed',n,'| with a cell of S>=20:',len({d[0] for d in dense}))
    for k in sorted(by): print('  S %g-%g %s %s: %d readings, %d dumps'%(*B[k[0]],{'H':'held','f':'free'}[k[1]],k[2],by[k],len(dumps[k])))
    if '-v' in sys.argv[1:2] or len(sys.argv)==2: print('\n'.join('   '+' '.join(d) for d in dense))
