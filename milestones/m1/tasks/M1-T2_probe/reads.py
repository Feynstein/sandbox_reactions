import re,glob,collections
rows=[]
for p in sorted(glob.glob('milestones/m0/logs/M0-TW.walk*.log')):
    seen=set()
    for l in open(p,errors='replace'):
        m=re.match(r'(\S+) \[([\w.]+)\] (\S+) step=(\d+) sim=([\d.]+)',l)
        s=re.search(r'Surface: ([\d.,]+(?: \w+)?(?: \w+)?)',l)
        if not(m and s): continue
        key=(m[2],int(m[4]))
        if key in seen: continue
        seen.add(key)
        r=l[l.find('right='):]
        st=re.search(r'Star \|? ?(.*?) \|? ?Mass',r)
        rows.append((p.split('/')[-1],m[2],m[3],int(m[4]),float(m[5]),s[1],st[1] if st else '?','Right-click a star' in r, re.search(r'fps=([\d.]+)',l)[1] if 'fps=' in l else ''))
tot=collections.Counter(); z=collections.Counter()
for r in rows:
    if r[1] in('g1','iron'): continue
    k=(r[0],r[1]); tot[k]+=1
    if r[5].startswith('10.0 K'): z[k,'two' if r[7] else 'one']+=1
for k in tot: print(k,'reads',tot[k],'10K one-object',z[k,'one'],'10K two-objects',z[k,'two'], 'reads with two', sum(1 for r in rows if (r[0],r[1])==k and r[7]))
print()
for r in rows:
    if r[1] not in('g1','iron') and r[5].startswith('10.0 K'): print(r[0][6:-4],*r[1:5],'|',r[6],'| two' if r[7] else '|',r[8])
