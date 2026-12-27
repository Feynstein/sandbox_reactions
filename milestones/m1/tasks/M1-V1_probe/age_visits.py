"""Reads one life dumped by SR_AGE_DUMP and lists every visit of a stage as age.rs `tally` cuts it, with its median pace, its
worst reading and the readings over 10 x. Usage: python3 -I age_visits.py <case.csv> [from_step to_step], under a second."""
import csv, sys
S = [dict(step=int(r['step']), t=float(r['sim_time']), id=r['id'], stage=r['stage'], banked=r['banked'], age=float(r['age_years']),
          x=float(r['x_h_c']), k=float(r['burn_clock'])) for r in csv.DictReader(open(sys.argv[1]))]
end = next((i for i, s in enumerate(S) if s['stage'] == 'core_collapse'), len(S))
def median(v):
    v = sorted(v); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
visits, open_ = [], {}
for a, b in zip(S[:end], S[1:end]):
    if a['id'] != b['id']:
        open_ = {}; continue
    if b['age'] > a['age']:
        open_ = {k: v for k, v in open_.items() if k == a['banked']}
    dt = b['t'] - a['t']
    if dt <= 0: continue
    v = open_.get(a['banked'])
    if v is None:
        v = dict(stage=a['banked'], shown=set(), rows=[]); visits.append(v); open_[a['banked']] = v
    v['shown'].add(a['stage'])
    v['rows'].append((b['step'], (b['age'] - a['age']) / dt, a['k'] > 1, b['x'], b['age'] - a['age'], b['age']))
over = 0
for v in visits:
    pos = [r[1] for r in v['rows'] if r[1] > 0]
    if len(v['rows']) < 8 or not pos: continue
    m = median(pos); free = [r for r in v['rows'] if not r[2]]
    bad = [r for r in free if r[1] > 10 * m]; over += len(bad)
    w = max(free, key=lambda r: r[1], default=None)
    if w: print(f"{v['stage']:14} steps {v['rows'][0][0]}-{v['rows'][-1][0]} n={len(v['rows'])} positive={len(pos)} median={m:.4e} worst={w[1]:.4e} ({w[1]/m:.2f} x) at {w[0]} over10={len(bad)} {[r[0] for r in bad][:12]} shown={sorted(v['shown'])}")
print('readings over 10 x, before core_collapse:', over)
if len(sys.argv) > 3:
    lo, hi = int(sys.argv[2]), int(sys.argv[3])
    for a, b in zip(S, S[1:]):
        if lo <= b['step'] <= hi and b['t'] > a['t']:
            print(f"{b['step']} t={b['t']:.3f} shown={a['stage']} clock={a['banked']} k={a['k']:.3g} X_H,c={b['x']:.5f} +{b['age']-a['age']:.3e} yr pace={(b['age']-a['age'])/(b['t']-a['t']):.3e} share={(b['age']-a['age'])/b['age']*100:.3f}%")
