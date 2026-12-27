import json,os
from math import atan2,degrees,hypot,asin
P='stories/10-amma-slipper/story.json'; old=json.load(open(P,encoding='utf-8')); C=old['characters']
C['box2']={**C['box'],'caption':'#ffd76a','voice':-2.5}
for k in C: C[k]['show']=False
def sh(at,on,yaw=0,dist=14,height=4.8,look=4.6,fov=40,push=.1,**k): return {"at":at,"on":on,"cam":"wide","yaw":yaw,"dist":dist,"height":height,"look":look,"fov":fov,"push":push,**k}
def do(at,who=None,**k): return {"at":at,**({"who":who} if who else {}),**k}
def put(who,x,z,turn=0,at=0,**k): return do(at,who,place=[x,z],turn=turn,dur=.01,show=True,**{'up':0,**k})
hi="prosody:expressive_high"; W="style:whispering"; SH="style:shouting"; NOW="emotion:contentment "+hi; GPS="emotion:contentment prosody:expressive_low"
L=[]
def lift(s): return {**s,"look":round(s["look"]-.45,2)} if isinstance(s["on"],str) and s["dist"]<=16 and s["look"]>=4.4 else s
def line(by,text,en,keys,tone,shots,acts,pause=.1,**k): L.append({"by":by,"text":text,"en":en,"keys":keys.split(),"tone":tone.split(),"pause":pause,**k,"shots":[{"steady":1,**lift(s)} for s in shots],"do":acts})
def ots(at,b,a,side=1,back=6,aside=1.5,**k):
    d=hypot(a[0]-b[0],a[1]-b[1]); return sh(at,b,**{**dict(yaw=round(degrees(atan2(a[0]-b[0],a[1]-b[1]))+side*degrees(asin(min(.9,aside/d))),1),dist=round(d+back,1),height=5.3,look=4.3,fov=40,push=.12),**k})
def tag(at,text,col="#e0a6ff",len=1.4,y=.17): return {"at":at,"text":text,"y":y,"size":.062,"len":len,"color":col}
HX,HZ=130,120; U=[HX-2.6,HZ+1.4]; A=[HX+2.6,HZ+.6]; MX,MZ=130,-128; FX=130; BX,BZ=-130,-117
off=do(0,"all",show=False,rocket=0,up=0,smoke=0)
gone=[do(0,prop=n,show=False) for n in ("slipper","slipper2","dishes","auto")]
slip=lambda at,x,h,z,turn,n="slipper",**k:do(at,prop=n,to=[x,h,z,turn],**{'open':0,**k})
def home(at=0,dirty=0): return [do(at,night=0,dur=.01),do(at,prop="dishes",to=[HX-7.2,0,HZ+.4,18],open=dirty)]
# ---- hook, in the middle of the trouble
line("unni","ചന്ദ്രനിൽ വരെ, അമ്മയുടെ ചെരുപ്പ് എത്തി!","Amma's slipper came all the way to the moon!","ചന്ദ്രനിൽ ചെരുപ്പ്","emotion:fear "+hi,
 [sh(0,[MX,MZ],0,22,4.6,5.8,44,.2,base=60,kick=True,orbit=10),sh(.55,"unni",-6,10.5,4.9,4.9,36,.14,base=60,zoom=.72,shake=.8)],
 [off,do(0,night=1,dur=.01),put("unni",MX+1.6,MZ,-30,up=60,pose="panic",face="scared",rocket=1),slip(0,MX-7,70,MZ-22,18),slip(.02,MX-2.6,66,MZ-1.5,40,dur=1.4),do(0,sfx="rocket"),do(.55,"unni",turn=0,face="shock"),do(.55,sfx="gasp")],.25,loud=1.15)
line("unni","ഈ നാട്ടിൽ, അമ്മയുടെ ചെരുപ്പിന് ജിപിഎസ് ഉണ്ട്!","In this town, Amma's slipper has GPS!","ജിപിഎസ്",NOW,
 [sh(0,[0,4],8,24,3,6,46,.2,rise=2,orbit=-10),sh(.52,[0,6],-34,9,.7,.4,44,.16,base=5.4,kick=True)],
 [off,do(0,night=0,dur=.01),put("unni",0,5,0,pose="talk",face="shock"),slip(0,13,6,0,-90),slip(.02,-11,6.6,0,-90,dur=1.3),do(0,sfx="whoosh"),do(.52,"unni",show=False),slip(.52,0,5.4,6,0),do(.52,sfx="ding")],.25,say="ഈ നാട്ടിൽ, അമ്മയുടെ ചെരുപ്പിന് ജീ പീ എസ് ഉണ്ട്!")
