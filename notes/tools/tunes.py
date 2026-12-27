# Funny background loops, composed and played by this script. Own music, no samples.  python tunes.py <output folder>
import sys,wave,numpy as np
from pathlib import Path
from scipy.signal import butter,sosfilt
R=44100; rng=np.random.default_rng(5); T=lambda n:np.arange(n)/R; F=lambda m:440*2**((m-69)/12)
def lp(x,f,k='low'): return sosfilt(butter(2,f,k,fs=R,output='sos'),x)
def string(m,d,bright=.5,ring=.996):   # plucked string
    n=int(d*R); f=F(m); p=int(R/f); b=rng.uniform(-1,1,p); b=lp(np.tile(b,3),900+6500*bright)[-p:]; b-=b.mean(); out=[]
    while len(out)*p<n*1.1+p: out.append(b); b=ring*.5*(b+np.roll(b,1))
    x=np.concatenate(out); x=np.interp(np.arange(n)*(f*(p+.5)/R),np.arange(len(x)),x); return x*np.minimum(1,(n-np.arange(n))/300)/np.abs(x).max()
def pizz(m,d=.45): x=string(m,d,.35,.985); return x*np.exp(-T(len(x))*7)
def uke(m,d=.6): return string(m,d,.55,.993)*np.exp(-T(int(d*R))*3.2)
def env(n,a=.012,r=.05): e=np.minimum(1,np.arange(n)/(a*R)); return e*np.minimum(1,(n-np.arange(n))/(r*R))
def tone(m,d,h,vib=.0,slide=0,a=.012,r=.05):
    n=int(d*R); t=T(n); f=F(m)*2**((slide*np.exp(-t*28)+vib*np.sin(2*np.pi*5.6*t)*np.clip((t-.12)*6,0,1))/12); ph=2*np.pi*np.cumsum(f)/R
    return sum(w*np.sin(k*ph) for k,w in h.items())*env(n,a,r)
tuba=lambda m,d:lp(tone(m,d,{1:1,2:.55,3:.3,4:.14,5:.06},slide=-1,a=.018)*(.45+.55*np.exp(-T(int(d*R))*6)),900)
bassoon=lambda m,d:tone(m,d,{1:.5,2:1,3:.75,4:.32,5:.24,6:.12,7:.08},.12,-.7,.02)*.55
clar=lambda m,d:tone(m,d,{1:1,2:.06,3:.5,4:.05,5:.24,7:.12,9:.05},.15,-.5,.015)*.7
def horn(m,d): return np.tanh(tone(m,d,{k:1/k**.9 for k in range(1,11)},.22,-1.2,.012)*1.1)*.6
def whistle(m,d): x=tone(m,d,{1:1,2:.04},.28,-1.5,.03,.07); return x+lp(rng.normal(0,.05,len(x)),[1800,5000],'band')*env(len(x),.03,.07)
def xylo(m,d=.4): t=T(int(d*R)); return (np.sin(2*np.pi*F(m)*t)*np.exp(-t*13)+.35*np.sin(2*np.pi*F(m)*3.93*t)*np.exp(-t*32)+.12*np.sin(2*np.pi*F(m)*9.5*t)*np.exp(-t*60))
def block(f=950): t=T(int(.12*R)); return np.sin(2*np.pi*f*t)*np.exp(-t*55)+.4*np.sin(2*np.pi*f*1.51*t)*np.exp(-t*80)
def drum(f0,f1,d,noise=.15): t=T(int(d*R)); return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*30))/R)*np.exp(-t*4.5/d)+noise*lp(rng.normal(0,1,len(t)),[500,4500],'band')*np.exp(-t*70)
def shak(d=.06,f=6000): x=lp(rng.normal(0,1,int(d*R)),f,'high'); return x*np.exp(-T(len(x))*4/d)
def clap(): 
    x=np.zeros(int(.18*R)); 
    for s in (0,.011,.023): i=int(s*R); q=len(x)-i; x[i:]+=lp(rng.normal(0,1,q),[800,3800],'band')*np.exp(-T(q)*(70 if s<.02 else 26))
    return x
