from reel import *
R=Reel(28,'28-school-walks','ഈ നാട്ടിൽ സ്കൂൾ നടക്കും!','phonk',[400,334]); GZ=294; X=400
def g(at,dur=.01,**k): return do(at,dur=dur,giant=k)
def w(at,dur,**k): return do(at,dur=dur,line=1,giant=k)
off=do(0,"all",show=False); CL=[X,616]
# 1 the foot, the climb, the eyes
R.line(.25,[sh(0,[X-5,300],-6,19,1.1,4.6,56,.1,shake=1.2),sh(1.0,[X,GZ],0,36,3,5,56,.05,rise=17,tilt=17),sh(("e",-.55),[X,GZ],0,58,31,31,48,.1,zoom=.8,kick=True,shake=1)],
 [off,do(0,night=1,dur=.01),g(0,x=X,y=0,z=272,walk=0,stride=1,eyes=1,angry=1,cane=1),w(.02,.95,z=GZ-8,walk=1),*sfx(.62,"boom","rumble"),w(1.0,1.1,z=GZ,walk=1.6),g(1.7,.6,stride=0),*sfx(1.75,"boom"),*sfx(("e",-.55),"sting"),g(("e",-.55),.3,mouth=.7)],loud=1.1)
# 2 swallowed
R.line(1.15,[sh(0,"appu",-12,15,2.6,6.4,50,.12,shake=.6),sh(("e",.05),[X,GZ],-4,42,6,16,58,.18,kick=True)],
 [g(0,mouth=.9,lean=8,lookY=-.5),put("appu",X,322,0,pose="panic",face="scared"),do(.05,"appu",to=[X,337],dur=1.6,run=True),g(0,.4,armL=.7,grab=.4),*sfx(0,"rumble"),*sfx("e","gust"),do(("e",.05),"appu",turn=180,pose="fly",to=[X,GZ+7],up=19,dur=.62,size=.8),do(("e",.68),"appu",show=False),g(("e",.68),.12,mouth=0),*sfx(("e",.7),"slap","boom"),g(("e",.7),.4,lean=0,armL=0)],loud=1.1)
# 3 behind the bars
R.line(.35,[sh(0,CL,-7,14.5,5,4.8,42,.14,roll=5,kick=True),sh(("e",-.9),[X-9,GZ],0,21,22,21.3,46,.05,rise=-1,shake=.8)],
 [put("ammu",X-1.7,617.2,4,pose="rage",face="angry"),put("appu",X+2,616.6,-6,pose="sulk",face="cry",size=1),w(0,3,walk=3,stride=.35),*sfx(0,"slap"),do(("e",-.9),"ammu",show=False),do(("e",-.9),"appu",show=False),g(("e",-.9),.3,stride=0)],loud=1.05)
# 4 he does not look behind him
R.line(.55,[sh(0,[X,334],0,27,5,9,50,.12,slide=1.5),sh(("e",-.7),"unni",0,12.5,4.7,5.1,40,.08)],
 [g(0,x=X,z=GZ,stride=0,lean=0,mouth=0,angry=.6,lookY=-.7,armL=0),put("unni",X,328,0,pose="idle",face="smile"),do(.02,"unni",to=[X,334],dur=2.0),do(("e",-.7),"unni",pose="shrug",face="smug"),g(("e",-.5),1.0,lean=15,lookY=-1)],bgm=.35)
# 5 you are late
R.line(.35,[sh(0,"unni",0,12.5,4.7,5.3,42,.1),sh(.75,[X,328],0,30,2.2,17,58,.12,shake=.7,kick=True),sh(("e",-.8),[X,GZ],0,50,24,27.5,46,.14,shake=.5)],
 [g(0,.01,talk=1,lean=15),*sfx(0,"rumble"),do(0,"unni",face="scared",pose="idle"),do(.75,"unni",turn=180,pose="shock",face="shock"),*sfx(.75,"boom"),do(("e",-.8),"unni",show=False),g("e",talk=0)],loud=1.3)
