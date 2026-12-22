# The contract's blackbody table and Glow dimming (m0_contrat.md 1.11).
import sys, numpy as np
from common_r2 import l2s
def lobe(l,a,b,g,d): return a*np.exp(-0.5*((l-b)*np.where(l<b,g,d))**2)
L=np.arange(380,781,5.0)
X=lobe(L,0.362,442.0,0.0624,0.0374)+lobe(L,1.056,599.8,0.0264,0.0323)+lobe(L,-0.065,501.1,0.0490,0.0382)
Y=lobe(L,0.821,568.8,0.0213,0.0247)+lobe(L,0.286,530.9,0.0613,0.0322)
Z=lobe(L,1.217,437.0,0.0845,0.0278)+lobe(L,0.681,459.0,0.0385,0.0725)
def planck(T): return 1.0/(L**5*np.expm1(np.minimum(1.438777e7/(L*T),700)))
M=np.array([[3.2406,-1.5372,-0.4986],[-0.9689,1.8758,0.0415],[0.0557,-0.2040,1.0570]])
bb=[]
for i in range(512):
    T=1000*40**(i/511); B=planck(T); c=np.clip(M@[(B*X).sum(),(B*Y).sum(),(B*Z).sum()],0,None); bb.append(list(l2s(c/c.max()))+[0])
np.array(bb,"<f4").tofile("lensdata/bb.bin")
def dim(S):
    lt=np.linspace(np.log10(3000),11,1024); Yf=lambda T:(planck(T)*Y).sum()
    if S<=3000: return np.ones(1024,"<f4")
    beta=1e-4; x=np.array([Yf(10**t)/Yf(S) for t in lt])
    return np.clip(np.arcsinh(x/beta)/np.arcsinh(1/beta),0,1).astype("<f4")
for S in (3000,1e6): dim(S).tofile(f"lensdata/dim_{int(S)}.bin")
