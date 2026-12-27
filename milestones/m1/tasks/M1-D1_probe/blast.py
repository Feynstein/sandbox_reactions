# M1-D1: the panel's «Mass» through a replay, as the app reads it: M until the supernova is shown, M - M_unb from then on while ringed.
import json,glob,sys,re
exec(open('milestones/m1/tasks/M1-D1_probe/readings.py').read().split("def rows")[0])
RING={'core_collapse','supernova','neutron_star','black_hole'}; ex=False; last=None
for p in sorted(glob.glob(sys.argv[1]+'/*.observers.json')):
    j=json.load(open(p)); w=j['watch']; o=max(w['tracker']['objects'],key=lambda o:float(o['mass'])); s=[x for x in w['stages'] if x['id']==o['id']][0]['shown']
    ex=(ex or s=='supernova') and s in RING; M,u=float(o['mass']),float(o['unbound']); h=M-u if ex else M
    print(j['step'],f"t {float(j['sim_time']):.2f}" if 'sim_time' in j else '',s,f"objects {len(w['tracker']['objects'])} M {M:.0f} unb {u:.0f} today {suns(M):.2f} now {suns(h):.2f} Suns", '' if last is None else f"move {100*(h/last-1):+.1f} % (today {100*(M/lM-1):+.1f} %)"); last,lM=h,M
