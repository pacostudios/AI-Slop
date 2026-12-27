# python tunecheck.py <tune.wav> <preview.mp3> : measures a loop and saves it twice in a row to hear the seam
import sys,wave,av,numpy as np
w=wave.open(sys.argv[1]); R=44100; x=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2)/32768; m=x.mean(1); L=len(x)-int(.06*R)
f=np.abs(np.fft.rfft(m))**2; fr=np.fft.rfftfreq(len(m),1/R); print('energy',[(a,round(float(f[(fr>=a)&(fr<z)].sum()/f.sum()),3)) for a,z in ((20,120),(120,400),(400,1500),(1500,6000),(6000,20000))])
print('eighths dB',[round(20*np.log10(np.sqrt((q**2).mean())),1) for q in np.array_split(m[:L],8)],'peak',np.abs(x).max().round(2),'mono/stereo',round(float(np.sqrt((m**2).mean())/np.sqrt((x**2).mean())),2))
y=np.concatenate([x[:L],x[:L]]).T.astype(np.float32); y*=.97/np.abs(y).max()
o=av.open(sys.argv[2],'w'); a=o.add_stream('libmp3lame',rate=R); a.bit_rate=256000; a.layout='stereo'; a.format='fltp'
for k in range(0,y.shape[1],1152):
    g=av.AudioFrame.from_ndarray(np.ascontiguousarray(y[:,k:k+1152]),format='fltp',layout='stereo'); g.sample_rate=R; g.pts=k; o.mux(a.encode(g))
o.mux(a.encode(None)); o.close(); print(round(y.shape[1]/R,1),'s preview')
