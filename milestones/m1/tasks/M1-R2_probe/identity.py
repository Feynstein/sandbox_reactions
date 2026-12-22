from draw import *
o=run([job("id","young",0,0.0,800,800,800,ss=1,exposure=1.0,M=0.0)])["id"]
mine=bloom(o,1)
game=np.asarray(Image.open("glow_young15/frames/f_15001.png").convert("RGB")).astype(float)/255
h=C["young"][1]
for name,sl in (("disk r<=28",(slice(372,429),slice(372,428))),("whole",(slice(None),slice(None)))):
    d=np.abs(mine[sl]-game[sl])*255; print(name,"mean abs diff /255:",d.mean().round(2),"99th pct:",np.percentile(d,99).round(1))
to_img(np.concatenate([game[300:500,300:500],mine[300:500,300:500]],1)).resize((800,400),Image.NEAREST).save("identity.png")