# 6 my watch
R.line(.5,[sh(0,"unni",-10,11.5,4.8,4.9,38,.12),sh("e",[X-5.7,GZ],0,24,30.4,31,42,.12)],
 [do(0,"unni",show=True,turn=8,dur=.01,pose="shrug",face="smug"),*sfx(0,"tick"),do("e","unni",show=False),g("e",.25,angry=1,eyes=1,lookX=0,lookY=0),*sfx(("e",.1),"scratch")],hush=[0,("e",.5)])
# 7 the threat
R.line(.25,[sh(0,[X,GZ],0,54,22,26,50,.16,shake=1.4,kick=True,zoom=.85),sh(1.3,[X,322],14,52,3.4,18,60,.14,shake=1.6,kick=True)],
 [g(0,talk=1,lean=12,angry=1),*sfx(0,"boom","gust"),g(1.2,.35,armR=.95,armL=.95,spread=.7,lean=0),do(1.3,"unni",show=True,place=[X,334],turn=180,pose="scared",face="scared"),g(2.0,.18,armR=.3),*sfx(2.15,"boom","rumble"),g("e",.2,talk=0,armL=.2,spread=.2)],loud=1.45)
# 8 a holiday for everyone, and the stone
by=GZ
R.line(1.75,[sh(0,"unni",0,10.5,4.8,4.9,36,.16),sh(.6,[X,GZ],12,20,50,49,42,.12,zoom=.8),sh(1.12,"unni",-14,13,1.6,5.4,44,.2,kick=True),sh(("e",.1),[X,322],5,24,4,24,68,.02),sh(("e",.85),[X+2,GZ],10,20,50,49.6,46,.05)],
 [do(0,"unni",turn=0,dur=.01,pose="idle",face="squint"),do(.6,"unni",show=False),do(1.12,"unni",show=True,turn=0,dur=.01,pose="point",face="angry"),*sfx(1.12,"powerup"),do(("e",.1),"unni",turn=180,pose="cheer"),do(("e",.1),prop="stone",to=[X+1.8,6,331]),do(("e",.12),prop="stone",to=[X+4,53,GZ+4],dur=.8),*sfx(("e",.1),"whoosh"),do(("e",.86),"unni",show=False),do(("e",.86),prop="stone",to=[X+3.4,47,GZ+9]),do(("e",.87),prop="stone",to=[X+9,58,GZ-26],dur=1.2),do(("e",1.74),prop="stone",show=False)],loud=1.15,hush=[("e",.1),("e",1.75)])
# 9 it laughs
R.line(.4,[sh(0,[X,GZ],0,48,20,26,50,.12,shake=1.3,kick=True),sh(("e",-.3),"unni",0,11,4.8,4.7,38,.08)],
 [g(0,talk=1,tilt=5,lean=-6,angry=.3),g(.5,.4,tilt=-5),g(1.0,.4,tilt=5),g(1.5,.4,tilt=-4),*sfx(.1,"rumble"),do(("e",-.3),"unni",show=True,turn=0,dur=.01,pose="sulk",face="cry"),g("e",.2,talk=0,tilt=0,lean=0,angry=1)],loud=1.35,bgm=.5)
# 10 the slipper
def sl(at,x,h,z,turn,**k): return do(at,prop="slipper",to=[x,h,z,turn],**{"open":0,**k})
R.line(1.55,[sh(0,[X+16,250],0,46,52,60,46,.12),sh(("e",.1),[X,GZ],24,17,51,49.5,46,.18),sh(("e",.95),[X,GZ],24,14,50,49.5,44,-.1,zoom=.8)],
 [do(0,"unni",show=False),sl(0,X+31,75,226,-60),sl(.02,X+13,57,264,-60,dur=1.15),*sfx(0,"ding"),sl(("e",.1),X+17,54,GZ+14,-130),sl(("e",.12),X+1.2,48.4,GZ+2.4,-130,dur=.75),*sfx(("e",.15),"whoosh"),g(("e",.86),.05,bell=1),do(("e",.87),zap="#fff3c0"),*sfx(("e",.87),"bell","ding"),sl(("e",.9),X-14,60,GZ+24,-130,dur=.8)],
 [big(.1,"GPS ON",.17,.062,1.4,"#e0a6ff"),big(("e",.87),"ടിങ്!",.24,.12,.68)],hush=[0,("e",1.55)],bgm=1)
