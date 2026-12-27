from base import *
C['principal']['power']='all'; C['roshan']['plaster']=True; C['dinkan']={"phone":False,"pose":"idle","face":"smile","turn":0,"skin":"#b98a5a","shirt":"#b98a5a","pants":"#2a5ad0","shoes":"#e8a92e","hair":"#b98a5a","hairStyle":"none","dinkan":True,"caption":"#ffd24a","pos":[HX,340],"show":False,"voice":-4.5}
ST1=[HX-5.4,0,HZ-12.4,12]; ST2=[HX+5.4,0,HZ-12.4,-12]; JI=[HX-2.2,HZ+4]; RO=[HX+2.6,HZ+3]; PR=[HX,HZ-7]; KU=[HX-.5,HZ+6]
def stones(at,k=1): return [prop(at,"stone1",ST1,k,dur=.01),prop(at,"stone2",ST2,k,dur=.01),put("meera",ST1[0],ST1[2],12,at,pose="slump",face="sad"),put("freddy",ST2[0],ST2[2],-12,at,pose="scared",face="cry")]
hide=lambda at,*w:do(at,list(w),show=False); GOD=[HX,HZ-27.6]; dead=lambda at:put("kuttappan",*KU,30,at,up=0,size=.45,out=1)
# ---- the hook
line("principal","ഇനി... നീ ആരെ വിളിക്കും, ജിത്തൂ?","Now... who will you call, Jithu?","ആരെ","emotion:pride prosody:pitch_low",
 [sh(0,[HX-1,HZ+2],-10,21,12,2.6,46,.2,kick=True,orbit=12),sh(.5,"principal",6,13,1.8,5.4,42,.2)],
 [clean,off(),do(0,night=.7,empty=1,dur=.01),*stones(0,.7),put("principal",*PR,0,pose="proud",face="smug",spark=2),put("jithu",*JI,170,pose="sulk",face="sad"),dead(0),do(0,sfx="boom"),do(.5,sfx="heart")],.3,hush=[0,1])
line("jithu","പവറില്ല. കുട്ടപ്പനില്ല. ബാക്കി... രണ്ട് മിനിറ്റ്.","No power. No Kuttappan. And... two minutes left.","രണ്ട്","emotion:sadness "+W,
 [sh(0,[HX-1.4,HZ+4.6],0,13,3.4,2.6,42,.16),sh(.55,[HX,HZ+8],0,10,7.4,7.4,42,.12)],[hide(0,"principal"),do(0,"jithu",turn=8,dur=.01),do(.55,sfx="tick"),prop(.55,"clock",[HX,7.6,HZ+8,0],-2,dur=.01),hide(.55,"jithu","kuttappan")],.25,hush=[0,1])
line("principal","തീ! ഐസ്! വേഗം! ഇനി, മരിച്ചവരും എന്റേത്!","Fire! Ice! Speed! And now the dead are mine too!","തീ ഐസ് വേഗം മരിച്ചവരും","emotion:pride "+SH,
 [sh(0,"principal",-10,14,2.2,5.4,44,.2,kick=True,orbit=16,shake=.8),sh(.55,[HX,HZ-9],0,24,3,6.6,48,.2,kick=True,shake=1)],[*gone(0,"clock"),do(0,"principal",show=True,pose="mime",face="laugh",spark=2),do(0,sfx="fire"),do(.2,sfx="crack"),do(.35,sfx="powerup"),do(.55,"principal",pose="cheer",spark=3),do(.55,zap="#7affc0"),do(.55,sfx="magic")],.2,loud=1.2)
