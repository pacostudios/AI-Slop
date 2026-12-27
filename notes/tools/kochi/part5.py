from base import *
C['roshan']['bike']=True; C['principal']['power']='all'; C['roshan']['plaster']=True
ST1=[HX-5.4,0,HZ-12.4,12]; ST2=[HX+5.4,0,HZ-12.4,-12]; PR=[HX,HZ-11]; BX,BZ=RX+3,RZ+6
def stones(at,k=1): return [prop(at,"stone1",ST1,k,dur=.01),prop(at,"stone2",ST2,k,dur=.01),put("meera",ST1[0],ST1[2],12,at,pose="slump",face="sad"),put("freddy",ST2[0],ST2[2],-12,at,pose="scared",face="cry")]
def suck(at): return [prop(at,"beam2",[ST1[0],4.4,ST1[2],PR[0]-.8,5.6,PR[1]],1),prop(at,"beam1",[ST2[0],4.4,ST2[2],PR[0]+.8,5.6,PR[1]],1)]
def nostones(at): return [*gone(at,"stone1","stone2","beam1","beam2"),do(at,["meera","freddy","principal"],show=False,spark=0)]
def riders(at,z,turn,**k): d=-1 if turn==180 else 1; return [put("roshan",BX,z,turn,at,up=.6,hold="bike",pose="sit",**k),put("jithu",BX,z-2*d,turn,at,up=.62,hold="bike2",pose="sit"),bug(at,BX+1.5*d,z+.4*d,4.9,turn,.42,hold="cap")]
jam=lambda at,o,dur=.01:prop(at,"jam",[0,0,0,0],o,dur=dur); EL=[RX+8.2,0,RZ+1,0,0]; E2=[RX+8.2,0,RZ+1,0,1]
# ---- the hook
line("jithu","പന്ത്രണ്ട് മണിക്ക്, മീരയുടെ പവർ തീരും!","At twelve o'clock, Meera's power ends!","പന്ത്രണ്ട് പവർ","emotion:fear "+hi,
 [sh(0,[HX,HZ-13],0,29,6,6.4,48,.24,kick=True,rise=1),sh(.55,[ST1[0],ST1[2]],6,14,4.6,4.6,42,.2,shake=.5)],
 [clean,off(),do(0,night=.55,empty=1,statue=0,dur=.01),*stones(0),*suck(0),put("principal",*PR,0,pose="cheer",face="laugh",spark=2),do(0,sfx="drain"),do(0,sfx="gasp"),do(.55,sfx="heart"),do(.55,"meera",face="cry")],.2,loud=1.1)
line("jithu","രക്ഷിക്കാൻ ആകെയുള്ളത്... ഞങ്ങൾ മൂന്ന് പേർ!","And the only ones who can save her... are us three!","മൂന്ന്","emotion:determination "+hi,
 [sh(0,[RX+3,RZ+7],-8,18,1.6,5.2,46,.24,kick=True,orbit=14),sh("end",[RX+3.2,RZ+8],0,8,4.9,4.6,42,.1)],
 [*nostones(0),do(0,night=1,empty=0,dur=.01),put("jithu",RX+1.3,RZ+7,8,pose="proud",face="angry",spark=1),put("roshan",RX+5,RZ+7,-8,pose="proud",face="angry"),bug(0,RX+3.2,RZ+9.6,4.2,0),do(0,sfx="boom"),do("end",["jithu"],face="left",spark=0,pose="idle"),do("end","roshan",face="squint",pose="idle"),do("end",sfx="buzz")],.45)
line("roshan","എന്റെ തീ... പോയി.","My fire... is gone.","തീ","emotion:sadness "+W,
 [sh(0,"roshan",-8,11.5,4.7,4.6,40,.16)],[do(0,["jithu","kuttappan"],show=False),do(0,"roshan",pose="hold",face="sad",turn=0,smoke=1),do(0,sfx="switch"),do(.5,sfx="switch"),do(.6,sfx="pop")],.3,hush=[0,1])
