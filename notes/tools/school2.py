# School Part 2: the question nobody asked.
from reel import *
R=Reel(30,'30-school-walks-2','ഈ നാട്ടിൽ സ്കൂൾ നടക്കും! ഭാഗം 2','phonk',[400,334]); GZ=294; X=400; FX,FZ=X+2.6,521.5; HX,HZ=X-7.6,516; D=R.D
def g(at,dur=.01,**k): return do(at,dur=dur,giant=k)
def w(at,dur,**k): return do(at,dur=dur,line=1,giant=k)
def sa(at,x,h,z,turn,size=0,**k): return do(at,prop="sandal",to=[x,h,z,turn],open=size,**k)
def hide(at,*n): return [do(at,q,show=False) for q in n]
three=("unni","appu","ammu"); off=do(0,"all",show=False)
sleep=dict(x=X,y=0,z=GZ,turn=0,sit=1,eyes=0,angry=0,lights=.35,mouth=.5,cane=0,stride=0,lean=0,talk=0,armL=0,armR=0,spread=.2,grab=0,bell=0,kids=0,kind=0,ride=0,lookX=0,lookY=0)
# 1 not over: the school wakes and swallows them again
R.line(1.25,[sh(0,[X,326],0,27,3.2,7.4,56,.16,shake=.5,kick=True),sh(.95,[X,GZ],0,44,9,21,56,.16,shake=1.4,kick=True,zoom=.85),sh(("e",-.1),[X,GZ],-5,42,6,16,58,.2,kick=True)],
 [off,do(0,night=1,dur=.01),g(0,**sleep),*[e for i,n in enumerate(three) for e in (put(n,X+(0,-4,4)[i],319-(0,1.5,2)[i],0,pose="panic",face="scared"),do(.02,n,to=[X+(0,-4.4,4.4)[i],333],dur=1.7,run=True))],*sfx(0,"gasp"),
  *hide(.95,*three),g(.95,.12,eyes=1,angry=1,lights=1),g(1.0,.5,sit=0,mouth=.9,armL=.8,armR=.8,spread=.6),*sfx(.95,"powerup","boom"),
  *[e for i,n in enumerate(three) for e in (put(n,X+(0,-5,5)[i],333,180,("e",-.1),pose="fly",face="scared"),do(("e",-.08+.12*i),n,to=[X,GZ+7],up=19,dur=.6,size=.8),do(("e",.56+.12*i),n,show=False))],g(("e",-.1),.3,lean=8),*sfx(("e",-.05),"gust"),g(("e",.86),.1,mouth=0),*sfx(("e",.86),"slap","boom"),g(("e",.88),.3,lean=0,armL=0,armR=0)],loud=1.35)
# 2 swallowed again
R.line(.4,[sh(0,[X,521],0,18,4.6,6.2,54,.14,shake=1,kick=True)],
 [*[e for i,n in enumerate(three) for e in (put(n,X+(0,-3.9,3.9)[i],(520.4,522.4,522)[i],(0,14,-14)[i],up=12,pose="panic",face="shock",size=1),do(.02+.07*i,n,up=0,dur=.34))],put("first",X,512.2,0,up=3.7,pose="sit",face="sad"),*sfx(.3,"boom"),do(.5,"appu",face="cry"),do(.6,"unni",pose="shock"),do(.6,"ammu",pose="scared",face="scared")],bgm=.7)
# 3 the promise
f=D[2]*.42
R.line(.3,[sh(0,"first",8,10,3.8,3.8,38,.12),sh(f,[X+4.2,519],0,21,5.6,6.6,54,.12,memory=1)],
 [*hide(0,*three),*sfx(0,"lonely"),do(0,"first",face="sad",pose="sit"),put("first",X+1.4,520.5,40,f,up=0,pose="idle",face="smile"),put("head",X+7,518.5,-28,f,pose="point",face="smile",size=1.1),do(f,power=1,dur=.01)],bgm=0,hush=[0,.4])