# ---- nobody comes
line("principal","എല്ലാവരും... എഴുന്നേൽക്ക്!","Everybody... rise!","എഴുന്നേൽക്ക്","emotion:determination "+SH,
 [sh(0,"principal",8,15,1.7,5.7,44,.24,kick=True,shake=1.6),sh("end",[HX,HZ+4],0,24,5,4.6,46,.06)],[do(0,sfx="rumble"),do(0,sfx="gust"),do(.3,zap="#7affc0"),do("end","principal",face="left"),put("jithu",*JI,8,"end",pose="sulk",face="right"),put("roshan",*RO,-8,"end",pose="sulk",face="left"),dead("end"),do("end",sfx="cricket")],1.3,loud=1.3,hush=["end",1])
line("roshan","ആരും വന്നില്ല!","Nobody came!","ആരും","emotion:surprise",
 [sh(0,"roshan",8,11,3.8,3.2,40,.12)],[hide(0,"principal","jithu","kuttappan"),do(0,"roshan",face="right"),do(.5,"roshan",face="left"),do(0,sfx="pop")],.25,hush=[0,1])
line("jithu","പേര് വിളിക്കണം സാറേ. പേരില്ലാതെ, ആരും വരില്ല.","You must call a name, sir. Without a name, nobody comes.","പേര് പേരില്ലാതെ","emotion:determination prosody:expressive_low",
 [sh(0,"jithu",-10,12.5,3.8,3.2,42,.24,orbit=12)],[hide(0,"roshan"),do(0,"jithu",show=True,face="smile",turn=0,dur=.01),do(0,sfx="heart")],.2,hush=[0,1])
line("principal","ചത്തവരുടെ പേര്, ആര് ഓർക്കാൻ?!","Who would remember the names of the dead?!","ഓർക്കാൻ","emotion:amusement prosody:pitch_low",
 [sh(0,"principal",-8,13,3,5.2,42,.16,slide=1)],[hide(0,"jithu"),do(0,"principal",show=True,pose="proud",face="laugh",spark=3)],.2)
line("jithu","ഞാൻ ഓർക്കും. ഒരു കൊതുകിന്റെ പോലും.","I do. Even a mosquito's.","കൊതുകിന്റെ","emotion:affection "+W,
 [sh(0,"jithu",6,10.4,3.9,3.3,38,.14),sh(.5,[KU[0]-.4,KU[1]],-14,7,2.6,.9,40,.18)],[hide(0,"principal"),do(0,"jithu",show=True,face="smile"),dead(0),do(.5,sfx="heart")],.35,hush=[0,1])
# ---- the trap
line("jithu","ഒരു ചെറിയ സംശയം കൂടി. ഈ പ്രതിമ... ആരുടെയാ?","One more small question. This statue... whose is it?","പ്രതിമ","emotion:confusion "+hi,
 [sh(0,[HX-1,HZ+4],-6,14,4.8,4.6,42,.12),sh(.5,[HX,HZ-20],0,30,3.4,11,50,.2,rise=2),sh("end","roshan",6,9.6,4.9,4.9,38,.08,zoom=.76)],
 [hide(0,"kuttappan"),put("jithu",*JI,6,pose="shrug",face="smile"),do(.5,statue=.12,dur=.5),hide(.5,"jithu"),put("roshan",*RO,0,"end",pose="shock",face="shock"),do("end",sfx="ding")],.6)
line("principal","ഇതുപോലും അറിയില്ലേ, F ടയർ?! ഇത്...","You don't even know that, F tier?! It is...","F അറിയില്ലേ","emotion:disgust prosody:pitch_low",
 [sh(0,"principal",10,12.5,4.4,5,42,.14),sh(.62,[HX,HZ-14],0,22,2.6,8.6,48,.16)],[hide(0,"roshan"),*gone(0,"stone1","stone2"),hide(0,"meera","freddy"),put("principal",*PR,0,pose="talk",face="angry",spark=3),do(.62,"principal",turn=180,pose="cheer",dur=.2)],.1,say="ഇതുപോലും അറിയില്ലേ, എഫ് ടയർ?! ഇത്...")