line("kuttappan","സ്വാഗതം! ഇനി നീയും F ടയർ!","Welcome! Now you are F tier too!","F സ്വാഗതം","emotion:enthusiasm prosody:pitch_low",
 [sh(0,[RX+3.2,RZ+8],-14,5.8,.9,.95,42,.16,base=4.2,orbit=12),sh("end","roshan",6,9.8,4.8,4.8,38,.05)],[do(0,"roshan",show=False,smoke=0),bug(0,RX+3.2,RZ+8,4.2,-10),do(0,sfx="magic"),do("end","kuttappan",show=False),do("end","roshan",show=True,face="squint",pose="idle"),do("end",sfx="ding")],.55,hush=["end",1],say="സ്വാഗതം! ഇനി നീയും എഫ് ടയർ!")
# ---- the race, two seconds long
line("roshan","ബൈക്കുണ്ട്! പത്ത് മിനിറ്റ് മതി!","I have a bike! Ten minutes is enough!","ബൈക്കുണ്ട് പത്ത്","emotion:pride "+SH,
 [sh(0,[BX,RZ-29],-24,14,3.6,4.2,44,.16,kick=True),sh(.45,"roshan",16,16,2.4,4.2,46,.1,shake=1.4,orbit=-26)],
 [jam(0,2),*riders(0,RZ-29,0,face="smug"),do(0,"jithu",face="smile"),do(0,sfx="engine"),do(.45,"roshan",to=[BX,RZ+16],dur=2.4),do(.45,"jithu",to=[BX,RZ+14],dur=2.4,face="scared"),do(.45,"kuttappan",to=[BX+1.5,RZ+16.4],dur=2.4),do(.45,sfx="engine"),do(.45,sfx="whoosh")],.35,loud=1.1)
line("jithu","ഞങ്ങൾ ഒരു കാര്യം മറന്നു. ഇത്... കൊച്ചിയാണ്.","We forgot one thing. This is... Kochi.","കൊച്ചിയാണ്","emotion:contentment prosody:expressive_low",
 [sh(0,[BX,RZ+7],176,12,4.8,4.8,42,.12),sh(.5,[BX,RZ-2],0,29,9.6,5,50,.2,rise=3.4)],
 [jam(0,0),*riders(0,RZ+7,180,face="shock"),do(0,"jithu",face="shock"),do(0,sfx="scratch"),do(.5,sfx="horn"),do("end",sfx="horn")],.5,hush=[0,1])
line("roshan","രാത്രി പതിനൊന്നരയ്ക്കും ബ്ലോക്കോ?!","A block at half past eleven at night?!","ബ്ലോക്കോ പതിനൊന്നരയ്ക്കും","emotion:surprise "+SH,
 [sh(0,"roshan",8,12,5,4.9,42,.08,zoom=.8,shake=.5),sh(.6,[RX+5,RZ-5.4],-20,13,9,4,44,.14)],
 [do(0,"kuttappan",show=False),do(0,"roshan",face="shock"),put("suresh",RX+5,RZ-9.2,180,.6,up=3.35,pose="sleep",face="sleepy"),do(.6,["roshan","jithu"],show=False,hold=None),do(.6,sfx="pop")],.45,loud=1.1)
line("kuttappan","ഞാൻ ചത്തത് ഇവിടെയാ! നല്ല ഓർമ്മകൾ!","This is where I died! Good memories!","ഇവിടെയാ ഓർമ്മകൾ","emotion:affection prosody:pitch_low",
 [sh(0,[RX+3.3,RZ+7.4],-8,10.5,2.6,1.7,44,.12,orbit=10)],[do(0,"suresh",show=False),prop(0,"wreath",[RX+2.6,0,RZ+7,8],1),bug(0,RX+4.4,RZ+7.8,1.4,-24,.42),do(0,sfx="ding")],.3)
line("roshan","ഇത് മാറ്റാൻ, ഒരു ആന വേണ്ടിവരും!","It would take an elephant to clear this!","ആന","emotion:disgust "+hi,
 [sh(0,"roshan",-10,13,4.8,4.7,42,.14,slide=1),sh("end","jithu",0,9.6,4.9,4.9,36,.16)],[*gone(0,"wreath"),do(0,"kuttappan",show=False),put("roshan",RX+4.6,RZ+7,-14,pose="shrug",face="angry"),do("end","roshan",show=False),put("jithu",RX+2,RZ+7,30,"end",pose="idle",face="right"),do("end","jithu",turn=0,face="shock",dur=.5),do("end",sfx="ding")],.7,hush=["end",1])
