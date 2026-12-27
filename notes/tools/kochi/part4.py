from base import *
C['bablu']={**C['freddy'],'shirt':'#d8443a','pants':'#2c3e63','hair':'#1c1512','hairStyle':'short','edge':'#d8443a','arms':'#d8443a','inner':'#f2ead8','power':'speed'}
C['principal']['power']='all'
J=[KX-1.6,KZ+3]; R=[KX+1.9,KZ+2]; PX,PZ=LX,LZ+2; PH=[PX,4.7,PZ,0]
ghost=lambda at,x,z,turn=0,**k:put("principal",x,z,turn,at,**k)
# ---- the hook
line("jithu","ഞങ്ങളുടെ കോളേജിൽ, പവറുള്ളവരെ കാണാനില്ല!","In our college, people with powers are going missing!","കാണാനില്ല","emotion:fear "+hi,
 [sh(0,"bablu",-10,14,4.6,4.6,42,.2,kick=True,orbit=12),sh(.55,[KX,KZ-1],0,17,5,4.4,46,.22,shake=.6)],
 [clean,off(),do(0,night=.7,dur=.01),put("bablu",KX,KZ-1,0,pose="proud",face="smug",spark=1),do(0,sfx="magic"),do(.4,"bablu",face="shock",pose="shock"),do(.4,sfx="gasp"),do(.55,"bablu",show=False,spark=0),do(.55,zap="#ff5ad0"),do(.55,sfx="whoosh"),do(.55,sfx="boom"),prop(.55,"card",[KX,4.6,KZ-1,0,0,1.5],-1,dur=.01),prop(.6,"card",[KX,1.7,KZ-1,720,0,1.5],-1,dur=.8)],.2,loud=1.1)
line("jithu","ബാക്കിയാവുന്നത്... ഒരു ഐഡി കാർഡ് മാത്രം!","All that is left... is an ID card!","കാർഡ്","emotion:awe "+W,
 [sh(0,[KX,KZ-1],8,7,4.6,.4,42,.2,orbit=16),sh(.55,[KX-6.8,KZ+7.6],80,12.6,6.0,5.6,54,.12,slide=1.5)],
 [prop(0,"card",[KX,0,KZ-1,8,1,1.1],-1,dur=.01),do(0,sfx="ding"),do(.55,night=.1,dur=.2),do(.55,sfx="sting")],.35,hush=[0,1])
# ---- who we are
line("jithu","ഞാൻ ജിത്തു. പേര് വിളിച്ചാൽ, ചത്തത് എഴുന്നേൽക്കും. എനിക്ക് F ടയർ.","I am Jithu. If I call its name, the dead get up. I am F tier.","പേര് F",NOW,
 [sh(0,"jithu",-12,13,4.8,4.8,42,.16,orbit=10,kick=True),sh(.3,[KX+.6,KZ+3],10,6.4,1.5,1.3,44,.14,rise=1.4),sh(.72,"jithu",10,10.6,4.9,4.8,38,.12)],
 [*gone(0,"card"),do(0,night=0,dur=.01),put("jithu",*J,0,pose="talk",face="smile"),do(.3,"jithu",show=False),bug(.3,KX+.6,KZ+3,0,0),do(.3,"kuttappan",out=1),do(.5,"kuttappan",out=0,sfx="magic"),do(.5,"kuttappan",up=1.5,dur=.35),do(.5,zap="#7affc0"),do(.72,"kuttappan",show=False),do(.72,"jithu",show=True,pose="shrug",face="sad"),do(.72,sfx="down")],.12,say="ഞാൻ ജിത്തു. പേര് വിളിച്ചാൽ, ചത്തത് എഴുന്നേൽക്കും. എനിക്ക് എഫ് ടയർ.")