# 4 how long
R.line(.3,[sh(0,"ammu",-6,11,4.7,4.7,38,.14)],[*hide(0,"head"),put("first",X,512.2,0,up=3.7,pose="sit",face="sad"),put("ammu",X+3.9,522,-6,pose="shrug",face="squint")],bgm=0)
# 5 a hundred years
R.line(.65,[sh(0,"first",0,8.6,3.8,3.9,36,.1),sh(D[4]*.55,[X-10.6,506.8],8,14,6.6,5.8,44,-.12)],[*hide(0,"ammu"),do(0,"first",face="cry"),*sfx(D[4]*.55,"tick")],bgm=0)
# 6 what question
R.line(.25,[sh(0,"unni",0,12,4.8,4.9,40,.1,zoom=.72,kick=True)],[*hide(0,"first"),put("unni",X,521,0,pose="shock",face="shock"),*sfx(0,"scratch"),do(D[5]*.5,"unni",pose="shrug",face="squint")],bgm=0)
# 7 he has not asked
R.line(1.0,[sh(0,"first",-6,9.4,3.8,3.8,37,.12),sh(("e",.12),[X,521.5],0,15,4.8,5.0,50,.05)],
 [*hide(0,"unni"),put("first",X,512.2,0,up=3.7,pose="sit",face="sad"),*[put(n,X+(0,-3.6,3.6)[i],521.5,0,("e",.12),pose="idle",face="squint") for i,n in enumerate(three)],do(("e",.45),"unni",face="left",turn=-14,dur=.14),do(("e",.5),"appu",face="left",turn=-10,dur=.14),do(("e",.5),"ammu",face="left",turn=-18,dur=.14),*sfx(("e",.45),"tick")],bgm=0)
# 8 he forgot
k=D[7]*.45
R.line(.5,[sh(0,[HX,HZ],12,17,2.8,8.2,50,.16),sh(k,[HX,HZ],0,12.5,8.6,8.3,42,.12)],
 [*hide(0,"first",*three),put("head",HX,HZ,8,pose="proud",face="angry",size=1.25),*sfx(0,"boom"),do(k,"head",pose="shrug",face="scared",turn=0),do(k,headFear=1),*sfx(k,"scratch")],bgm=0,loud=1.2)
# 9 then sir failed
R.line(.3,[sh(0,"unni",-8,11,4.8,4.9,40,.16,kick=True),sh(("e",-.5),[X,521.5],0,15,4.8,5.0,50,.1)],
 [*hide(0,"head"),do(0,headFear=0),put("unni",X,521.5,-8,pose="point",face="laugh"),put("appu",X-3.6,521.5,8,("e",-.5),pose="cheer",face="laugh"),put("ammu",X+3.6,521.5,-8,("e",-.5),pose="cheer",face="laugh"),*sfx(("e",-.5),"crowd")],bgm=.8,loud=1.1)
# 10 a hundred more
q=D[9]
R.line(.3,[sh(0,[HX,HZ],4,14,3.4,8.0,50,.2,shake=1.5,kick=True,zoom=.82),sh(q*.42,[X,520],0,20,9.5,5.4,52,.12,shake=1.2),sh(q*.72,[HX,HZ],-6,12.5,8.6,8.5,42,.2,shake=1.6,kick=True)],
 [*hide(0,*three),put("head",HX,HZ,6,pose="rage",face="angry",size=1.25),*sfx(0,"boom","gust"),*hide(q*.42,"head"),*[put(n,X+(0,-3.6,3.6)[i],521.5,(0,20,-20)[i],q*.42,pose="scared",face="scared") for i,n in enumerate(three)],*sfx(q*.42,"slap"),*hide(q*.72,*three),put("head",HX,HZ,0,q*.72,pose="rage",face="angry",size=1.3),*sfx(q*.72,"rumble")],loud=1.45,bgm=1)
# 11 a new location
R.line(1.0,[sh(0,[X+16,250],0,46,52,60,46,.12),sh(("e",.05),[X+5.7,GZ],10,25,31,31,48,.2,kick=True,zoom=.8)],
 [*hide(0,"head"),sa(0,X+31,75,226,-60,.7),sa(.02,X+12,57,264,-60,.7,dur=1.5),*sfx(0,"ding"),g(0,**{**sleep,**dict(sit=0,eyes=1,angry=1,lights=1,mouth=0)}),sa(("e",.05),X+15,40,GZ+22,-140,.3),sa(("e",.07),X+5.8,31,GZ+6,-140,.3,dur=.7),*sfx(("e",.1),"whoosh"),do(("e",.8),zap="#fff3c0"),*sfx(("e",.8),"boom"),do(("e",.82),prop="sandal",show=False)],
 [big(.1,"GPS ON",.17,.06,1.5,"#6affb0")],hush=[0,("e",1.0)])