def boing(d=.45): t=T(int(d*R)); f=150+230*t/d+40*np.sin(2*np.pi*17*t)*np.exp(-t*3); return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*6)
class Song:
    def __init__(s,bpm,beats): s.b=60/bpm; s.n=int(round(beats*s.b*R)); s.x=np.zeros((s.n,2))
    def put(s,beat,x,vol=1,pan=0):   # everything wraps, so the loop has no seam
        i=(int(beat*s.b*R)+np.arange(len(x)))%s.n; a=(pan+1)*np.pi/4; np.add.at(s.x,(i,0),x*vol*np.cos(a)*1.41); np.add.at(s.x,(i,1),x*vol*np.sin(a)*1.41)
    def tune(s,inst,notes,vol,pan=0,at=0,gate=.85,up=0):
        for m,d in notes:
            if m is not None: s.put(at,inst(m+up,d*s.b*gate),vol,pan)
            at+=d
        return at
    def save(s,f):
        x=s.x.copy(); d=int(.031*R); rev=np.zeros_like(x)
        for g,ms,c in ((.16,31,0),(.13,43,1),(.09,67,0),(.08,83,1)): rev[:,c]+=g*np.roll(x.mean(1),int(ms*R/1000))
        x=x+rev; x-=x.mean(0); x*=.162/np.sqrt((x**2).mean()); x=np.tanh(x*.9)/.9; x*=.162/np.sqrt((x**2).mean()); x*=min(1,.98/np.abs(x).max()); x=np.concatenate([x,x[:int(.06*R)]])
        with wave.open(str(f),'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes())
        print(f.name,round(s.n/R,2),'s')
def tiptoe():   # someone sneaking around, but silly: plucked strings, bassoon, tuba, wood blocks
    s=Song(126,48); ch=[(48,[60,64,67]),(48,[60,64,67]),(43,[59,62,65]),(43,[59,62,65]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67]),(48,[60,64,67])]+[(41,[60,65,69]),(48,[60,64,67]),(50,[60,66,69]),(43,[59,62,65])]
    for i,(b,c) in enumerate(ch):
        s.put(i*4,tuba(b-12 if b>43 else b,.5*s.b),.8); s.put(i*4+2,tuba((b+7 if b<46 else b-5)-(12 if b+7>50 else 0),.5*s.b),.7)
        for q in (1,3): [s.put(i*4+q+.012*k,pizz(m),.34,-.35) for k,m in enumerate(c)]
        s.put(i*4+1,block(900),.22,.5); s.put(i*4+3,block(900),.22,.5); s.put(i*4+3.5,block(1250),.16,.6); [s.put(i*4+q/2,shak(),.05,-.6) for q in range(8)]
    e=.5; A=[(67,e),(None,e),(64,e),(None,e),(67,e),(68,e),(69,1),(67,e),(None,e),(64,e),(None,e),(60,1),(None,1),(65,e),(None,e),(62,e),(None,e),(65,e),(66,e),(67,1),(65,e),(None,e),(62,e),(None,e),(59,1),(None,1)]
    B=[(69,e),(71,e),(72,e),(69,e),(76,1),(72,1),(69,e),(65,e),(69,e),(72,e),(77,1.5),(None,.5),(74,e),(73,e),(74,e),(71,e),(67,e),(69,e),(71,e),(74,e),(72,1),(67,e),(67,e),(72,1),(None,1)]
    C=[(77,e),(77,e),(76,e),(77,e),(81,1),(77,1),(76,e),(76,e),(75,e),(76,e),(79,1),(76,1),(74,e),(73,e),(74,e),(76,e),(78,1),(81,1),(79,e),(None,e),(71,e),(None,e),(67,1),(None,1)]
    s.tune(bassoon,A,.42,.2,0,.6,-12); s.tune(lambda m,d:pizz(m),A,.5,.2,0); s.tune(lambda m,d:pizz(m),B,.6,.15,16); s.tune(clar,B,.2,.35,16,.55); s.tune(lambda m,d:xylo(m),C,.36,.3,32); s.tune(bassoon,C,.3,-.2,32,.5,-24)
    s.put(14.9,boing(),.3,-.3); return s
