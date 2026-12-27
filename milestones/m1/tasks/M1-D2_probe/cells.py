# M1-D2: the 3 x 3 cells about the densest one, and what the cell is made of. usage: cells.py <dump>...
import json,struct,sys
import numpy as np
for p in sys.argv[1:]:
    b=np.memmap(p,'u1','r'); n=struct.unpack('<I',b[8:12].tobytes())[0]; h=json.loads(b[12:12+n].tobytes()); W,H=h['width'],h['height']
    c=np.frombuffer(b[12+n:12+n+56*W*H],'<f4').reshape(14,H,W); y,x=np.unravel_index(c[0].argmax(),(H,W)); q=np.s_[:,y-1:y+2,x-1:x+2]; d=c[q].astype(float)
    m=np.hypot(d[1],d[2]); print(h['step'],(int(x),int(y)),'M3x3 %.1f E3x3 %.0f'%(d[0].sum(),d[3].sum()),'X',dict(zip(h['channels'][4:],[float('%.5f'%v) for v in d[4:,1,1]])))
    for r in range(3): print('   sigma',np.round(d[0,r],1),' E/sigma',np.round((d[3]/d[0])[r],1),' kin',np.round((m**2/2/d[0]**2)[r],1),' x_n',np.round(d[13,r],3))