line("unni","ഇന്നുവരെ, ആരും രക്ഷപ്പെട്ടിട്ടില്ല.","Until today, nobody has escaped it.","രക്ഷപ്പെട്ടിട്ടില്ല","emotion:fear prosody:pitch_low",
 [sh(0,"police",-10,14,4.7,4.6,42,.18,slide=1),sh(.45,"shop",12,12.5,4.7,4.6,40,.16,slide=-1),sh("end","unni",0,11,4.9,4.8,38,.1)],
 [off,*gone,put("police",6,2,-8,pose="scared",face="left"),do(0,sfx="heart"),do(.45,"police",show=False),put("shop",-4,1,8,.45,pose="ears",face="scared"),do("end","shop",show=False),put("unni",0,5,0,"end",pose="idle",face="right"),do("end",sfx="scratch")],.6,hush=[0,1])
# ---- the rules
line("unni","ഇതിന് മൂന്ന് നിയമം ഉണ്ട്. മൂന്നാമത്തേത് ഓർത്തുവെച്ചോ!","It has three rules. Remember the third one!","മൂന്നാമത്തേത്",NOW,
 [sh(0,"unni",-10,14,4.8,4.7,42,.14,slide=1),sh(.24,"unni",6,13,4.8,4.6,42,.12,card={"title":"AMMA GPS","rows":[["കള്ളം പറഞ്ഞാൽ ഓൺ · LIE = ON","1","#ff5a4a"],["എവിടെയും വരും · FOLLOWS YOU","2","#ffb02e"],["സോറി പറഞ്ഞാൽ ഓഫ് · SORRY = OFF","3","#8dffc0"]],"mark":3,"markAt":1.4})],
 [do(0,"unni",pose="talk",face="smile"),do(.24,sfx="pop"),do(.75,sfx="ding")],1.1)
# ---- it starts with one plate
line("unni","എല്ലാം തുടങ്ങിയത്, ഒരു പാത്രത്തിൽ നിന്നാണ്.","It all began with one plate.","പാത്രത്തിൽ",NOW,
 [sh(0,[HX,HZ+1],10,24,5.4,5,46,.16,orbit=-12),sh(.55,[HX-7.2,HZ+.6],14,12,3.4,4.4,42,.16,rise=2.4,kick=True)],
 [off,*home(),put("unni",*U,10,pose="phone",face="smile"),do(.55,"unni",show=False),do(.55,sfx="tick"),do("end",sfx="ding")],.45)
line("amma","ഉണ്ണീ! പാത്രം കഴുകിയോ?","Unni! Did you wash the dishes?","പാത്രം","emotion:determination "+SH,
 [sh(0,"amma",-10,13,2.2,4.6,42,.22,kick=True,shake=.7),sh(.55,[HX,HZ+1],0,21,4.8,4.5,44,.12,slide=1.5)],
 [put("amma",*A,-30,pose="rage",face="angry"),do(0,sfx="gasp"),do(.55,"unni",show=True,turn=35,pose="shock",face="shock")],.2,loud=1.25)
line("unni","ആ... കഴുകി, അമ്മേ!","Yeah... washed, Amma!","കഴുകി","emotion:contentment "+hi,
 [sh(0,"unni",16,12.5,4.8,4.7,40,.14),sh("end",[HX-7.2,HZ+.6],14,11,5,4.8,40,.14,zoom=.8)],
 [do(0,"amma",show=False),do(0,"unni",turn=20,pose="shrug",face="smug"),do("end","unni",show=False),do("end",sfx="pop")],.6,hush=["end",1])
line("unni","കഴുകിയിട്ടില്ല.","I had not washed them.","ഇല്ല","emotion:shame "+W,
 [sh(0,"unni",0,10,4.9,4.8,36,.16)],[do(0,"unni",show=True,turn=0,pose="guilty",face="left"),do("end","unni",face="right"),do("end",sfx="ding")],.5,hush=[0,1],loud=.9)