line("jithu","മീര ചോദിച്ചില്ലേ... ഒരു ആന ആണെങ്കിലോ?","Didn't Meera ask... what if it was an elephant?","ആന","emotion:awe "+W,
 [sh(0,[YX-1,YZ+1],-8,12.5,4.7,4.4,42,.14,memory=1,lean=8),sh(.55,"jithu",8,11,4.8,4.8,40,.2)],[do(0,"jithu",show=False),do(0,night=0,dur=.01),put("meera",YX-1,YZ+1,8,pose="talk",face="smile"),do(0,sfx="magic"),do(.55,night=1,dur=.01),do(.55,"meera",show=False),put("jithu",RX+2,RZ+7,0,.55,pose="ready",face="smug"),do(.55,sfx="boom")],.2,hush=[0,1])
line("kuttappan","വേണ്ട! അത്ര വലുതിനെ വിളിച്ചാൽ, നീ തളർന്നു വീഴും!","Don't! Call something that big and you will collapse!","തളർന്നു","emotion:fear prosody:pitch_low",
 [sh(0,[RX+3.4,RZ+8],-16,5.4,.9,.95,42,.2,base=4.2)],[do(0,"jithu",show=False),bug(0,RX+3.4,RZ+8,4.2,-20,sfx="buzz"),do(.3,sfx="heart")],.15)
# ---- Kunjunni
line("jithu","കുഞ്ഞുണ്ണീ!!","Kunjunni!!","കുഞ്ഞുണ്ണീ","emotion:determination "+SH,
 [sh(0,"jithu",-6,14,1.7,4.6,44,.26,kick=True,shake=1),sh("end",[RX+5,RZ+3],0,22,7,2.6,48,.12)],[do(0,"kuttappan",show=False),do(0,"jithu",show=True,pose="cheer",face="angry",spark=1),do(0,sfx="magic"),do(0,zap="#7affc0"),prop("end","elephant",EL,.03,dur=.01),do("end","jithu",pose="ready",turn=150,dur=.2),put("roshan",RX+4.6,RZ+9,180,"end",pose="scared",face="scared"),do("end",sfx="powerdown")],.9,loud=1.35)
line("roshan","ഒന്നും വന്നില്ലല്ലോ.","Nothing came.","ഒന്നും","emotion:confusion",
 [sh(0,"roshan",8,12,4.8,4.7,42,.1),sh("end",[RX+3,RZ+8],-8,6,1.7,1,42,.1,shake=2)],[do(0,"jithu",show=False),prop(0,"elephant",EL,0,dur=.01),do(0,"roshan",turn=0,pose="shrug",face="left",dur=.01),do(0,sfx="cricket"),do("end","roshan",show=False),prop("end","glass",[RX+3,0,RZ+8,0],1,dur=.01),do("end",sfx="rumble")],.95,hush=[0,1])
line("roshan","ഇതാണോ... കുഞ്ഞുണ്ണി?!","THIS is... the tiny little one?!","കുഞ്ഞുണ്ണി","emotion:awe "+hi,
 [sh(0,[RX+6.6,RZ+3],-4,29,2,3.4,52,.12,kick=True,shake=2.2,rise=1.6,tilt=5.4),sh(.4,[RX+3.4,RZ+13],-6,13,4.6,4.8,46,.1,shake=.8,zoom=.84),sh("end",[RX+7.4,RZ+5],10,22,1.6,9.6,52,.2,orbit=-18)],
 [*gone(0,"glass"),put("jithu",RX+1.6,RZ+12,160,pose="idle",spark=1),put("roshan",RX+4.4,RZ+13,185,pose="idle",face="shock"),prop(0,"elephant",EL,0,dur=.01),prop(.02,"elephant",EL,1,dur=1.0),do(0,sfx="rumble"),do(0,sfx="crack"),do(.1,zap="#7affc0"),do(.4,["jithu","roshan"],turn=-10,pose="shock",face="shock",dur=.01),do(.4,sfx="gasp"),do("end",["jithu","roshan"],show=False),prop("end","elephant",E2,1,dur=.6),do("end",sfx="trumpet"),do("end",sfx="boom")],1.6,loud=1.1)
