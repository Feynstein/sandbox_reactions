import json,sys
KEYS=["A run","run:encode","run:submit","read:latch.run:wait","read:latch.run:copy","B warnings","C read_dt","D booked","read:booking.readback:wait","read:booking.readback:copy","booked:sum","booked:free","fix:wait","fix:sum","E summarise","summary:wait","summary:decode","F ledger","G watch"]
for p in sys.argv[1:]:
    rows=[json.loads(l) for l in open(p)][1:]   # the first row holds the start-up
    if not rows: print(p,"no rows"); continue
    st=sum(r["steps"] for r in rows); fr=sum(r["frames"] for r in rows); on=sum(r["one_step"] for r in rows); w=sum(r["wall_ms"] for r in rows)
    print(f"{p.split('/')[-1]}: steps {st} frames {fr} one-step {on} stage {rows[-1]['stage']} box {rows[-1]['box']} wall {w/st:.2f} ms/step, {w/fr:.1f} ms/frame")
    top=0
    for k in KEYS:
        v=sum(r["ms"].get(k,0) for r in rows); c=sum(r["calls"].get(k,0) for r in rows)
        if k[0] in "ABCDEFG" and k[1]==" ": top+=v
        print(f"   {'' if k[1]==' ' else '   '}{k:28s} {v/st:7.3f} ms/step {v/fr:8.2f} ms/frame  calls {c}")
    print(f"   rest {(w-top)/st:.3f} ms/step")