line("principal","ദിങ്കൻ!!!","DINKAN!!!","ദിങ്കൻ","emotion:pride "+SH,
 [sh(0,[HX,HZ-16],-6,26,2.4,9.4,50,.2,kick=True,shake=2),sh("end",[HX,HZ-26],0,15,16.6,17.6,42,.2)],[do(0,sfx="boom"),prop(0,"beam4",[HX+1,7,HZ-7,HX,15,HZ-25],1,dur=.1),do(0,sfx="magic"),do(.3,statue=.6,dur=.6),*gone("end","beam4"),do("end",statue=1,dur=.5),do("end","principal",spark=2),do("end",sfx="ding")],1.1,loud=1.5,hush=["end",1])
line("principal","...അയ്യോ.","...Oh no.","അയ്യോ","emotion:fear "+W,
 [sh(0,"principal",0,10,4.8,4.9,38,.1),sh("end",[HX,HZ-26],-6,19,12,14.4,44,.22,shake=1.6)],[do(0,"principal",turn=0,pose="scared",face="shock",spark=0,dur=.01),do(0,sfx="heart"),hide("end","principal"),prop("end","crack",[0,0,0,0],0,dur=.01),prop("end","crack",[0,0,0,0],1,dur=.9),do("end",sfx="crack"),do("end",sfx="rumble")],1.1,hush=[0,1])
# ---- he is here
line("dinkan","ആരാ... എന്നെ വിളിച്ചത്?","Who... called me?","ആരാ വിളിച്ചത്","emotion:anger prosody:pitch_low",
 [sh(0,[HX,HZ-22],-8,27,3,13,52,.16,kick=True,shake=2.6,rise=1),sh(.5,[HX,HZ-10],6,24,1.8,8.6,50,.26,shake=1,orbit=-14)],
 [prop(0,"burst",[0,0,0,0],1,dur=.01),*gone(.4,"crack"),put("dinkan",*GOD,0,up=5.4,size=2.24),do(0,zap="#ffe080"),do(0,sfx="crack"),do(0,sfx="boom"),do(0,sfx="gust"),put("dinkan",HX,HZ-10,0,.5,up=0,size=1.7,pose="talk"),do(.5,sfx="boom")],.7,loud=1.35)
line("roshan","സാറാ!","He did!","സാറാ","emotion:enthusiasm "+hi,
 [sh(0,[HX,HZ+3],0,19,4.7,4.5,44,.1,kick=True,zoom=.86),sh("end","principal",0,10,4.8,4.8,38,.06)],[hide(0,"dinkan"),put("jithu",HX-2.4,HZ+3,20,pose="point",face="smile"),put("roshan",HX+2.4,HZ+3,-20,pose="point",face="smile"),do(0,sfx="pop"),hide("end","jithu","roshan"),put("principal",HX,HZ-2,0,"end",pose="shock",face="scared"),do("end",sfx="gasp")],.6,hush=[0,1])
line("principal","സോറി... റോങ് നമ്പർ!","Sorry... wrong number!","റോങ്","emotion:fear "+hi,
 [sh(0,[HX-2.6,HZ-6],-4,22,4.6,7.2,48,.12),sh("end",[HX-4.2,HZ-5.3],6,13,7,7.8,44,.1,shake=.5)],[put("dinkan",HX-1.4,HZ-7,18,size=1.45),put("principal",HX-4.6,HZ-5.3,8,up=4.4,pose="panic",face="scared"),do(0,sfx="ring"),do("end",sfx="slap")],.55)