line("suresh","ചേട്ടാ, ആനയ്ക്ക് ലൈസൻസുണ്ടോ?","Brother, does the elephant have a licence?","ലൈസൻസുണ്ടോ","emotion:confusion",
 [sh(0,"suresh",-8,12,4.7,4.6,40,.14,kick=True,slide=1)],[put("suresh",RX-1,RZ+10,8,pose="hold",hold="tea",face="squint"),do(0,sfx="pop")],.45,hush=[0,1],stickers=[name(0,"SURESH","#ffe08a",1.3)])
line("jithu","ചരിത്രത്തിൽ ആദ്യമായി... കൊച്ചിയിൽ ബ്ലോക്ക് മാറി!","For the first time in history... the Kochi block cleared!","ബ്ലോക്ക് മാറി","emotion:elation "+SH,
 [sh(0,[RX-6,RZ-10],4,32,9,5.4,52,.14,kick=True,shake=1.2),sh(.5,[RX-8,RZ-26],6,25,5.4,4.4,50,.2,shake=.8,rise=2),sh("end",[RX+1,RZ+11],0,17,4.6,5,46,.14)],
 [do(0,"suresh",show=False,hold=None),prop(0,"elephant",E2,1,dur=.01),jam(.05,1,2.6),do(0,sfx="trumpet"),do(.2,sfx="whoosh"),do(.4,sfx="whoosh",way=-1),do(.6,sfx="whoosh"),do(.5,sfx="horn"),put("suresh",RX+3.8,RZ+11,-10,"end",pose="cheer",face="cry"),put("jithu",RX-1.4,RZ+11,8,"end",pose="cheer",face="laugh"),do("end",sfx="crowd")],.8,loud=1.2)
line("jithu","പക്ഷേ, എന്റെ കാലുകൾ... നിൽക്കുന്നില്ല.","But my legs... won't hold me.","കാലുകൾ","emotion:sadness "+W,
 [sh(0,[RX+8,RZ+12],-10,14,4,3.4,42,.18,roll=5)],[do(0,"suresh",show=False),prop(0,"elephant",EL,1,dur=.7),put("jithu",RX+8,RZ+12.4,-4,pose="slump",face="sad",spark=0),do(.45,"jithu",pose="sulk",face="sleepy"),do(.45,sfx="down"),do(.6,sfx="heart")],.3,hush=[0,1])
# ---- the hall
line("jithu","സാറേ! മീരയെ വിട്!","Sir! Let Meera go!","മീരയെ","emotion:anger "+SH,
 [sh(0,[HX,HZ+10],180,20,3,6,50,.24,kick=True,shake=1.2)],[do(0,night=.6,empty=1,dur=.01),prop(0,"elephant",[HX,0,HZ+21,180,1],1,dur=.01),put("jithu",HX-2,HZ+9,180,pose="point",face="angry",spark=1),put("roshan",HX+2.2,HZ+10,180,pose="rage",face="angry"),bug(0,HX+.2,HZ+8,5,180),do(0,sfx="trumpet"),do(0,sfx="boom")],.2,loud=1.2)
line("principal","അഞ്ച് മിനിറ്റ് നേരത്തെയോ? കൊച്ചിക്കാരനല്ലേ നീ?","Five minutes early? Aren't you from Kochi?","നേരത്തെയോ കൊച്ചിക്കാരനല്ലേ","emotion:confusion prosody:pitch_low",
 [sh(0,[PR[0],PR[1]],0,19,4.8,5.2,46,.16),sh(.5,"principal",8,10.5,4.8,4.8,40,.12)],[do(0,["jithu","roshan","kuttappan"],show=False),*gone(0,"elephant"),*stones(0),*suck(0),put("principal",*PR,0,pose="eat",face="shock",spark=0),do(0,sfx="scratch"),do(.5,"principal",face="squint",pose="shrug")],.45,hush=[0,1])
