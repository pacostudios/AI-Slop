import av,sys,numpy as np; from PIL import Image,ImageDraw
f,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); c=av.open(f); v=c.streams.video[0]; a=c.streams.audio[0]; D=float(c.duration/1e6); print(v.width,v.height,v.average_rate,round(D,2),'s',a.rate)
x=np.concatenate([k.to_ndarray() if k.to_ndarray().ndim==2 else k.to_ndarray()[None] for k in c.decode(a)],1); x=x.mean(0) if x.shape[0]>1 else x[0]; r=a.rate//2
print('peak',round(float(np.abs(x).max()),3),'loud per half second:',' '.join(str(int(round(20*np.log10(np.sqrt((x[i:i+r]**2).mean())+1e-6)))) for i in range(0,len(x),r)))
W=190; H=338; C=10; S=Image.new('RGB',(C*W,-(-n//C)*H)); c=av.open(f)
for i in range(n):
    t=(i+.5)*D/n; c.seek(int(t*1e6)); fr=next((q for q in c.decode(video=0) if q.time>=t-.02),None)
    if fr: S.paste(fr.to_image().resize((W,H)),(i%C*W,i//C*H)); ImageDraw.Draw(S).text((i%C*W+4,i//C*H+3),f'{t:.1f}',fill='yellow')
S.save(out,quality=88)
