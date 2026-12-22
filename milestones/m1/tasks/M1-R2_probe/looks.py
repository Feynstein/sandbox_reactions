from draw import *
m1,m2=C["young"][1]["m"], C["natural"][1]["m"]
cols=[("young",m1,f"hole {m1:,.0f} sb · its disk (hand-spun)"),
      ("young",2*m1,f"same gas, hole made 2x heavier\n(what-if, {2*m1:,.0f} sb)"),
      ("natural",m2,f"hole {m2:,.0f} sb · the disk a 1 % spin\nat the drop left by itself")]
jobs=[]
for i,(k,m,_) in enumerate(cols):
    jobs.append(job(f"A{i}",k,m,0.0,80,576,576))
    jobs.append(job(f"B{i}",k,m,75.0,72,576,448,centre=(0,-6)))
    jobs.append(job(f"F{i}",k,0,0.0,200,800,800,ss=1,exposure=1.0,M=0.0))     # the game as today
    jobs.append(job(f"I{i}",k,m,75.0,50,320,190))                             # the tilted window
o=run(jobs)
def strip(tiles,path,title):
    w=sum(t.width for t in tiles)+8*(len(tiles)-1); out=Image.new("RGB",(w,tiles[0].height+34),(40,40,40))
    label(out,title); x=0
    for t in tiles: out.paste(t,(x,34)); x+=t.width+8
    out.save(path); print(path,out.size)
a=[label(to_img(bloom(o[f"A{i}"],576/80)),c[2]) for i,c in enumerate(cols)]
strip(a,"A_above.png","Look A · from above, the light bent (80 cells across)")
b=[label(to_img(bloom(o[f"B{i}"],576/72)),c[2]) for i,c in enumerate(cols)]
strip(b,"B_tilted.png","Look B · tilted 75° from straight above (72 cells across)")
tiles=[]
for i,c in enumerate(cols):
    main=to_img(bloom(o[f"F{i}"],800/200)).resize((576,576),Image.LANCZOS)
    ins=to_img(bloom(o[f"I{i}"],320/50)).resize((320,190),Image.LANCZOS)
    ImageDraw.Draw(main).rectangle((576-320-10,576-190-10,576-9,576-9),outline=(150,150,150),width=1)
    main.paste(ins,(576-320-9,576-190-9)); tiles.append(label(main,c[2]))
strip(tiles,"C_window.png","Look C · the world as today (200 cells across), with a tilted window on the hole (50 cells)")
