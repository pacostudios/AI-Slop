from reel import *
R=Reel(29,'29-santa-honda','സാന്റയുടെ ഹോ ഹോ ഹോയുടെ രഹസ്യം','phonk-ho',[700,330]); X,Z=700,330
def c(at,dur=.01,**k): return do(at,dur=dur,car=k)
def w(at,dur,**k): return do(at,dur=dur,line=1,car=k)
off=do(0,"all",show=False); SX,SZ=X,Z
heap=dict(x=700,y=0,z=316,turn=0,cover=1,lamps=0,orbit=0,ring=0,drift=0,write=0,gifts=0,roll=0,pitch=0,speed=0,smoke=0,shiver=0,cool=0,snowed=0,ride=0)
# 1 ho ho ho
R.line(.15,[sh(0,"santa",0,15,1.3,6.2,50,.2,kick=True)],[off,do(0,night=1,dur=.01),c(0,**heap),put("santa",X,Z,0,pose="proud",face="laugh"),*sfx(0,"musicbox","bells")],bgm=0,loud=1.25)
# 2 why
R.line(.2,[sh(0,[X-.4,Z+1],0,19,5,4.8,44,.12),sh(1.0,"unni",0,10.5,4.8,4.9,38,.12)],[do(0,"santa",turn=10,dur=.01,pose="idle",face="smile"),put("unni",X-3.6,Z+2,24,pose="wave",face="smile"),put("appu",X+3.8,Z+2,-24,pose="idle",face="smile"),do(1.0,"santa",show=False),do(1.0,"unni",pose="shrug",turn=4,face="squint"),*sfx(0,"pop")],bgm=0)
# 3 cold?
R.line(.45,[sh(0,"appu",-4,11,4.8,4.8,38,.12),sh("e","santa",0,10.5,4.9,5.1,38,.05)],[do(0,"unni",show=False),do(0,"appu",turn=0,dur=.01,pose="scared",face="scared"),do("e","appu",show=False),do("e","santa",show=True,turn=-22,dur=.01,face="squint"),do(("e",.13),"santa",turn=22,dur=.16),do(("e",.3),"santa",turn=0,dur=.12),*sfx("e","wrong")],bgm=0)
# 4 laughing?
R.line(.45,[sh(0,"unni",4,11,4.8,4.8,38,.12),sh("e","santa",0,9.6,4.9,5.1,37,.05)],[do(0,"santa",show=False),do(0,"unni",show=True,turn=0,dur=.01,pose="cheer",face="laugh"),do("e","unni",show=False),do("e","santa",show=True,turn=22,dur=.01,face="squint"),do(("e",.13),"santa",turn=-22,dur=.16),do(("e",.3),"santa",turn=0,dur=.12),*sfx("e","wrong")],bgm=0)
# 5 that is not a laugh, and the key
R.line(1.0,[sh(0,"santa",0,11.5,4.9,5.0,38,.3),sh(("e",.15),[X-.6,322],0,29,5,4.6,50,.2)],[do(0,"santa",turn=0,dur=.01,pose="idle",face="smug"),*sfx(("e",.2),"beep"),do(("e",.15),"santa",show=True,place=[X-3.4,Z-2],turn=14,dur=.01,pose="point",face="smug"),c(("e",.35),.12,lamps=1),*sfx(("e",.4),"heart")],bgm=0)
d=R.D[5]
# 6 the engine tries
R.line(.3,[sh(0,[X,316],10,26,3,4.6,46,.14,shake=.7,kick=True),sh(d*.36,"santa",0,9.8,4.8,5.0,36,.12,kick=True),sh(d*.68,[X,316],-10,22,2.4,4.4,46,.16,shake=1.1,kick=True)],
 [do(0,"santa",show=False),*sfx(0,"starter"),c(0,.1,shiver=1,smoke=.5),c(d*.2,.1,lamps=.3),c(d*.33,.1,lamps=1),do(d*.36,"santa",show=True,turn=0,dur=.01,pose="sit",face="angry"),do(d*.68,"santa",show=False),c(d*.55,.1,lamps=.3),c(d*.7,.1,lamps=1.3),c("e",.05,shiver=0)],hush=[0,("e",.3)],loud=1.2)