line("kuttappan","F എന്ന് വെച്ചാൽ... ഫ്രീ അല്ലേ?","Doesn't F mean... free?","ഫ്രീ","emotion:pride prosody:pitch_low",
 [sh(0,[J[0]+2.4,J[1]+.6],-20,5.6,.9,.95,42,.18,base=3.7,orbit=12),sh("end","jithu",6,9.8,4.9,4.8,38,.05)],
 [do(0,"jithu",show=False),bug(0,J[0]+2.4,J[1]+.6,3.7,-30,sfx="buzz"),do("end","kuttappan",show=False),do("end","jithu",show=True,pose="idle",face="squint"),do("end",sfx="pop")],.6,hush=["end",1],say="എഫ് എന്ന് വെച്ചാൽ... ഫ്രീ അല്ലേ?")
# ---- Freddy
line("roshan","ജിത്തൂ! ഫ്രെഡിയെ കണ്ടോ?!","Jithu! Have you seen Freddy?!","ഫ്രെഡിയെ","emotion:fear "+SH,
 [sh(0,"roshan",-8,14,4.7,4.8,42,.2,kick=True,shake=.8)],[do(0,"jithu",show=False),put("roshan",KX+1,KZ-7,0,face="scared",bites=0),do(0,"roshan",to=[KX+1,KZ+1],dur=.7,run=True),do(0,sfx="whoosh"),do(.6,"roshan",pose="panic")],.15,loud=1.1)
line("jithu","ഇല്ല. കണ്ടത്... ഇത് മാത്രം.","No. I only found... this.","ഇത്","emotion:fear "+W,
 [sh(0,"jithu",8,11.5,4.8,4.7,40,.14),sh(.4,[KX-1,KZ-5],10,15,8,.8,46,.22,slide=2)],
 [do(0,"roshan",show=False),do(0,"jithu",show=True,pose="point",face="scared",turn=0),do(.4,"jithu",show=False),prop(.4,"steps",[KX-1,0,KZ+3,0],0),prop(.42,"steps",None,1,dur=1.1),do(.4,night=.35,dur=.5),do(.4,sfx="crack"),do(.4,sfx="heart")],.75,hush=[0,1])
# ---- Meera
line("meera","കൊച്ചി മുഴുവൻ ഞാൻ നോക്കാം. രണ്ട് മിനിറ്റ്!","I'll search all of Kochi. Two minutes!","രണ്ട്","emotion:determination "+hi,
 [sh(0,"meera",-10,12.5,4.7,4.4,42,.16,orbit=12,kick=True),sh(.6,"meera",6,16,1.8,4.8,44,.22,kick=True)],
 [*gone(0,"steps"),do(0,night=0,dur=.01),put("meera",KX,KZ+2,0,pose="hold",hold="tea",face="smile"),do(.6,"meera",spark=1,pose="ready",face="smug",hold=None),do(.6,sfx="powerup")],.1)
line("kuttappan","ഈ ബ്ലോക്കിലോ?!","In this traffic?!","ബ്ലോക്കിലോ","emotion:surprise prosody:pitch_low",
 [sh(0,[RX+1,RZ+8],-6,8,1.6,1.2,50,.12,base=4.2,shake=.4)],[do(0,"meera",show=False,spark=0),bug(0,RX+.2,RZ+8,4,20),do(0,sfx="horn"),do(.5,sfx="horn")],.2)
line("meera","ബ്ലോക്കിന്റെ മുകളിലൂടെ!","Over the traffic!","മുകളിലൂടെ","emotion:elation "+SH,
 [sh(0,[RX+5,RZ-6],-26,20,8.4,4.6,48,.12,kick=True,slide=2),sh(.55,[RX+5,RZ-22],-3,14,5.6,6.6,48,.1)],
 [do(0,"kuttappan",show=False),put("meera",RX+5,RZ-1,180,up=3.4,spark=1,face="laugh"),do(0,"meera",to=[RX+5,RZ-38],dur=1.7,run=True),do(0,sfx="whoosh",way=-1),do(.55,sfx="whoosh",way=1),do(.55,sfx="horn")],.35,loud=1.1)
