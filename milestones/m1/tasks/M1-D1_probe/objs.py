# M1-D1: each kept snapshot's objects: id, stage, mass, unbound, radius, centre, L.
import json,glob,sys
for p in sorted(glob.glob(sys.argv[1]+'/*.observers.json')):
    d=json.load(open(p)); f=float
    o=d['watch']['tracker']['objects']
    print(d['step'],' | '.join(f"#{x['id']} M={f(x['mass']):.0f} unb={f(x['unbound']):.0f} R={f(x['radius']):.0f} c={[round(f(c)) for c in x['centre']]} vr={f(x['v_r']):.2f} L={f(x['luminosity']):.0f}" for x in o))