# 11 freedom
R.line(6.4-R.D[10],[sh(0,[X,GZ],0,40,9,19,58,.06,kick=True,shake=1),sh(1.6,[X,322],-24,34,26,28,62,.14,orbit=26),sh(3.2,[X,GZ],10,58,8,16,56,.1,shake=1.6,kick=True),sh(4.8,[X,331],0,18,5,5.2,46,.14)],
 [do(0,prop="slipper",show=False),g(0,.12,mouth=1),g(0,.4,armL=.6,armR=.6,spread=.8,eyes=.6),w(0,1.9,kids=1),*sfx(0,"boom","crowd"),*sfx(1.6,"magic"),g(3.2,.3,eyes=0,angry=0,lights=.35),*sfx(3.2,"powerdown"),g(3.4,.55,sit=1,armL=0,armR=0,spread=.2,bell=0,cane=0),*sfx(3.85,"boom","rumble"),w(3.7,1.6,kids=2),
  put("unni",X,332,0,4.8,pose="cheer",face="laugh"),put("ammu",X-4,330.6,8,4.8,pose="cheer",face="laugh"),put("appu",X+4,330.6,-8,4.8,pose="cheer",face="laugh"),*sfx(4.8,"crowd")],loud=1.35,bgm=1.5)
# 12 who was driving
R.line(.7,[sh(0,"appu",-8,13,4.8,4.8,42,.12),sh(("e",-1.35),"appu",0,10,4.8,4.9,36,.16),sh(("e",-.1),[X,322],0,30,5,8.4,48,.2)],
 [do(0,"appu",turn=0,dur=.01,pose="talk",face="smile"),do(0,"unni",show=False),do(0,"ammu",show=False),do(("e",-1.35),"appu",pose="idle",face="scared"),*sfx(("e",-1.35),"scratch"),do(("e",-.1),"unni",show=True,turn=180,pose="idle"),do(("e",-.1),"ammu",show=True,turn=180,pose="scared"),do(("e",-.1),"appu",turn=180,pose="scared"),*sfx(("e",-.1),"heart")],hush=[("e",-1.4),("e",.7)])
# 13 the boy
R.line(1.3,[sh(0,[X,GZ+6],0,24,7.6,7.2,46,.7),sh(.85,[X,515],0,25,7.4,9.6,58,.2,rise=1),sh(1.75,"first",10,9.5,3.6,3.7,38,.14)],
 [do(0,"unni",show=False),do(0,"ammu",show=False),do(0,"appu",show=False),g(0,.6,mouth=1),*sfx(.05,"tick"),do(.84,giant=None),put("first",X,512.2,0,.84,up=3.7,pose="sit",face="sad"),do("e","first",face="cry")],hush=[0,("e",1.3)])
# 14 the eyes
R.line(.35,[sh(0,[X,513],0,21,8,11.4,50,.2)],
 [do(0,"first",face="scared"),do(0,power=0,dur=.15),do(0,roomEyes=0,dur=.15),*sfx(0,"powerdown"),put("head",X,506.4,0,.35,up=9.4,pose="idle",face="angry",size=1.25),*sfx(.35,"boom")],hush=[0,("e",.35)],loud=1.25)
# 15 run
R.line(.25,[sh(0,"first",0,8.4,3.7,3.9,36,.3,zoom=.75,shake=.8)],[do(0,"first",turn=0,face="shock"),do(0,power=1,dur=.1),*sfx(0,"gasp")],hush=[0,("e",.25)],loud=1.1)
R.save(series="school",outro={"title":"ഭാഗം 2 ഉടൻ!","note":"ബെൽ അടിച്ചത് ആരാ? ഫോളോ ചെയ്യൂ!","len":2.2,"name":"Blox Machan | ബ്ലോക്സ് മച്ചാൻ"},
 post="ഈ നാട്ടിൽ സ്കൂൾ നടക്കും. ശരിക്കും നടക്കും! 🏫👣\nലേറ്റ് ആയാൽ വിഴുങ്ങും! നിങ്ങൾ ഇന്ന് ലേറ്റ് ആയിരുന്നോ? കമന്റ് ചെയ്യൂ 👇\nഭാഗം 2 ഉടൻ!\n\n#malayalamcomedy #malayalamreels #hushushus #inthistown #bloxmachan")