line("principal","നിന്റെ പവറും... ഇങ്ങ് താ!","Your power too... give it here!","പവറും","emotion:anger "+SH,
 [sh(0,[HX+.3,HZ+6.5],16,21,3.6,4.6,46,.16,kick=True,shake=1),sh(.6,[HX,HZ+14],180,27,6,7.4,50,.1,shake=1.8)],
 [*gone(0,"stone1","stone2","beam1","beam2"),do(0,["meera","freddy"],show=False),put("principal",HX+2.8,HZ+5,-40,pose="halt",face="angry",spark=2),put("jithu",HX-2.4,HZ+8,130,pose="shock",face="shock",spark=1),do(0,sfx="whoosh"),do(0,zap="#ff5ad0"),prop(.05,"beam4",[HX-2.2,4,HZ+8,HX+2.4,4.4,HZ+5.4],1,dur=.1),do(.05,sfx="drain"),do(.6,["principal","jithu"],show=False,spark=0),*gone(.6,"beam4"),prop(.6,"elephant",[HX,0,HZ+19,180,0],1,dur=.01),prop(.62,"elephant",[HX,0,HZ+19,180,1],0,dur=1.3),do(.6,sfx="trumpet"),do("end",sfx="powerdown")],1.0,loud=1.25)
line("kuttappan","എന്റെ ജിത്തുവിനെ... തൊടരുത്!!","Don't you touch... my Jithu!!","ജിത്തുവിനെ തൊടരുത്","emotion:anger "+SH,
 [sh(0,[HX-1,HZ+8],-10,5.6,.9,1.0,42,.24,base=4.2,shake=1,kick=True),sh(.55,[HX+1,HZ+5],-22,15,4.8,4.8,44,.2),sh("end","principal",0,11,4.7,4.8,40,.05)],
 [*gone(0,"elephant"),bug(0,HX-1,HZ+8,4.2,-10,sfx="buzz"),put("principal",HX+3.4,HZ+3,-30,.55,pose="proud",face="smug",spark=3),bug(.55,HX-4.4,HZ+7.5,5,110),do(.55,"kuttappan",to=[HX+2,HZ+4.2],dur=.7,run=True),do(.55,sfx="swarm"),do("end","principal",pose="point",face="angry",turn=0,dur=.01),do("end","kuttappan",show=False),do("end",sfx="slap")],.55,loud=1.25,hush=["end",1])
line("jithu","കുട്ടപ്പാ... എഴുന്നേൽക്ക്.","Kuttappa... get up.","കുട്ടപ്പാ","emotion:sadness "+W,
 [sh(0,[HX-1,HZ+8.6],-6,13.5,3.4,2.4,42,.24)],[do(0,"principal",show=False,spark=0),do(0,night=.8,dur=.6),put("jithu",HX-1.4,HZ+7,6,pose="sulk",face="sad"),put("kuttappan",HX+.6,HZ+9.4,30,0,up=0,size=.45,out=1),do(0,sfx="heart")],.9,hush=[0,1])
line("jithu","കുട്ടപ്പാ?","Kuttappa?","കുട്ടപ്പാ","emotion:fear "+W,
 [sh(0,"jithu",0,10.6,3.6,3.2,38,.12),sh("end",[HX+.6,HZ+9.4],-10,6,1.8,.6,40,.16),sh(.72,[HX,HZ],0,10,8,8,42,.12)],
 [do(0,"jithu",face="cry"),do("end","jithu",show=False),do(.72,"kuttappan",show=False),prop(.72,"clock",[HX,8,HZ,0],-2,dur=.01),do(.72,sfx="tick"),do(.72,sfx="boom")],2.6,hush=[0,1])
save("32-kochi-power-5","കൊച്ചിയിലെ കൊതുക്: ഭാഗം 5","കൊച്ചിയിലെ ബ്ലോക്ക് മാറ്റാൻ ഒരു ആന! പേര്... കുഞ്ഞുണ്ണി 🐘🦟\nനിങ്ങളുടെ നാട്ടിലെ ഏറ്റവും വലിയ ബ്ലോക്ക് എവിടെയാ? കമന്റ് ചെയ്യൂ 👇 അവസാന ഭാഗം ഉടൻ!",["jam","yard"],{"title":"ഭാഗം 6 കാണണോ?","note":"അവസാന ഭാഗത്തിന് ലൈക്ക് + ഫോളോ!","len":3},"street")
