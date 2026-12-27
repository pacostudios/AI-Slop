# Line 10 of story 29: the engine line again, slower and lower each time, like an empty battery.
from reel import *
import numpy as np
d=ROOT/'stories/29-santa-honda/voice'; g=lambda n:(sorted(d.glob(f'line{n:02d}.wav')) or sorted((m.WORK/'29-santa-honda/voice').glob(f'line{n:02d}-*.wav')))[0]
def env(x): h=int(.05*m.RATE); return ' '.join(str(int(99*np.sqrt((x[i:i+h]**2).mean())/.3)) for i in range(0,len(x),h))
for n in (1,6,10): print(n,env(m.read_audio(g(n))))
x=m.trim(m.read_audio(g(6))).astype(np.float64); h=int(.02*m.RATE); e=np.convolve(np.abs(x),np.ones(h)/h,'same'); on=e>.16*e.max(); c=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); G=[]
for a,b in zip(c[::2],c[1::2]):
    if G and a-G[-1][1]<.06*m.RATE: G[-1][1]=b
    else: G.append([a,b])
G=sorted(sorted(G,key=lambda q:q[0]-q[1])[:3]); out=[]
for k,(a,b) in enumerate(G):
    q=x[max(0,a-int(.04*m.RATE)):b+int(.09*m.RATE)]; s=(.94,.86,.74)[k]; at=np.arange(0,len(q)-1,1/1)[:0]; pos=np.cumsum(np.linspace(s,s*(.98,.95,.8)[k],int(len(q)/s*1.3))); q=np.interp(pos[pos<len(q)-1],np.arange(len(q)),q)*(1,.85,.7)[k]; f=int(.02*m.RATE); q[-f:]*=np.linspace(1,0,f); out+=[q,np.zeros(int((.16,.24,.05)[k]*m.RATE))]
y=np.concatenate(out); d.mkdir(exist_ok=True); m.write_wav(d/'line10.wav',y.astype(np.float32)); print('new line 10',round(len(y)/m.RATE,2),'s',env(y))
