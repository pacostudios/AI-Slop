# Two small music-box pieces of story 30: "lonely" (minor, slow) and "hope" (rises until the bell). Lengths in seconds as arguments.
from reel import *
import numpy as np
SR=m.RATE; O=ROOT/'stories/30-school-walks-2/sounds'; O.mkdir(parents=True,exist_ok=True)
def box(f,d): t=np.arange(int(SR*d))/SR; return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*9)+.2*np.sin(2*np.pi*f*5.8*t)*np.exp(-t*20))*np.exp(-t*2.8)
def play(name,notes,bass,step,end,grow):
    y=np.zeros(int(SR*(end+2)))
    def add(at,midi,g,d=1.9):
        z=box(440*2**((midi-69)/12),d)*g; i=int(at*SR); z=z[:max(0,len(y)-i)]; y[i:i+len(z)]+=z
    k=0
    while k*step<end:
        g=(.55+.45*k*step/end) if grow else 1; n=notes[k%len(notes)]
        if n: add(k*step,n,g)
        if k%4==0: add(k*step,bass[k//4%len(bass)],.7*g,2.6)
        k+=1
    q=int(SR*1.5); y[-q:]*=np.linspace(1,0,q); y=y/np.abs(y).max()*.8; m.write_wav(O/f'{name}.wav',y.astype(np.float32)); print(name,round(len(y)/SR,1),'s')
a,b=(float(x) for x in (sys.argv[1:3] or (11.4,2.9)))
play('lonely',[76,0,72,71,69,0,72,0,74,0,71,69,68,0,64,0,69,0,72,76,81,0,79,0,77,76,74,71,72,0,69,0],[57,53,50,52,57,53,50,57],.34,a,False)
play('hope',[72,76,79,76,74,77,81,77,76,79,84,79,79,83,86,91],[60,57,65,67],.24,b,True)