line("amma","ഉറപ്പാണോ?","Are you sure?","ഉറപ്പാണോ","emotion:determination prosody:pitch_low",
 [ots(0,A,U,1,6.5,2.0,push=.2)],[do(0,"unni",turn=70,pose="idle",face="scared"),do(0,"amma",show=True,turn=-70,pose="proud",face="squint"),do(0,sfx="heart")],.45,hush=[0,1])
line("unni","അമ്മയാണേ സത്യം!","I swear on you, Amma!","സത്യം","emotion:pride "+hi,
 [sh(0,"unni",26,12.5,4.8,4.7,40,.14,slide=1)],[do(0,"amma",show=False),do(0,"unni",turn=20,pose="proud",face="smug"),do("end","unni",face="scared"),do("end",sfx="scratch")],.35)
line("amma","കള്ളം!","Lie!","കള്ളം","emotion:anger "+SH,
 [sh(0,"amma",-6,11,3.4,4.8,38,.2,kick=True,shake=1.4,zoom=.75),sh("end",[HX,HZ+1.5],0,9.5,.8,.4,42,.2,base=5.6,kick=True)],
 [do(0,"unni",show=False),do(0,"amma",show=True,turn=-10,pose="point",face="angry"),do(0,sfx="boom"),do("end","amma",show=False),slip("end",HX,2.6,HZ+1.5,0),slip("end",HX,5.6,HZ+1.5,0,dur=.5),do("end",sfx="powerup")],.9,loud=1.5,hush=["end",1])
line("box","ലൊക്കേഷൻ കിട്ടി.","Location found.","ലൊക്കേഷൻ",GPS,
 [sh(0,[HX,HZ+1.5],-26,8.5,.5,.3,42,.16,base=5.6,orbit=16),sh("end","unni",0,9.6,4.9,4.8,36,.12,zoom=.7,shake=.8)],
 [put("unni",*U,0,"end",pose="shock",face="scared"),slip("end",HX+3,20,HZ,0),do(0,sfx="ding"),do("end",sfx="sting")],.55,hush=[0,1],stickers=[tag(0,"GPS ON")])
# ---- the chase
line("unni","അയ്യോ! വിട്ടോ!","Oh no! Run!","വിട്ടോ","emotion:fear "+SH,
 [sh(0,[-1,5],-24,20,4.4,4.2,46,.14,kick=True,shake=1.2,slide=3),sh(.6,[4,5],40,15,2,4.6,46,.2,shake=1)],
 [off,do(0,prop="dishes",show=False),put("unni",-9,5,90,pose="panic",face="scared"),do(.02,"unni",to=[9,5],dur=2.1,run=True),slip(0,-19,4.6,5,90),slip(.02,2.5,4.6,5,90,dur=2.1),do(0,sfx="whoosh"),do(.1,sfx="rocket")],.45,loud=1.3)
line("police","നിൽക്ക്! എന്താ പ്രശ്നം?","Stop! What is the problem?","നിൽക്ക്","emotion:determination "+SH,
 [sh(0,"police",10,14,2.2,4.8,42,.18,kick=True),sh(.5,[7.6,4],0,19,4.7,4.5,44,.12,slide=-1.5)],
 [off,*gone,put("police",9.8,4,-14,pose="halt",face="angry"),do(0,sfx="whistle"),put("unni",5.2,4.6,30,.5,pose="scared",face="scared")],.15,loud=1.1)
line("unni","അമ്മയുടെ ചെരുപ്പ്!","Amma's slipper!","ചെരുപ്പ്","emotion:fear "+hi,
 [sh(0,"unni",-8,11.5,4.8,4.8,38,.18,shake=.6),sh("end","police",4,9.6,4.9,4.8,36,.08)],
 [do(0,"police",show=False),do(0,"unni",turn=0,pose="panic",face="cry"),do("end","unni",show=False),do("end","police",show=True,turn=0,pose="idle",face="shock"),do("end",sfx="heart")],.7,hush=["end",1])
