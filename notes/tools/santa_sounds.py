# Sounds of story 29, all made here. Run after the voices are recorded.
from reel import *
import numpy as np
from scipy.signal import butter,sosfilt
sys.path.insert(0,str(ROOT/'notes/tools')); import tunes
SR=m.RATE; O=ROOT/'stories/29-santa-honda/sounds'; O.mkdir(exist_ok=True); rng=np.random.default_rng(4)
T=lambda s:np.arange(int(SR*s))/SR
def bp(x,a,b): return sosfilt(butter(3,[a,b],'band',fs=SR,output='sos'),x)
def save(n,x): x=np.asarray(x,np.float64); x=x/np.abs(x).max()*.9; q=int(.004*SR); x[:q]*=np.linspace(0,1,q); x[-q:]*=np.linspace(1,0,q); m.write_wav(O/(n+'.wav'),x.astype(np.float32)); print(n,round(len(x)/SR,2),'s')
def motor(rev,rough=.5): # rev: turns per second over time -> four strokes, a growl and a hiss
    p=np.cumsum(rev)/SR; x=sum(np.sin(2*np.pi*p*k+k)*a for k,a in ((1,.7),(2,1),(3,.5),(4,.65),(6,.35),(8,.25))); x*=1+rough*np.sin(2*np.pi*p*.5); return np.tanh(1.8*x)+.25*bp(rng.normal(size=len(x)),200,2600)*(1+np.sin(2*np.pi*p))
s=W.top(29,'x','phonk',[0,5]); s['lines']=[{"by":b,"text":x,"tone":o.split()} for b,x,e,k,o in W.LINES[29]]
clips=m.make_voice(s,ROOT/'stories/29-santa-honda',m.WORK/'29-santa-honda',saved=True)
def shouts(x,n=3): # where each "ho" begins and ends
    e=np.convolve(np.abs(x),np.ones(int(.03*SR))/int(.03*SR),'same'); on=e>.16*e.max(); d=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); g=[list(q) for q in zip(d[::2],d[1::2])]; r=[]
    for a,b in g:
        if r and a-r[-1][1]<.06*SR: r[-1][1]=b
        else: r.append([a,b])
    return sorted(sorted(r,key=lambda q:-(q[1]-q[0]))[:n])
for name,i,fade in (('starter',5,0),('stall',9,1)): # the engine coughs exactly under each word
    x=clips[i]; y=np.zeros(len(x)+int(.35*SR)); H=shouts(x); print(name,[(round(a/SR,2),round(b/SR,2)) for a,b in H])
    for k,(a,b) in enumerate(H):
        d=min(.62,max(.3,(b-a)/SR+.12)); t=T(d); rev=(20+10*np.sin(np.pi*t/d)*(1-.2*k*fade))*(1-.35*t/d); z=motor(rev,.8)*np.sin(np.pi*np.clip(t/d,0,1))**.6*(.55+.45*(np.sin(2*np.pi*11*t)>0)); q=min(len(z),len(y)-a); y[a:a+q]+=z[:q]
    save(name,y)
t=T(3.1); rev=30+130*np.clip(t/.55,0,1)**.7; rev=np.where(t>.8,95+75*np.clip((t-.8)/.8,0,1),rev); rev=np.where(t>1.75,100+80*np.clip((t-1.75)/1.2,0,1),rev); save('engine',motor(rev,.45)*np.minimum(1,t*25)*np.minimum(1,(3.1-t)*2.2))
t=T(1.5); f=880+140*np.sin(2*np.pi*3.1*t)+60*np.sin(2*np.pi*17*t); p=2*np.pi*np.cumsum(f)/SR; save('skid',(np.tanh(2*(np.sin(p)+.6*np.sin(1.51*p)+.35*np.sin(2.02*p)))*.5+.7*bp(rng.normal(size=len(t)),900,4200))*np.minimum(1,t*14)*np.minimum(1,(1.5-t)*3))
t=T(.42); save('thup',np.sin(2*np.pi*(70*t+5*(1-np.exp(-t*30))))*np.exp(-t*11)+.5*bp(rng.normal(size=len(t)),300,2500)*np.exp(-t*24))
t=T(.42); save('beep',np.sin(2*np.pi*1980*t)*((t<.09)|((t>.17)&(t<.26))))
t=T(.5); save('wrong',np.tanh(3*np.sin(2*np.pi*(185-50*t)*t))*np.exp(-t*7))
t=T(.3); c=bp(rng.normal(size=len(t)),1500,9000); save('click',c*np.exp(-t*90)+.8*np.roll(c,int(.09*SR))*np.exp(-np.clip(t-.09,0,1)*70)*(t>.09))
t=T(.7); save('plop',np.convolve(rng.normal(size=len(t)),np.ones(70)/70,'same')*6*np.exp(-t*9)+np.sin(2*np.pi*(60*t+2*(1-np.exp(-t*25))))*np.exp(-t*9))
t=T(.9); save('window',(np.sin(2*np.pi*(210+60*t)*t)+.6*bp(rng.normal(size=len(t)),400,1800))*np.minimum(1,t*20)*np.minimum(1,(.9-t)*20))
# a small music box that runs down when Santa stops smiling
D=[len(c)/SR for c in clips]; end=float(sys.argv[1]) if len(sys.argv)>1 else 9.0; N=[72,76,79,84,83,79,81,77,79,76,72,74,76,79,74,71,72,76,79,84,88,84,81,86,83,79,76,74,72,79,76,72]; y=np.zeros(int(SR*(end+1.5))); at,k=.05,0
while at<end:
    slow=max(0,(at-(end-2.2))/2.2); mm=N[k%32]-7-slow*2.2; f=440*2**((mm-69)/12); t=T(1.3); z=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*9)+.25*np.sin(2*np.pi*f*5.8*t)*np.exp(-t*20))*np.exp(-t*3.6); i=int(at*SR); y[i:i+len(z)]+=z[:len(y)-i]*(1 if k%4 else 1.2)*(1-.55*slow)
    if k%4==0: f/=2; z=np.sin(2*np.pi*f*t)*np.exp(-t*2.6)*.6; y[i:i+len(z)]+=z[:len(y)-i]
    at+=.2+.42*slow**1.6; k+=1
save('musicbox',y)
# the phonk again, with Santa's own HO in place of HUS
x=clips[0].astype(np.float64); H=[x[a:b] for a,b in shouts(x)]; real=tunes.shouts(); L0=len(real[0]); print('ho',[round(len(q)/SR,2) for q in H],'hus',[round(len(q)/tunes.R,2) for q in real])
def fit(q): q=np.interp(np.arange(0,len(q),SR/tunes.R),np.arange(len(q)),q)[:int(.3*tunes.R)]; q=q/np.abs(q).max()*np.abs(real[0]).max(); e=int(.05*tunes.R); q[-e:]*=np.linspace(1,0,e); return q
H=[fit(q) for q in H]; tunes.shouts=lambda:H; tunes.phonk().save(ROOT/'assets/audio/tunes/phonk-ho.wav'); print('phonk-ho saved')
