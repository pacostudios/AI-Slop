# Puts new sound under a video that is already drawn: python newsound.py <story> <tune> <new file>   (run in Roblox-Video-Setup; the pictures are copied as they are)
import sys,re,av,numpy as np
from pathlib import Path
sys.path.insert(0,'app'); import make_video as m
name,tune,out=sys.argv[1:4]; d=m.ROOT/'stories'/name; s=m.load(d); s['tune']=tune; m.use_huss(s)
clips=m.make_voice(s,d,m.WORK/name,saved=True)
t=m.timeline([len(c)/m.RATE for c in clips],[float(l.get('pause',s['voice'].get('gap',.12))) for l in s['lines']])
for a,b in zip(s['lines'],t['lines']):
    if a.get('chant'): b['hits']=m.rhythm(a)
if s.get('outro'): t['card']=t['duration']-.6; t['duration']=t['card']+float(s['outro'].get('len',3))
x=m.mix(s,t,clips,d); x=x if x.ndim==2 else np.stack([x,x],1)
i=av.open(str(d/f'{name}.mp4')); v=i.streams.video[0]; w=float(v.duration*v.time_base); assert abs(w-t['duration'])<.1,(w,t['duration'])
o=av.open(out,'w',options={'movflags':'faststart'}); vo=o.add_stream_from_template(v); ao=o.add_stream('aac',rate=m.RATE); ao.bit_rate=192000; ao.layout='stereo'
for p in i.demux(v):
    if p.dts is not None: p.stream=vo; o.mux(p)
for k in range(0,len(x),1024):
    f=av.AudioFrame.from_ndarray(np.ascontiguousarray(x[k:k+1024].T.astype(np.float32)),format='fltp',layout='stereo'); f.sample_rate=m.RATE; f.pts=k; o.mux(ao.encode(f))
o.mux(ao.encode(None)); o.close(); print(tune,round(w,1),'s peak',round(float(np.abs(x).max()),2),'loudness',round(20*np.log10(np.sqrt((x**2).mean())),1))