line("police","എന്നാ... ഞാനും ഓടാം!","In that case... I'll run too!","ഞാനും","emotion:fear "+hi,
 [sh(0,"police",-8,11.5,4.8,4.8,38,.14),sh(.5,[0,5],-16,24,4.4,4.6,46,.12,kick=True,slide=3)],
 [do(0,"police",face="scared",pose="scared"),put("police",-3,3.4,90,.5,pose="panic",face="scared"),put("unni",-8,5.6,90,.5,pose="panic",face="scared"),do(.51,"police",to=[13,3.4],dur=1.7,run=True),do(.51,"unni",to=[8,5.6],dur=1.7,run=True),slip(.5,-19,5,4.4,90),slip(.51,-2,5,4.4,90,dur=1.7),do(.5,sfx="rocket"),do(.5,sfx="crowd")],.55)
line("unni","ഓട്ടോയിൽ കയറി. ഇനി കിട്ടില്ല!","I got into an auto. It can't get me now!","ഓട്ടോയിൽ","emotion:relief "+hi,
 [sh(0,[FX,1],-6,27,4.6,5.4,46,.18,slide=2),sh(.6,"unni",12,12,4.8,4.7,40,.14)],
 [off,*gone,do(0,prop="auto",to=[FX-9,0,1.5,60]),do(.02,prop="auto",to=[FX+2.6,0,1.5,60],dur=1.4),put("unni",FX-2.6,4,14,pose="cheer",face="laugh"),do(0,sfx="horn"),do(.6,"unni",pose="proud",face="smug")],.25,around="crowd")
line("box","ഇടത്തോട്ട് തിരിയുക.","Turn left.","ഇടത്തോട്ട്",GPS,
 [sh(0,[FX-7,4],30,10,.6,.3,44,.18,base=5.2,kick=True),sh(.55,[FX-2.4,4],0,19,4.7,4.8,44,.12)],
 [do(0,"unni",show=False),slip(0,FX-9,5.2,4,90),slip(.02,FX-6.6,5.2,4,90,dur=.8),do(0,sfx="ding"),do(.55,"unni",show=True,turn=-60,pose="shock",face="scared"),do(.55,sfx="gasp")],.4,hush=[0,1],stickers=[tag(0,"200 m")])
line("unni","ബീച്ചിൽ ഒളിച്ചു. അനങ്ങാതെ നിന്നാൽ, കാണില്ല.","I hid at the beach. If I don't move, it can't see me.","അനങ്ങാതെ","emotion:fear "+W,
 [sh(0,[BX,BZ-3],10,27,4,5.4,46,.18,orbit=-10),sh(.5,"unni",-6,11,4.8,4.7,38,.14),sh("end",[BX-.4,BZ],0,17,4.8,5,42,.08)],
 [off,*gone,put("unni",BX+1.4,BZ,0,pose="idle",face="squint"),do(0,sfx="waves"),do(.5,"unni",pose="guilty",face="left"),do("end","unni",face="right"),slip("end",BX-7,6.2,BZ-3,60),slip("end",BX-2.2,6.2,BZ-1,35,dur=.6)],.8,hush=[.5,1],around="night")
line("box","ഉണ്ണി. രണ്ട് മീറ്റർ.","Unni. Two metres.","രണ്ട്",GPS,
 [sh(0,[BX-2.2,BZ-1],16,8.6,.5,.3,40,.16,base=6.2),sh("end","unni",0,9.4,4.9,4.8,35,.1,zoom=.7,shake=1)],
 [do(0,"unni",show=False),do(0,sfx="ding"),slip("end",BX-20,6,BZ,0),do("end","unni",show=True,face="shock",pose="shock"),do("end",sfx="sting")],.5,hush=[0,1],stickers=[tag(0,"2 m")])
line("unni","ഇനി, ഒറ്റ വഴിയേ ഉള്ളൂ!","Now there is only one way left!","ഒറ്റ","emotion:determination "+hi,
 [sh(0,"unni",-12,14,2,5.2,44,.22,kick=True),sh(.6,[0,3],8,30,2.4,10,50,.1,shake=1.8,rise=3)],
 [off,*gone,put("unni",0,5,0,pose="ready",face="angry",rocket=1),do(0,sfx="heart"),do(.6,"unni",rocket=2,pose="fly",face="scared",up=26,dur=1.1),do(.6,sfx="rocket"),do(.6,sfx="boom")],.55,loud=1.1)