def street():   # Kerala street chase: hand drums in six, claps, a cheeky horn
    s=Song(138,48); P=60  # one beat = three small steps
    for b in range(48):
        s.put(b,drum(150,62,.32),.75 if b%2==0 else .4); s.put(b+2/3,drum(330,215,.13,.5),.42,.25); s.put(b+1/3,drum(420,300,.08,.6),.2,-.3)
        if b%2: s.put(b,clap(),.2,-.2); s.put(b,drum(360,235,.16,.6),.45,.2)
        if b%8==7: [s.put(b+q/6,drum(300+40*q,210+20*q,.1,.6),.4,-.4+.15*q) for q in range(6)]
        s.put(b,shak(.05,7000),.09,.6); s.put(b+2/3,shak(.05,7000),.06,.6)
        r=[48,48,48,48,53,55,48,48][b%8] if b<32 else [53,48,50,55][b//4%4]; s.put(b,tuba(r-12 if r>50 else r,.6*s.b),.55); s.put(b+2/3,tuba((r-12 if r>50 else r)+(7 if r<50 else 0),.25*s.b),.35)
    t=1/3; A=[(72,2*t),(72,t),(76,2*t),(72,t),(79,1),(76,1),(77,t),(76,t),(74,t),(72,2*t),(71,t),(72,1),(None,1)]; A2=A[:8]+[(79,t),(77,t),(76,t),(74,2*t),(71,t),(72,1),(None,1)]
    A2=[(72,2*t),(72,t),(76,2*t),(72,t),(79,1),(81,1),(79,t),(77,t),(76,t),(74,2*t),(71,t),(72,1),(None,1)]
    B=[(81,2*t),(81,t),(79,t),(77,t),(76,t),(77,1),(None,1),(79,2*t),(79,t),(77,t),(76,t),(74,t),(76,1),(None,1),(77,2*t),(77,t),(76,t),(74,t),(72,t),(74,1),(78,1),(79,t),(79,t),(79,t),(83,2*t),(81,t),(79,1),(None,1)]
    a=s.tune(horn,A,.3,.15,0,.75); a=s.tune(horn,A2,.3,.15,a,.75); s.tune(horn,A,.3,.15,16,.75); s.tune(horn,A2,.3,.15,24,.75); s.tune(clar,A,.22,-.35,16,.7,-12); s.tune(lambda m,d:xylo(m),A2,.22,-.4,24); s.tune(horn,B,.3,.1,32,.75); s.tune(lambda m,d:xylo(m),B,.2,-.4,32); return s
def ukulele():   # sunny and playful: ukulele, whistle, claps
    s=Song(128,48); C,Am,Fm,G,D=[67,60,64,72],[69,60,64,69],[69,60,65,69],[67,62,67,71],[69,62,66,69]; ch=[C,Am,Fm,G,C,Am,Fm,G]+[Fm,C,D,G]; ba=[48,45,41,43,48,45,41,43,41,48,50,43]
    for i,(c,b) in enumerate(zip(ch,ba)):
        for q,v,u in ((0,.42,0),(1,.36,0),(1.5,.26,1),(2.5,.3,1),(3,.38,0),(3.5,.26,1)): [s.put(i*4+q+.03*k,uke(m,.42),v*.62,-.3) for k,m in enumerate(c[::-1] if u else c)]
        s.put(i*4,tuba(b,.7*s.b),.55); s.put(i*4+2,tuba(b+(7 if b<46 else -5),.6*s.b),.45); s.put(i*4,drum(130,55,.25),.5); s.put(i*4+2,drum(130,55,.25),.4)
        for q in (1,3): s.put(i*4+q,clap(),.2,.3)
        [s.put(i*4+q/2+(.06 if q%2 else 0),shak(.05),.05+.03*(q%2),.6) for q in range(8)]
    e=.5; W=[(76,e),(79,e),(None,e),(79,e),(81,e),(79,e),(76,1),(72,e),(74,e),(76,e),(72,e),(69,1),(None,1),(69,e),(72,e),(None,e),(72,e),(74,e),(72,e),(69,1),(71,e),(74,e),(79,e),(77,e),(74,1),(None,1)]
    W2=W[:20]+[(79,e),(77,e),(74,e),(71,e),(67,1),(None,1)]; X=[(81,1),(81,e),(79,e),(77,1),(81,1),(79,1),(79,e),(77,e),(76,1),(None,1),(78,e),(78,e),(76,e),(78,e),(81,1),(78,1),(79,e),(None,e),(79,e),(None,e),(79,1),(None,1)]
    s.tune(whistle,W,.3,.2,0,.8,12); s.tune(whistle,W2,.3,.2,16,.8,12); s.tune(lambda m,d:xylo(m),W2,.22,-.3,16,.8); s.tune(whistle,X,.28,.2,32,.8,12); s.tune(lambda m,d:xylo(m),X,.26,-.3,32); return s
def shouts():   # the channel's own HUS recording, cut into single shouts
    import av
    f=next(p for p in (Path('assets/audio/hus-hus-hus.mp3'),Path(__file__).resolve().parent.parent/'Roblox-Video-Setup/assets/audio/hus-hus-hus.mp3') if p.is_file()); c=av.open(str(f)); q=av.AudioResampler('flt','mono',R)
    x=np.concatenate([g.to_ndarray().ravel() for h in c.decode(audio=0) for g in q.resample(h)]).astype(float); h=R//100; e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); e/=e.max()
    on=[i for i in range(3,len(e)) if e[i]>.45 and e[max(0,i-14):i-2].max()<.45]; out=[]; on=[i for k,i in enumerate(on) if k==0 or i-on[k-1]>5]
    for i,z in zip(on,on[1:]+[len(e)]): y=x[max(0,i-3)*h:min(z-4,i+22)*h]; out.append(y/np.abs(y).max()*np.minimum(1,(len(y)-np.arange(len(y)))/900))
    return out
def bell(m,d,v=1):   # cowbell, the sound of phonk
    t=T(int(.42*R)); f=F(m); x=np.sign(np.sin(2*np.pi*f*t))+.8*np.sign(np.sin(2*np.pi*f*1.482*t)); x=lp(x,[f*.8,min(9000,f*7)],'band'); return np.tanh(x*(np.exp(-t*9)+.5*np.exp(-t*45))*2.2)*np.exp(-t*2.5)*v
def sub(m,d,to=None):   # long distorted 808 bass
    n=int(d*R); t=T(n); f=F(m)*(1+1.6*np.exp(-t*42)); f=f*(F(to)/F(m))**np.clip((t/d-.6)/.3,0,1) if to else f; x=np.sin(2*np.pi*np.cumsum(f)/R); return lp(np.tanh(x*4.2*np.exp(-t*1.1)),2600)*env(n,.002,.03)
def choir(m,d):
    n=int(d*R); t=T(n); x=sum(np.mod(F(m)*k*t+j,1)-.5 for k,j in ((1,.1),(1.006,.4),(.994,.7),(2.003,.2))); return (lp(x,[500,900],'band')+.7*lp(x,[950,1400],'band')+.5*lp(x,420))*env(n,.12,.25)
def phonk():   # HUS HUS HUS phonk, dark and strong, for giants and big fights
    s=Song(150,64); S=shouts(); print('shouts',len(S)); full=lambda b:b<32 or b>=48
    A=[77,0,77,80,0,77,0,75,77,0,73,0,72,0,73,75]; B=[77,0,77,80,0,84,0,82,80,0,77,0,75,0,72,72]; C=[77,77,0,77,80,0,82,0,84,0,82,80,77,0,75,76]
    for k,P in enumerate((A,B,A,C,None,None,A,C)):
        if P:
            for i,m in enumerate(P):
                if m: s.put(k*8+i/2,bell(m,0),.42,.12); s.put(k*8+i/2,bell(m-12,0),.16,-.25); k>=6 and s.put(k*8+i/2,bell(m+12,0),.09,.4)
    for b in range(0,64,8):
        r=[29,29,25,24][b//8%4]
        for q,d,m,to in ((0,1.4,r,None),(1.5,1.3,r,None),(3,.9,r+12,r),(4,1.4,r,None),(5.5,1.4,r,None),(7,.9,r+(3 if r==29 else 0),None)):
            if full(b): s.put(b+q,sub(m,d*s.b,to),.3)
            elif q in (0,4): s.put(b+q,sub(m,3*s.b),.24)
        for m in (r+24,r+31,r+36): s.put(b,choir(m,7.8*s.b),.2 if full(b) else .42,(-.5,.5,0)[(m-r-24)%3])
    for b in range(64):
        if full(b):
            if b%4 in (0,): s.put(b,drum(190,52,.24,.5),.8); s.put(b+1.5,drum(190,52,.2,.5),.7); s.put(b+2.75,drum(190,48,.2,.3),.7)
            if b%4==2: s.put(b,clap(),.75); s.put(b,drum(260,170,.16,1.3),.55)
            for q in ((0,.25,.5,.75) if b%8==7 else (0,.5)): s.put(b+q,shak(.045,7500),.17,.35)
            if b%2: s.put(b+.5,shak(.2,6500),.11,-.35)
        elif b%4==0: s.put(b,drum(150,42,.5,.3),.9)
        if b>=44 and b<48: [s.put(b+q/4,clap(),.18+.1*(b-44)+.03*q) for q in range(4)]
    def hus(b,i,v,low=.8):
        x=S[i%len(S)]; s.put(b,np.tanh(x*2.4),.62*v); y=np.interp(np.arange(0,len(x)-1,low),np.arange(len(x)),x); s.put(b+.02,np.tanh(y*2.2),.45*v,-.55); z=np.interp(np.arange(0,len(x)-1,1.18),np.arange(len(x)),x); s.put(b+.035,z,.3*v,.6)
    for b in range(0,64,8):
        for i,q in enumerate((6,6.5,7)): hus(b+q,i,1)
        if not full(b):
            for i,q in enumerate((0,.5,1,4,4.5,5)): hus(b+q,i,1.1,.7)
    t=T(int(4*s.b*R)); s.put(44,lp(rng.normal(0,1,len(t)),[900,7000],'band')*(t/t[-1])**2.2,.3)
    for b in (0,48): t=T(int(1.6*R)); s.put(b,lp(rng.normal(0,1,len(t)),2500,'high')*np.exp(-t*3.2),.24)
    return s
if __name__=='__main__':
    o=Path(sys.argv[1]); o.mkdir(parents=True,exist_ok=True)
    for f in [g for g in (tiptoe,street,ukulele,phonk) if len(sys.argv)<3 or g.__name__ in sys.argv[2:]]: f().save(o/(f.__name__+'.wav'))