# 7 HONDAAAA: six bars of 1.6 seconds, every cut on the beat
B=1.6; stay=dict(orbit=0,ring=0,drift=0,roll=0,pitch=0,y=0)
R.line(6*B-R.D[6],[sh(0,[X,318],-16,30,3.6,5.4,56,.32,kick=True,zoom=.86,shake=1.2),sh(B,[860,302],16,29,3.2,5,54,.12,orbit=-32,shake=.5),sh(2*B,[X,Z-22],0,60,58,0,44,.05,roll=6,kick=True),sh(3*B,[X,318],0,31,8,9,64,.14,shake=.6,kick=True),sh(4*B,[858.2,300],3,13.5,7.2,7.0,40,.1),sh(5*B,[X+2,304],0,38,3,20,52,.04,kick=True)],
 [do(0,"unni",show=False),do(0,"appu",show=False),do(0,zap="#ffffff"),c(0,**{**heap,**dict(z=318,lamps=1,cool=1,ride=1,shiver=1,smoke=1)}),put("santa",X,318,0,pose="sit",face="laugh"),put("deer",X,318,0,pose="sit",face="smile"),w(.02,.95,cover=0),*sfx(0,"boom","engine"),
  c(B,x=860,z=300,speed=1,cover=0,shiver=.2),put("santa",858,300,0,B,pose="sit",face="smug"),put("deer",860,300,0,B,pose="sit",face="smile"),*sfx(B,"whoosh"),
  c(2*B,x=X,z=318,speed=0,ring=1,orbit=0,drift=30,roll=4,write=0,smoke=1.3),put("santa",X,318,0,2*B,pose="sit",face="laugh"),put("deer",X,318,0,2*B,pose="sit",face="smile"),w(2*B+.02,1.5,orbit=1.02),w(2*B+.3,1.2,write=3),*sfx(2*B,"skid"),
  c(3*B,**{**stay,**dict(x=X,z=317,turn=180,write=0,gifts=0,smoke=.6,shiver=.5)}),w(3*B+.02,1.56,gifts=3.4),*[e for k in range(4) for e in sfx(3*B+.02+k*.4,"thup")],*sfx(3*B+.7,"magic"),
  c(4*B,x=860,z=300,turn=0,speed=1,shiver=0,gifts=0,smoke=1),put("santa",858,300,0,4*B,pose="sit",face="smug"),put("deer",860,300,0,4*B,pose="sit",face="proud"),*sfx(4*B,"horn"),
  c(5*B,x=X+23,y=16,z=302,turn=-90,speed=.6,pitch=20,smoke=.5),put("santa",X,302,0,5*B,pose="sit",face="laugh"),put("deer",X,302,0,5*B,pose="sit",face="smile"),w(5*B+.02,1.5,x=X-14,y=22,pitch=-14),*sfx(5*B,"bells","whoosh")],
 [big(.02,"ഹോണ്ടാാാ!",.2,.07,1.45,"#ffffff"),big(3*B,"HO HO HO",.17,.09,1.4,"#ff5a5a")],bgm=2.6,loud=1.6)
# 8 the reindeer?
R.line(.3,[sh(0,[X-.8,Z-2],0,33,5.4,4.6,48,.12,kick=True,shake=.8),sh(1.0,"unni",0,10.5,4.8,4.9,38,.1)],
 [c(0,**{**heap,**dict(x=X-6,z=316,turn=52,cover=0,lamps=1,cool=1,ride=1,snowed=1)}),put("santa",X-6,316,0,pose="sit",face="smug"),put("deer",X-6,316,0,pose="sit",face="smug"),put("unni",X+2,Z,0,pose="idle",face="shock"),put("appu",X+6,Z-1,-8,pose="idle",face="shock"),w(.02,.3,x=X-5,z=318),*sfx(0,"skid","plop"),do(1.0,"appu",show=False),do(1.0,"unni",face="left")],bgm=.45,hush=[0,.6])
# 9 passenger
R.line(.5,[sh(0,[X-5+3.9*.62-2.1*.79+0,318],0,12,8.4,8.6,38,.12)],[do(0,"unni",show=False),c(0,turn=0,x=X-5,z=318,snowed=0),do(0,"deer",face="smug"),*sfx(0,"window")],bgm=.45)
# 10 the camera
R.line(.4,[sh(0,[X+13.5,325],-32,17,8.4,8,46,.2,kick=True),sh(.75,[X-6.8,318],0,14,8,7.4,40,.16,shake=.7)],
 [c(0,cool=1),*sfx(0,"click"),do(.06,zap="#ffffff"),c(.75,cool=0,shiver=1,lamps=.4,smoke=.4),do(.75,"santa",face="cry"),*sfx(0,"stall"),c(1.6,.1,lamps=.1)],[big(.1,"ഓവർ സ്പീഡ്! പിഴ ₹1500",.2,.036,1.9,"#ff5a5a")],hush=[0,("e",.05)],loud=1.1)
R.save(series="santa",post="സാന്റ എന്തിനാ എപ്പോഴും ഹോ ഹോ ഹോ എന്ന് പറയുന്നത്? 🎅🚗\nഇപ്പോഴാ മനസ്സിലായത്! നിങ്ങൾ കരുതിയത് എന്തായിരുന്നു? കമന്റ് ചെയ്യൂ 👇\n\n#malayalamcomedy #malayalamreels #hushushus #inthistown #bloxmachan")