# ---- the moon
line("unni","ഹാവൂ! ചന്ദ്രനിൽ എത്തി!","Phew! I made it to the moon!","ചന്ദ്രനിൽ","emotion:relief "+hi,
 [sh(0,[MX,MZ-2],0,27,3.6,7,46,.16,base=60,orbit=12),sh(.55,"unni",10,12.5,4.8,4.7,40,.14,base=60)],
 [do(0,night=1,dur=.01),put("unni",MX+1.6,MZ,-10,up=60,pose="slump",face="smile",rocket=1,smoke=1),do(0,sfx="magic"),do(.55,"unni",pose="cheer",face="laugh",turn=6)],.2,bgm=.5)
line("unni","ഇവിടെ... റേഞ്ച് പോലും ഇല്ല!","There isn't even a signal here!","റേഞ്ച്","emotion:pride "+hi,
 [sh(0,"unni",-10,11.5,4.8,4.8,38,.14,base=60),sh("end",[MX,MZ],0,21,4.6,5.8,44,.12,base=60)],
 [do(0,"unni",turn=0,pose="proud",face="smug",smoke=0),slip("end",MX-8,76,MZ-42,14),slip("end",MX-2.6,66,MZ-1.4,38,dur=1.3),do("end",sfx="tick")],1.6,hush=["end",1])
line("box","നിങ്ങൾ ലക്ഷ്യസ്ഥാനത്ത് എത്തി.","You have arrived at your destination.","ലക്ഷ്യസ്ഥാനത്ത്",GPS,
 [sh(0,[MX-2.6,MZ-1.4],14,8.6,.5,.3,40,.18,base=66,kick=True),sh("end","unni",0,9.4,4.9,4.9,35,.1,base=60,zoom=.7,shake=.8)],
 [do(0,"unni",show=False),do(0,sfx="ding"),slip("end",MX-20,66,MZ,0),do("end","unni",show=True,turn=0,pose="shock",face="shock"),do("end",sfx="sting")],.65,hush=[0,1],stickers=[tag(0,"0 m")])
line("box","ഹസ്! ഹസ്! ഹസ്!","Huss! Huss! Huss!","ഹസ്","emotion:elation style:shouting prosody:pitch_high",
 [sh(0,[MX,MZ],0,17.5,4.4,5,44,.16,base=60,shake=1.4,kick=True),sh(.55,"unni",-14,12.5,4.4,4.8,42,.2,base=60,shake=1.4)],
 [slip(0,MX-2.4,65.2,MZ+.4,70),do(0,"unni",turn=-50,pose="ears",face="scared"),do(0,sfx="boom"),do(.55,"unni",turn=0,pose="panic",face="cry")],.2,say="ഹസ്! ഹസ്! ഹസ്!",chant=3,every=.32,thump=False,loud=1.4)
line("unni","നിൽക്ക്! മൂന്നാമത്തെ നിയമം!","Wait! The third rule!","മൂന്നാമത്തെ","emotion:surprise "+hi,
 [sh(0,"unni",8,11,4.8,4.8,38,.2,base=60,kick=True,zoom=.75)],[slip(0,MX-20,66,MZ,0),do(0,"unni",turn=0,pose="halt",face="shock"),do(0,sfx="scratch"),do(.5,sfx="ding")],.35,hush=[0,1],stickers=[tag(.35,"SORRY = OFF","#8dffc0")])
line("unni","സോറി അമ്മേ! ഞാൻ കഴുകാം!","Sorry, Amma! I will wash them!","സോറി കഴുകാം","emotion:helplessness "+SH,
 [sh(0,[MX,MZ-3],0,26,6.4,5,46,.2,base=60,kick=True,shake=.6),sh(.45,"unni",0,9.6,4.9,4.8,36,.2,base=60)],
 [slip(0,MX-2.4,65.6,MZ+.2,60),do(0,"unni",turn=0,pose="panic",face="cry"),slip(.45,MX-20,66,MZ,0)],.3,loud=1.2)
line("box","ട്രിപ്പ് അവസാനിച്ചു.","Trip ended.","ട്രിപ്പ്",GPS,
 [sh(0,[MX-.6,MZ+1],-12,13,2.4,2.6,42,.16,base=60)],
 [do(0,"unni",show=False),slip(0,MX-.6,64.4,MZ+1,16),slip(.35,MX-.6,60.4,MZ+1,16,dur=.35,open=1),do(0,sfx="powerdown"),do(.72,sfx="bounce")],.55,hush=[0,1],stickers=[tag(0,"GPS OFF","#8dffc0")])