# 12 his own amma's
R.line(.3,[sh(0,[X-3.6,517],0,19,7.6,7.6,52,.1,kick=True,shake=.9),sh(D[11]*.45,[HX,HZ],0,12.5,8.4,8.4,42,.22,zoom=.8)],
 [sa(0,X+7,12,503,-60,0),sa(.02,X+.4,8.2,517.5,-90,0,dur=.45),*sfx(0,"boom","gasp"),put("head",HX,HZ,40,pose="shock",face="shock",size=1.25),do(0,headFear=1),do(D[11]*.45,"head",turn=8,dur=.01,pose="scared",face="scared"),*sfx(D[11]*.45,"heart")],bgm=.6,loud=1.2)
# 13 come and eat
R.line(2.2,[sh(0,[X+.4,517.5],-24,11,8.6,8.2,44,.16,kick=True,shake=.8),sh(D[12]*.55,[HX+1,HZ+2],6,16,5,5.6,48,.12),sh(("e",.05),[X+1,519],0,23,6,5.2,56,.04),sh(("e",.85),[X+10,250],0,46,52,60,46,.06)],
 [*hide(0,"head"),sa(0,X+.4,8.2,517.5,-20,.1),*sfx(0,"boom"),put("head",HX+1,HZ+2,8,D[12]*.55,pose="scared",face="cry",size=1.25),do(D[12]*.6,"head",size=.6,dur=.35),sa(D[12]*.55,X+2,12,511,-60,0),*sfx(D[12]*.6,"powerdown"),
  put("head",X-4,520,90,("e",.05),pose="panic",face="scared",size=.6),do(("e",.07),"head",to=[X+12,520],dur=.8,run=True),sa(("e",.05),X-17,4.6,520,90,0),sa(("e",.07),X+2,4.6,520,90,0,dur=1.1),*sfx(("e",.05),"whoosh"),
  put("head",X+17,262,-90,("e",.85),pose="panic",face="scared",size=.95,up=50),do(("e",.87),"head",to=[X+6,262],up=54,dur=1.33),sa(("e",.85),X+27,57,262,-90,.4),sa(("e",.87),X+13.5,58,262,-90,.4,dur=1.35),*sfx(("e",.85),"rocket" if False else "gust")],
 [big(.05,"അമ്മ വിളിക്കുന്നു...",.18,.043,D[12]*.5,"#ffe45a")],loud=1.35,bgm=.9)
# 14 now you ring it
R.line(2.5,[sh(0,[X+.3,522],0,14,4.6,4.6,46,.12),sh(("e",-.1),[FX,FZ],8,8.4,3.6,3.9,38,.14),sh(("e",.75),[X+5.4,519],0,19,6.4,7.2,50,.16,rise=1.5),sh(("e",1.75),[X,GZ],16,16,50,49.4,46,.1,kick=True)],
 [*hide(0,"head"),do(0,prop="sandal",show=False),*sfx(0,"hope"),put("unni",X-1.8,522,34,pose="idle",face="smile"),put("first",FX,522,-34,pose="idle",face="sad",up=0),*hide(("e",-.1),"unni"),put("first",FX,FZ,-6,("e",-.1),pose="idle",face="shock",up=0),do(("e",.3),"first",face="smile"),
  put("unni",X+5.4,518.9,0,("e",.75),pose="cheer",face="smile"),put("appu",X+1.4,519.6,16,("e",.75),pose="cheer",face="smile"),put("ammu",X+9.4,519.6,-16,("e",.75),pose="cheer",face="smile"),put("first",X+5.4,518.7,0,("e",.75),pose="cheer",face="smile",up=2.2),do(("e",.8),"first",up=5.9,dur=.5),*sfx(("e",.8),"spring" if False else "whoosh"),g(("e",1.4),.05,bell=1),*hide(("e",1.75),*three,"first"),do(("e",1.76),zap="#fff3c0"),*sfx(("e",1.76),"bell","ding")],
 [big(("e",1.76),"ടിങ്!",.24,.12,.7)],bgm=0,hush=[0,("e",2.5)])
