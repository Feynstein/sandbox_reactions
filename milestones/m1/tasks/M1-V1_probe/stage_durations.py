import re,glob,os,time
fs=[f for m in ('m0','m1') for d in ('logs','tasks','reports') for f in glob.glob(f'milestones/{m}/{d}/**/*',recursive=True) if os.path.isfile(f) and os.path.getsize(f)<30e6]
fs+=glob.glob('build/d2*/**/summary.json',recursive=True)+glob.glob('build/m1-*/**/summary.json',recursive=True)
lo=time.mktime((2026,12,8,0,0,0,0,0,-1))
for f in sorted(fs,key=os.path.getmtime):
    if os.path.getmtime(f)<lo: continue
    t=open(f,errors='replace').read()
    for m in re.finditer(r'"stages":\s*\[(.*?)\]',t,re.S):
        st=[]
        for o in re.findall(r'\{[^{}]*\}',m.group(1)):
            g=lambda k:re.search(rf'"{k}":\s*"?([\w.]+)',o)
            if g('stage') and g('sim_time') and g('from_step'): st.append((g('stage').group(1),float(g('sim_time').group(1)),int(g('from_step').group(1))))
        d={}
        for a,b in zip(st,st[1:]): d[a[0]]=round(d.get(a[0],0)+b[1]-a[1],2)
        if 60<d.get('main_sequence',0)<130 and d.get('si_burn') and d.get('o_burn'):
            print(time.strftime('%m-%d %H:%M',time.localtime(os.path.getmtime(f))),f[-48:],{k:d.get(k) for k in('main_sequence','he_core','o_burn','si_burn','iron_core')},st[-1][0],st[-1][2])