line("jithu","ഒറ്റ ഇടി! നൂറ് വർഷത്തെ കള്ളത്തരം, തീർന്നു!","One punch! A hundred years of cheating, over!","ഒറ്റ ഇടി തീർന്നു","emotion:elation "+SH,
 [sh(0,[HX-2.6,HZ-6],-10,22,2,8,52,.2,kick=True,shake=2.4),sh(.3,[YX,YZ-10],0,30,3,17,54,.1,shake=.6),sh(.6,[HX,HZ-3],0,27,6,6,50,.16,rise=2)],
 [do(0,"dinkan",pose="rage"),do(0,"principal",face="shock",pose="fly"),do(.05,sfx="punch"),do(.05,zap="#ffffff"),do(.05,"principal",up=26,dur=.7),do(.05,sfx="boom"),put("principal",YX-6,YZ-13,60,.3,up=11,pose="fly",face="cry",size=1),do(.3,"principal",to=[YX+5,YZ-17],up=52,size=.4,dur=1.9),do(.3,sfx="rocket"),hide(.3,"dinkan"),hide(.6,"principal"),put("meera",HX-4.6,HZ,14,.6,pose="cheer",face="laugh",spark=1),put("freddy",HX+4.8,HZ,-14,.6,pose="cheer",face="laugh",spark=1),put("roshan",HX+1.7,HZ+2,-6,.6,pose="cheer",face="laugh",spark=1),put("jithu",HX-1.7,HZ+2,6,.6,pose="cheer",face="laugh",spark=1),prop(.6,"beam2",[HX,22,HZ-16,HX-4.6,4,HZ],1,dur=.1),prop(.6,"beam1",[HX,22,HZ-16,HX+4.8,4,HZ],1,dur=.1),prop(.6,"beam3",[HX,22,HZ-16,HX+1.7,4,HZ+2],1,dur=.1),prop(.6,"beam4",[HX,22,HZ-16,HX-1.7,4,HZ+2],1,dur=.1),do(.6,sfx="magic"),do(.6,sfx="powerup")],.5,loud=1.25)
# ---- everybody is home
line("freddy","എന്റെ ഐസ് തിരിച്ചു വന്നു!","My ice is back!","ഐസ്","emotion:elation "+SH,
 [sh(0,[HX+3,HZ+2],-8,14,4.7,4.6,42,.14,kick=True),sh("end","roshan",0,10.5,4.8,4.8,38,.06)],[*gone(0,"beam1","beam2","beam3","beam4"),hide(0,"meera","jithu"),do(0,["roshan","meera","jithu"],spark=0),put("freddy",HX+4.7,HZ+2,-30,pose="cheer",face="laugh",spark=1),put("roshan",HX+1.4,HZ+2,20,pose="idle",face="smile"),do("end","freddy",show=False,spark=0),do("end","roshan",turn=0,pose="freeze",dur=.05),do("end",sfx="freeze")],.7,hush=["end",1])
line("meera","ജിത്തൂ... എന്റെ ചായ തണുത്തു.","Jithu... my tea went cold.","ചായ","emotion:affection "+W,
 [sh(0,"meera",-8,11.5,4.7,4.4,40,.14),sh(.6,[HX,HZ+4],0,16,4.7,4.4,42,.14)],[hide(0,"roshan"),do(0,night=.35,dur=1.5),put("meera",HX+1.6,HZ+4,-14,pose="hold",hold="tea",face="smile"),put("jithu",HX-1.6,HZ+4,14,.6,pose="idle",face="cry"),do(.6,sfx="ding")],.4)
line("dinkan","മോനേ, F എന്നാൽ ഫെയിൽ അല്ല. ഫൈനൽ!","Son, F does not mean Fail. It means Final!","ഫൈനൽ F","emotion:affection prosody:pitch_low",
 [sh(0,[HX,HZ-8],-8,24,3,7.6,48,.16,orbit=10),sh(.42,[HX,HZ+8],0,7,4.5,4.3,40,.14),sh("end",[HX,HZ-22],0,34,5,11,50,.14,rise=4)],
 [hide(0,"meera"),do(0,"meera",hold=None),put("dinkan",HX+1,HZ-9,-6,size=1.6,pose="talk"),put("jithu",HX-2.6,HZ-2,150,pose="idle"),do(0,sfx="heart"),hide(.42,"dinkan","jithu"),prop(.42,"card",[HX,4.6,HZ+8,0,0,1],0,dur=.01),prop(.58,"card",None,1,dur=.02),do(.58,sfx="magic"),do(.58,zap="#ffe080"),do("end",night=0,dur=1.2),*gone("end","card","burst"),do("end",statue=1,dur=.01),do("end",statue=0,dur=1.2),prop("end","glass",[HX-2.6,5.4,HZ-23.8,0],1,dur=.01),do("end",sfx="bell")],1.4,say="മോനേ, എഫ് എന്നാൽ ഫെയിൽ അല്ല. ഫൈനൽ!")