# ---- home again
line("amma","മിടുക്കൻ! ഇനി, തുണിയും!","Good boy! Now, the clothes too!","തുണിയും","emotion:amusement "+hi,
 [sh(0,[HX-.4,HZ+1],4,25,5,4.8,46,.12,orbit=-6),sh(.5,"amma",-8,11.5,4.8,4.7,38,.14),sh("end","unni",4,10.6,4.8,4.7,38,.08)],
 [off,*home(0,1),put("unni",*U,25,pose="slump",face="sad"),put("amma",*A,-25,pose="proud",face="smug"),slip(0,HX+5.6,.4,HZ+3,-20,open=1),do(0,sfx="bell"),do(.5,"unni",show=False),do("end","amma",show=False),do("end","unni",show=True,turn=0,face="cry"),do("end",sfx="down")],.6)
line("unni","അമ്മേ, ഈ ചെരുപ്പ് എവിടുന്ന് കിട്ടി?","Amma, where did you get this slipper?","എവിടുന്ന്","emotion:confusion "+hi,
 [ots(0,U,A,-1,6.5,2.0,push=.14)],[do(0,"amma",show=True,turn=-70,pose="idle",face="smile"),do(0,"unni",turn=70,pose="talk",face="sad")],.25)
line("amma","എന്റെ അമ്മ പഠിപ്പിച്ചതാ. ഞാനും ചന്ദ്രനിൽ പോയിട്ടുണ്ട്!","My mother taught me. I have been to the moon too!","ഞാനും ചന്ദ്രനിൽ","emotion:affection prosody:expressive_high",
 [sh(0,"amma",-10,12.5,4.8,4.6,40,.16),sh(.45,[MX,MZ],0,21,4.6,5.6,44,.18,base=60,memory=1,lean=8),sh("end","unni",0,9.8,4.9,4.8,36,.12,zoom=.75)],
 [do(0,"unni",show=False),do(0,"amma",turn=-10,pose="talk",face="smile"),do(.45,night=1,dur=.01),put("amma",MX+1.8,MZ,-20,.45,up=60,pose="panic",face="scared",rocket=1),slip(.45,MX-8,70,MZ-14,20,"slipper2"),slip(.46,MX-2.4,66,MZ-1,40,"slipper2",dur=1),do(.45,sfx="rocket"),do("end",night=0,dur=.01),do("end",prop="slipper2",show=False),do("end","amma",show=False,rocket=0,up=0),do("end","unni",show=True,turn=0,pose="shock",face="shock"),do("end",sfx="gasp")],.75)
line("box2","അമ്മൂമ്മ... ഓൺലൈൻ ആണ്.","Grandma... is online.","അമ്മൂമ്മ",GPS,
 [sh(0,[HX,HZ+2],-20,9,.5,.3,42,.2,base=5.8,kick=True,orbit=14),sh("end","amma",0,10.6,4.9,4.7,37,.1,zoom=.7,shake=.8)],
 [do(0,"unni",show=False),slip(0,HX,7.6,HZ+2,0,"slipper2"),slip(.02,HX,5.8,HZ+2,0,"slipper2",dur=.5),do(0,sfx="powerup"),do("end",prop="slipper2",show=False),put("amma",*A,0,"end",pose="shock",face="shock"),do("end",sfx="sting")],.9,hush=[0,1],stickers=[tag(0,"GPS ON","#ffd76a")])
line("amma","അയ്യോ! ഉണ്ണീ, വിട്ടോ!","Oh no! Unni, run!","വിട്ടോ","emotion:fear "+SH,
 [sh(0,"amma",-6,12,3,4.8,40,.2,kick=True,shake=1.2),sh(.42,[-1,5],-20,23,4.4,4.6,46,.14,kick=True,shake=1.2,slide=3)],
 [do(0,"amma",pose="panic",face="scared"),do(.42,prop="dishes",show=False),do(.42,prop="slipper",show=False),put("amma",-5,3.6,90,.42,pose="panic",face="scared"),put("unni",-10,5.6,90,.42,pose="panic",face="scared"),do(.43,"amma",to=[11,3.6],dur=2,run=True),do(.43,"unni",to=[6,5.6],dur=2,run=True),slip(.42,-21,5.4,4.6,90,"slipper2"),slip(.43,-3.4,5.4,4.6,90,"slipper2",dur=2),do(.42,sfx="rocket"),do(.42,sfx="crowd")],1.1,loud=1.35)