line("jithu","രണ്ട് മിനിറ്റായി. അഞ്ച് മിനിറ്റായി...","Two minutes went by. Five minutes...","അഞ്ച്","emotion:fear "+W,
 [sh(0,[KX,KZ+4],0,11,7,6.6,44,.1),sh(.5,[KX,KZ+2],-4,18,4.7,4.3,44,.14,roll=4)],
 [do(0,"meera",show=False,spark=0),prop(0,"clock",[KX,7.2,KZ+4,0],0),prop(0,"clock",None,2,dur=.3),do(0,sfx="tick"),prop(.4,"clock",None,5,dur=.3),do(.5,sfx="tick"),*gone(.5,"clock"),put("jithu",KX-2,KZ+2,10,.5,pose="scared",face="scared"),put("roshan",KX+2.2,KZ+1.6,-10,.5,pose="eat",face="scared")],.3,hush=[0,1])
line("jithu","തിരിച്ചു വന്നത്... അവളുടെ ചായ മാത്രം.","All that came back... was her tea.","ചായ","emotion:sadness "+W,
 [sh(0,[KX,KZ-2],0,17,1.5,1.4,44,.2),sh(.5,[KX,KZ+4],-14,6.5,1.4,.9,42,.16)],
 [do(0,["jithu","roshan"],show=False),do(0,night=.4,dur=.6),prop(0,"glass",[KX,0,KZ-15,0],1),prop(0,"glass",[KX,0,KZ+4,0],1,dur=1.2),do(0,sfx="scratch"),do(.5,sfx="ding"),do(.6,sfx="heart"),put("jithu",KX-1.2,KZ+2.4,20,.5,pose="idle",face="sad")],.6,hush=[0,1])
line("kuttappan","ചൂട് മാറിയിട്ടില്ല! അവൾ അടുത്തുണ്ട്!","It's still warm! She is close!","അടുത്തുണ്ട്","emotion:surprise prosody:pitch_low",
 [sh(0,[KX+.4,KZ+4],-12,7.4,1.7,1.2,44,.18,orbit=10)],[do(0,"jithu",show=False),bug(0,KX+1.0,KZ+4.2,.15,-40,.34),do(.35,"kuttappan",up=1.3,dur=.12),do(.35,sfx="pop"),do(0,sfx="buzz")],.15)
# ---- the library
line("roshan","ആ ലൈബ്രറിയോ? നൂറ് വർഷമായി പൂട്ടിക്കിടക്കുവാ!","That library? It's been locked for a hundred years!","ലൈബ്രറിയോ","emotion:fear "+hi,
 [sh(0,[KX,KZ-14],0,20,4.4,5,46,.2),sh(.45,"roshan",10,11.5,4.8,4.8,40,.14),sh("end",[KX,KZ-19],10,6,4.4,3.9,40,.2)],
 [*gone(0,"glass"),do(0,"kuttappan",show=False),do(0,night=.55,dur=.3),prop(0,"beam2",[KX,.6,KZ+4,KX,1,KZ-19],.8),put("roshan",KX+1.6,KZ,-10,.45,pose="scared",face="scared"),*gone(.45,"beam2"),do("end","roshan",show=False),do("end",sfx="ding")],.6)
line("jithu","ഒരു പഴയ ഫോട്ടോ. നൂറ് വർഷം മുമ്പത്തെ സെറിമണി!","An old photo. The ceremony of a hundred years ago!","ഫോട്ടോ","emotion:awe "+W,
 [sh(0,[LX,LZ-3],-8,19,5.4,6.2,50,.18,rise=1.4),sh(.45,[PX,PZ],-4,18.5,4.7,4.3,40,.12)],
 [do(0,night=0,dur=.01),do(0,sfx="crack"),put("jithu",LX-2.2,LZ+1,170,pose="idle",face="shock"),put("roshan",LX+2.4,LZ+1.4,190,pose="scared",face="scared"),do(.45,["jithu","roshan"],show=False),prop(.45,"photo",PH,0),do(.45,sfx="magic")],.2,hush=[0,1])