line("jithu","കുട്ടപ്പാ... വാ.","Kuttappa... come.","കുട്ടപ്പാ","emotion:longing "+W,
 [sh(0,"jithu",-6,11,4.8,4.7,40,.12),sh("end",[HX,HZ+6],180,19,7,3.4,46,.1)],[*gone(0,"glass"),put("jithu",HX,HZ+6,0,pose="idle",face="sad"),do(.3,sfx="heart"),do("end","jithu",pose="slump",turn=180,dur=.01)],1.3,hush=[0,1])
# ---- the block, as on the first day
line("jithu","പിറ്റേന്ന്, ഞാൻ വീണ്ടും ബ്ലോക്കിൽ.","The next day, I was in the block again.","ബ്ലോക്കിൽ","emotion:sadness prosody:expressive_low",
 [sh(0,[RX+3.4,RZ-2],-10,24,7,5,48,.2,rise=-1.5),sh(.6,"jithu",6,11,4.8,4.8,40,.1)],[do(0,night=0,empty=0,dur=.01),put("jithu",RX+3.4,RZ+4,0,pose="idle",face="sad"),do(0,sfx="horn"),do(.6,"jithu",face="left"),do("end",sfx="buzz"),do("end","jithu",face="shock")],.8)
line("jithu","കുട്ടപ്പാ! എവിടെയായിരുന്നു?!","Kuttappa! Where were you?!","എവിടെയായിരുന്നു","emotion:elation "+SH,
 [sh(0,[RX+4.4,RZ+5],-6,13,4.8,4.6,44,.1,kick=True,zoom=.86)],[do(0,"jithu",pose="cheer",face="laugh"),bug(0,RX+6.4,RZ+5.4,3.9,-24,.46,hold="luggage"),do(0,sfx="magic")],.2,loud=1.2)
line("kuttappan","ബ്ലോക്കിലായിരുന്നു!","Stuck in traffic!","ബ്ലോക്കിലായിരുന്നു","emotion:disgust prosody:pitch_low",
 [sh(0,[RX+6.4,RZ+5.4],-14,6.2,1,.95,42,.12,base=3.9),sh("end",[RX+4.6,RZ+4],0,20,5,4.8,46,.14,rise=1.4)],[hide(0,"jithu"),do("end","jithu",show=True,pose="cheer",face="laugh"),do("end","kuttappan",turn=0,dur=.01),prop("end","cloud",[RX+5,8.6,RZ,2.6],.03,dur=.01),do("end",sfx="horn"),do("end",sfx="crowd")],1.1,hush=[0,.6])
save("33-kochi-power-6","കൊച്ചിയിലെ കൊതുക്: അവസാന ഭാഗം","അവസാനത്തെ പേര് ആരും വിചാരിച്ചില്ല! 🦟⚡\nF എന്നാൽ ഫെയിൽ അല്ല... ഫൈനൽ! നിങ്ങൾ ആണെങ്കിൽ ആരെ വിളിക്കും? കമന്റ് ചെയ്യൂ 👇",["finale","yard"],{"title":"കഥ ഇഷ്ടമായോ?","note":"നിങ്ങൾ ആരെ വിളിക്കും? കമന്റ് ചെയ്യൂ!","len":3},"phonk")