# 15 the bell rang
R.line(4.8-D[14],[sh(0,"first",0,13,3.8,5.2,48,.18,kick=True,shake=.9),sh(1.6,[X,GZ+4],0,54,9,15,60,.12,kick=True,shake=.8),sh(3.2,[X,GZ+10],-9,38,5,10,62,.1,orbit=16)],
 [g(0,.5,kind=1,angry=-1,bell=.8),put("first",X,522.4,0,up=0,pose="cheer",face="laugh"),put("unni",X-3.6,520.6,8,pose="cheer",face="laugh"),put("ammu",X+3.6,520.6,-8,pose="cheer",face="laugh"),put("appu",X-6.8,519.4,14,pose="dance",face="laugh"),*sfx(0,"boom","crowd"),*hide(1.6,*three,"first"),g(1.55,**{**sleep,**dict(sit=1,eyes=0,lights=.5,mouth=0,kind=1,angry=0,bell=1,kids=2)}),g(1.7,.35,eyes=1,lights=1,angry=-1),g(1.8,.6,sit=0),g(2.1,.5,armL=.8,armR=.8,spread=.9),*sfx(1.7,"powerup"),*sfx(3.2,"magic","crowd"),g(3.2,.4,mouth=.8)],loud=1.4,bgm=1.5)
# 16 I will take you home
q=D[15]
R.line(.45,[sh(0,[X,GZ],0,50,20,27,50,.12,kick=True),sh(q*.45,[X,GZ+4],3,50,3.2,21,60,.1,shake=.6)],
 [g(0,**{**sleep,**dict(sit=0,eyes=1,kind=1,angry=-1,lights=1,ride=1,talk=1,z=GZ-10)}),*[put(n,X+(-1.5,-4.4,4.4,1.5)[i],GZ+7,0,pose=("cheer","cheer","cheer","sit")[i],face="laugh") for i,n in enumerate((*three,"first"))],w(.02,q+.4,walk=2.4,z=GZ),g(0,.3,stride=.8),*sfx(q*.2,"boom"),*sfx(q*.62,"boom"),g("e",.3,talk=0,stride=0)],loud=1.3)
# 17 tomorrow is a holiday
R.line(.45,[sh(0,[X,GZ+7.6],0,21,30.2,29.2,50,.12)],[*[do(0,n,pose="sit",face="smile") for n in (*three,"first")],do(0,"unni",face="smug"),g(0,z=GZ,stride=0)],bgm=.5)
# 18 special class
q=D[17]
R.line(.35,[sh(0,[X,GZ],0,56,20,27.5,48,.1),sh(q*.42,[X,GZ],0,36,29,31.6,46,.2,kick=True,shake=1.3,zoom=.8)],
 [g(0,talk=1),*sfx(0,"scratch"),g(q*.42,.12,kind=0,angry=1),*sfx(q*.42,"boom","sting"),*[do(q*.42,n,face="shock",pose="scared") for n in (*three,"first")],g("e",.1,talk=0)],hush=[0,q*.42],loud=1.35)
# 19 run
R.line(.95,[sh(0,[X,332],0,21,3.6,8.2,58,.22,kick=True,shake=1.4)],
 [g(0,.01,ride=0,lean=10,mouth=.8,armL=.8,armR=.8,spread=.6),*[e for i,n in enumerate((*three,"first")) for e in (put(n,X+(-2,-5.6,5.6,1.8)[i],322+(0,-1,-1,3)[i],0,pose="panic",face="scared"),do(.02,n,to=[X+(-2.2,-6,6,2)[i],342],dur=2.1,run=True))],*sfx(0,"gasp","rumble")],loud=1.3,bgm=1.3)
R.save(series="school",outro={"title":"അടുത്ത കഥ ഉടൻ!","note":"നാളെ സ്കൂളിൽ പോകുമോ? കമന്റ് ചെയ്യൂ!","len":2.2,"name":"Blox Machan | ബ്ലോക്സ് മച്ചാൻ"},
 post="നൂറ് കൊല്ലമായി ഒരു ചോദ്യത്തിന് കാത്തിരിക്കുന്നു... സാർ ചോദ്യം മറന്നു! 😱🏫\nഒടുവിൽ സാറിനെ പിടിച്ചത് ആരാ? അവസാനം വരെ കാണൂ 🩴\nനാളെ സ്കൂളിൽ പോകുമോ? കമന്റ് ചെയ്യൂ 👇\n\n#malayalamcomedy #malayalamreels #hushushus #inthistown #bloxmachan")