line("roshan","ആനയുടെ പേര്... കുഞ്ഞുണ്ണി?!","The elephant's name is... Kunjunni?!","കുഞ്ഞുണ്ണി","emotion:amusement "+hi,
 [sh(0,[PX-1.75,PZ],0,8.4,4.5,4.5,40,.16),sh(.55,[PX-1.2,PZ],-4,9.5,3.7,3.5,40,.1)],[bug(.55,PX-1.05,PZ+.7,3.5,-30,.17),do(.55,sfx="pop")],.4)
line("jithu","ഈ പയ്യനും... F ടയർ!","This boy too... F tier!","F","emotion:surprise "+hi,
 [sh(0,[PX+.15,PZ],4,6,4.35,4.25,40,.22),sh(.55,"jithu",-6,11,4.8,4.8,40,.08,zoom=.76)],[do(0,"kuttappan",show=False),do(.55,sfx="gasp"),*gone(.55,"photo"),put("jithu",LX-1.4,LZ+2,8,.55,pose="shock",face="shock")],.2,say="ഈ പയ്യനും... എഫ് ടയർ!")
line("jithu","പുറകിൽ എഴുതിയിട്ടുണ്ട്: F തോറ്റവനല്ല. സൂക്ഷിക്കേണ്ടവൻ!","On the back it says: F is not a loser. F is one to beware of!","സൂക്ഷിക്കേണ്ടവൻ","emotion:awe prosody:pitch_low",
 [sh(0,[PX,PZ],0,17,4.7,4.3,40,.1),sh(.6,[PX,PZ],3,15,3.9,3.9,40,.14,shake=.7,kick=True)],[do(0,"jithu",show=False),prop(0,"photo",PH,0),prop(.02,"photo",None,1,dur=.7),do(0,sfx="whoosh"),do(.6,sfx="boom")],.5,hush=[0,1],say="പുറകിൽ എഴുതിയിട്ടുണ്ട്: എഫ് തോറ്റവനല്ല. സൂക്ഷിക്കേണ്ടവൻ!")
line("roshan","ജിത്തൂ... ഈ മീശ നോക്ക്.","Jithu... look at this moustache.","മീശ","emotion:fear "+W,
 [sh(0,"roshan",-8,11,4.8,4.8,40,.14),sh(.5,[PX+2.15,PZ],0,8.6,4.7,4.5,40,.3)],[*gone(0,"photo"),put("roshan",LX+1.4,LZ+2,-8,pose="point",face="scared"),do(.5,"roshan",show=False),prop(.5,"photo",PH,0),do(.5,sfx="heart")],.3,hush=[0,1])
line("jithu","ഇത്... നമ്മുടെ പ്രിൻസിപ്പൽ?!","This is... our Principal?!","പ്രിൻസിപ്പൽ","emotion:fear "+hi,
 [sh(0,[PX+2.15,PZ],0,5.2,4.75,4.7,40,.08,zoom=.72),sh(.5,[LX,LZ+2],0,17.5,4.9,4.4,44,.1,zoom=.86,shake=.7)],
 [do(0,sfx="gasp"),*gone(.5,"photo"),put("jithu",LX-2.5,LZ+2,6,.5,pose="shock",face="shock"),put("roshan",LX+2.6,LZ+2,-6,.5,pose="shock",face="shock"),do(.5,sfx="sting"),ghost(.5,LX,LZ-3.4,0,pose="idle",face="smug")],.9,hush=[0,1])