# ---- the one-minute cut: which lines stay (numbers of the long version)
import glob,shutil
KEEP=[1,2,4,6,7,10,11,12,13,14,15,16,17,18,21,23,24,27,28,29,30,31,32,33]; A_=lambda n:L[n-1]
A_(4).update(text="നിയമം മൂന്ന്. മൂന്നാമത്തേത് ഓർത്തോ!",en="Three rules. Remember the third one!",pause=.9); A_(4)['do'][:0]=[off,*gone,put("unni",0,5,0)]
A_(6)['do'][:0]=[off,*gone,*home(),put("unni",*U,10,pose="phone",face="smile")]
A_(10)['do'].insert(1,do(0,"unni",show=True))
A_(23).update(text="ചന്ദ്രനിൽ... റേഞ്ച് പോലും ഇല്ല!",en="On the moon... there isn't even a signal!",keys=["ചന്ദ്രനിൽ","റേഞ്ച്"],pause=1.25,bgm=.5); A_(23)['do'][:0]=[off,*gone,do(0,night=1,dur=.01),put("unni",MX+1.6,MZ,0,up=60,rocket=1),do(0,sfx="magic")]; A_(23)['shots'][0].update(dist=15,look=4.9,orbit=12)
A_(27)['stickers']=[tag(0,"SORRY = OFF","#8dffc0")]
for n,v in {7:.45,11:.7,12:.4,13:.3,15:.5,16:.45,18:.3,21:.45,24:.5,28:.4,29:.4,30:.15,31:.5,32:.7,33:.75}.items(): A_(n)['pause']=v
R='stories/10-amma-slipper/voice'; os.makedirs(R,exist_ok=True); [os.remove(f) for f in glob.glob(R+'/line*.wav')]
for i,n in enumerate(KEEP,1):   # the recordings that were already good
    if n not in (4,23): shutil.copy(glob.glob(f'E:/AI-Instagram/Roblox-Video-Setup/work/10-amma-slipper/voice/line{n:02d}-*.wav')[0],f'{R}/line{i:02d}.wav')
L=[A_(n) for n in KEEP]
S={"title":old['title'],"language":"ml","tune":"tiptoe","post":"അമ്മയുടെ ചെരുപ്പിൽ നിന്ന് ചന്ദ്രനിൽ പോയാലും രക്ഷയില്ല! 🩴🚀\nനിങ്ങൾ എവിടെയാ ഒളിക്കാറ്? കമന്റ് ചെയ്യൂ, ഓടിയിട്ടുള്ള കൂട്ടുകാരനെ ടാഗ് ചെയ്യൂ 👇\n\n#malayalamcomedy #malayalamreels #hushushus #inthistown #bloxmachan","look":"studio","film":{"samples":8,"shutter":.15},"sound":"wide","sets":True,"captions":"word","captionY":.73,
"outro":{"title":"നിങ്ങളെ പിടിച്ചിട്ടുണ്ടോ?","note":"അടുത്ത കഥയ്ക്ക് ഫോളോ ചെയ്യൂ!","len":2.2,"name":"Blox Machan | ബ്ലോക്സ് മച്ചാൻ"},"music":{"volume":0},"voice":{"style":"talk","seed":7,"tempo":1.0,"gap":.12}}
for l in L:
    e=1-l['pause']/(l['pause']+max(1.0,len(l['text'])/15)); late=[q['at'] for q in l['shots']+l['do'] if q['at']!='end' and q['at']>e and any(z['at']=='end' for z in l['shots'])]
    if late: print('TOO LATE',l['en'],late,round(e,2))
j=lambda o:json.dumps(o,ensure_ascii=False)
b='{\n'+''.join(f'  {j(k)}: {j(v)},\n' for k,v in S.items())+'  "characters": {\n'+',\n'.join(f'    {j(k)}: {j(v)}' for k,v in C.items())+'\n  },\n  "lines": [\n'+',\n'.join('    '+j(l) for l in L)+'\n  ]\n}\n'
json.loads(b); open(P,'w',encoding='utf-8',newline='\n').write(b); print(len(L),'lines',sum(len(l['shots']) for l in L),'shots')