# ---- behind them, all the time
line("principal","ഫോട്ടോയിൽ... ഞാൻ സുന്ദരനല്ലേ?","Don't I look handsome... in the photo?","സുന്ദരനല്ലേ","emotion:amusement prosody:pitch_low "+W,
 [sh(0,[LX,LZ-3.4],0,19,5.4,4.9,40,.3),sh(.6,"principal",6,9.6,4.6,4.9,38,.12)],
 [do(0,["jithu","roshan"],turn=180,pose="idle",face="scared",dur=.15),do(0,night=.5,dur=.8),do(.6,["jithu","roshan"],show=False),do(.6,"principal",face="proud",pose="proud"),do(0,sfx="heart")],.3,hush=[0,1])
line("kuttappan","ഒരു മാറ്റവുമില്ല സാറേ!","You haven't changed a bit, sir!","മാറ്റവുമില്ല","emotion:enthusiasm prosody:pitch_low",
 [sh(0,[LX-.6,LZ+3],-14,6,.9,.95,42,.14,base=3.8),sh("end","jithu",8,10,4.8,4.8,38,.05)],[do(0,"principal",show=False),bug(0,LX-.6,LZ+3,3.8,-8,sfx="buzz"),do("end","kuttappan",show=False),put("jithu",LX-1.4,LZ+3,0,"end",pose="scared",face="squint"),do("end",sfx="ding")],.55)
line("principal","ഇത് ഫ്രെഡിയുടെ ഐസ്. ഇത് മീരയുടെ വേഗം.","This is Freddy's ice. This is Meera's speed.","ഐസ് വേഗം","emotion:pride prosody:pitch_low",
 [sh(0,"principal",14,12.5,3.2,5.0,42,.18,kick=True,orbit=-24),sh(.52,"principal",-10,12.5,2.4,5.2,42,.2,kick=True,shake=.7)],
 [do(0,"jithu",show=False),do(0,night=.75,dur=.4),ghost(0,LX,LZ,0,pose="cheer",face="smug",spark=1),do(0,"principal",pose="mime"),do(0,sfx="crack"),do(0,zap="#8fe4ff"),do(.52,sfx="powerup"),do(.52,zap="#ff5ad0"),do(.52,"principal",pose="cheer",face="angry")],.25)
line("principal","ഇനി... നിന്റെ തീ, റോഷൻ!","And now... your fire, Roshan!","തീ","emotion:anger "+SH,
 [sh(0,[LX,LZ+1],-10,17,3.4,5,46,.2,kick=True,shake=.8),sh(.42,"roshan",6,12,4.6,4.9,42,.1,zoom=.8,shake=1.2),sh("end","principal",0,13,1.7,5.6,42,.26,shake=1)],
 [ghost(0,LX+3.8,LZ-1.4,-40,pose="halt",face="angry",spark=1),put("roshan",LX-2.4,LZ+3,120,pose="shock",face="shock",spark=1),do(0,sfx="whoosh"),prop(.05,"beam3",[LX-2.2,4.2,LZ+3.4,LX+3.4,4.4,LZ-.6],1,dur=.1),do(.2,sfx="drain"),do(.42,"principal",show=False),do(.42,"roshan",turn=0,dur=.01,pose="scared",face="cry"),do("end","roshan",show=False,spark=0),*gone("end","beam3"),ghost("end",LX,LZ,0,pose="cheer",face="laugh",spark=2),do("end",zap="#ff7a1c"),do("end",sfx="fire"),do("end",sfx="boom")],1.5,loud=1.25)
save("31-kochi-power-4","കൊച്ചിയിലെ കൊതുക്: ഭാഗം 4","പവറുള്ളവരെ കാണാനില്ല. F ടയറിന്റെ രഹസ്യം ഒരു പഴയ ഫോട്ടോയിൽ! 📸🦟\nആരാ കള്ളൻ? നേരത്തെ മനസ്സിലായോ? കമന്റ് ചെയ്യൂ 👇 ഭാഗം 5 ഉടൻ!",["corridor","library"],{"title":"ഭാഗം 5 കാണണോ?","note":"ഭാഗം 5-ന് ലൈക്ക് + ഫോളോ!","len":3})
