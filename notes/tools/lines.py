# The words of stories 28 and 29. school.py and santa.py add the pictures.
hi="prosody:expressive_high"; SH="style:shouting"; W="style:whispering"
UNNI={"skin":"#b9784f","shirt":"#fbf6ea","pants":"#24406e","shoes":"#ffffff","hairStyle":"spiky","caption":"#ffb25e"}
APPU={"skin":"#a96a42","shirt":"#fbf6ea","pants":"#24406e","shoes":"#d23b3b","cap":"#f2c230","voice":-2.5,"caption":"#7dff9a"}
CAST={28:{"unni":{**UNNI,"uniform":"#f07a26","messy":True,"bag":"#f07a26"},"appu":{**APPU,"uniform":"#2fa866","bag":"#2fa866"},
 "ammu":{"skin":"#c08258","shirt":"#fbf6ea","pants":"#24406e","shoes":"#1c1c24","hairStyle":"long","lashes":True,"plaits":"#e8342c","uniform":"#c3222a","bag":"#d8488a","scale":.94,"voice":3,"caption":"#ff9ad5"},
 "first":{"skin":"#a87a5e","shirt":"#d9c6a0","pants":"#6e5a3c","shoes":"#a87a5e","hair":"#2a211c","oldcoat":"#d9c6a0","roundcap":"#6e5a3c","slate":True,"pale":"#8fd0ff","scale":.78,"voice":4,"caption":"#a8dcff"},
 "head":{"skin":"#5a5264","shirt":"#16131c","pants":"#16131c","shoes":"#0c0a10","hairStyle":"none","headmaster":True,"mask":"full #1a1622 #ff3a1c","scale":1.45,"voice":-4,"caption":"#ff5a4a"},
 "school":{"skin":"#8a2be2","voice":-5,"caption":"#ff6a4a"},"box":{"skin":"#8a2be2","voice":3,"caption":"#e0a6ff"}},
29:{"unni":{**UNNI,"shirt":"#f07a26","pants":"#2c3e63"},"appu":{**APPU,"shirt":"#2fa866","pants":"#4a4a55"},
 "santa":{"skin":"#e0a27c","shirt":"#d01f2e","pants":"#d01f2e","shoes":"#1b1b1f","hair":"#f5f3ee","hairStyle":"none","beard":"#f5f3ee","santaHat":True,"trim":True,"driver":True,"voice":-2.5,"caption":"#ff8a8a"},
 "deer":{"skin":"#8a5a34","deer":True,"shirt":"#8a5a34","pants":"#8a5a34","shoes":"#3a2418","hairStyle":"none","voice":-1,"caption":"#ffd76a"}}}
LINES={28:[
("unni","ഈ നാട്ടിൽ, സ്കൂൾ നടക്കും. ശരിക്കും നടക്കും!","In this town, school walks. It really walks!","സ്കൂൾ നടക്കും","emotion:fear "+hi),
("appu","ലേറ്റ് ആയാൽ... വിഴുങ്ങും!","If you're late... it swallows you!","വിഴുങ്ങും","emotion:fear "+hi),
("ammu","ഞാൻ ലേറ്റ് പോലുമല്ല! അഞ്ച് മിനിറ്റ് നേരത്തെ വന്നതാ!","I'm not even late! I came five minutes early!","നേരത്തെ","emotion:anger "+SH),
("unni","ഇന്നെന്താ, റോഡിൽ ആരുമില്ലാത്തത്?","Why is there nobody on the road today?","ആരുമില്ലാത്തത്","emotion:contentment "+hi),
("school","ഉണ്ണീ... നീ ലേറ്റ് ആണ്!","Unni... you are late!","ലേറ്റ്","emotion:determination prosody:pitch_low prosody:speed_slow"),
("unni","ഏയ്! എന്റെ വാച്ചിൽ സമയമായില്ല.","No way! It isn't time yet on my watch.","വാച്ചിൽ","emotion:contentment "+hi),
("school","അകത്ത് കയറ്! ഇല്ലെങ്കിൽ, നാട് മുഴുവൻ ഞാൻ എടുക്കും!","Get inside! Or I will take the whole town!","നാട് മുഴുവൻ","emotion:anger "+SH+" prosody:pitch_low"),
("unni","എങ്കിൽ ഇന്ന്... എല്ലാവർക്കും അവധി!","Then today... is a holiday for everyone!","അവധി","emotion:determination "+hi),
("school","ഹ ഹ ഹ! സ്പോർട്സിലും തോറ്റു!","Ha ha ha! You failed sports too!","തോറ്റു","emotion:amusement prosody:pitch_low"),
("box","ലൊക്കേഷൻ കിട്ടി.","Location found.","ലൊക്കേഷൻ","emotion:contentment prosody:expressive_low"),
("ammu","ബെല്ലടിച്ചേ!","The bell rang!","ബെല്ലടിച്ചേ","emotion:elation "+SH),
("appu","എല്ലാവരും പുറത്തെത്തി. അപ്പോ... ഇത് ഓടിച്ചത് ആരാ?","Everyone is out. Then... who was driving it?","ആരാ","emotion:confusion "+hi),
("first","എനിക്ക് മാത്രം... ആരും ബെൽ അടിച്ചില്ല.","Only for me... nobody ever rang the bell.","എനിക്ക് മാത്രം","emotion:sadness prosody:speed_slow"),
("head","ആരാ... ബെൽ അടിച്ചത്?","Who... rang the bell?","ആരാ","emotion:anger prosody:pitch_low prosody:speed_slow"),
("first","ഓടിക്കോ!","Run!","ഓടിക്കോ","emotion:fear "+W)],
29:[
("santa","ഹോ! ഹോ! ഹോ!","Ho! Ho! Ho!","ഹോ","emotion:elation prosody:pitch_low"),
("unni","സാന്റാ... എന്തിനാ എപ്പോഴും ഹോ ഹോ ഹോ?","Santa... why is it always ho ho ho?","ഹോ","emotion:confusion "+hi),
("appu","തണുത്തിട്ടാണോ?","Is it because you're cold?","തണുത്തിട്ടാണോ","emotion:confusion "+hi),
("unni","ചിരിക്കുന്നതാണോ?","Are you laughing?","ചിരിക്കുന്നതാണോ","emotion:amusement "+hi),
("santa","മോനേ... അത് ചിരിയല്ല.","Son... that is not a laugh.","ചിരിയല്ല","emotion:determination prosody:pitch_low"),
("santa","ഹോ... ഹോ... ഹോ...","Ho... ho... ho...","ഹോ","emotion:determination prosody:pitch_low prosody:speed_slow"),
("santa","ഹോണ്ടാാാാാ!","Hondaaaaa!","ഹോണ്ടാാാാാ","emotion:elation "+SH),
("unni","അപ്പോ... റെയിൻഡിയർ?","Then... what about the reindeer?","റെയിൻഡിയർ","emotion:confusion "+hi),
("deer","ഞാനിപ്പോ പാസഞ്ചറാ.","I'm a passenger now.","പാസഞ്ചറാ","emotion:contentment prosody:pitch_low"),
("santa","ഹോ... ഹോ... ഹോ...","Ho... ho... ho...","ഹോ","emotion:sadness prosody:speed_slow")]}
CAST[30]={**CAST[28],"hamma":{"skin":"#8a5a3c","voice":2,"caption":"#ffe45a"}}
LINES[30]=[
("head","ഈ ക്ലാസ്... തീർന്നിട്ടില്ല!","This class... is not over!","തീർന്നിട്ടില്ല","emotion:anger prosody:pitch_low "+SH),
("appu","അയ്യോ! പിന്നേം വിഴുങ്ങി!","Oh no! It swallowed us again!","വിഴുങ്ങി","emotion:fear "+hi),
("first","ഒരു ചോദ്യത്തിന് ഉത്തരം പറഞ്ഞാൽ, ബെൽ അടിക്കാമെന്ന് സാർ പറഞ്ഞു.","Sir said he would ring the bell if I answer one question.","ഒരു ചോദ്യത്തിന്","emotion:sadness"),
("ammu","എന്നിട്ട്, എത്ര നാളായി?","And how long has it been?","എത്ര നാളായി","emotion:confusion "+hi),
("first","നൂറ് കൊല്ലം.","A hundred years.","നൂറ് കൊല്ലം","emotion:sadness prosody:speed_slow"),
("unni","നൂറ് കൊല്ലമോ? എന്താ ആ ചോദ്യം?","A hundred years? What is the question?","ചോദ്യം","emotion:surprise "+hi),
("first","സാർ... ഇതുവരെ ചോദിച്ചിട്ടില്ല.","Sir... hasn't asked it yet.","ചോദിച്ചിട്ടില്ല","emotion:sadness"),
("head","അത്... ആ ചോദ്യം... ഞാൻ മറന്നുപോയി.","Well... that question... I forgot it.","മറന്നുപോയി","emotion:confusion prosody:pitch_low prosody:speed_slow"),
("unni","അപ്പോ തോറ്റത് സാറാ!","Then Sir is the one who failed!","തോറ്റത്","emotion:amusement "+hi),
("head","മിണ്ടരുത്! എല്ലാവരും, നൂറ് കൊല്ലം കൂടി ഇരിക്ക്!","Silence! Everybody sits for another hundred years!","നൂറ് കൊല്ലം","emotion:anger prosody:pitch_low "+SH),
("box","പുതിയ ലൊക്കേഷൻ കിട്ടി.","New location found.","ലൊക്കേഷൻ","emotion:contentment prosody:expressive_low"),
("head","അയ്യോ! ഇത് എന്റെ അമ്മയുടെ ചെരുപ്പാ!","Oh no! This is MY mother's slipper!","എന്റെ അമ്മയുടെ","emotion:fear "+hi),
("hamma","എടാ കുട്ടാ! ചോറുണ്ണാൻ വാടാ!","Hey, little one! Come and eat your rice!","ചോറുണ്ണാൻ","emotion:anger "+SH),
("unni","ഇനി... നീ അടിക്ക്.","Now... you ring it.","നീ അടിക്ക്","emotion:contentment"),
("first","ബെല്ലടിച്ചേ!","The bell rang!","ബെല്ലടിച്ചേ","emotion:elation "+SH),
("school","ഇനി ആരും ലേറ്റ് അല്ല! ഞാൻ വീട്ടിൽ കൊണ്ടുവിടാം!","Nobody is late any more! I will take you all home!","വീട്ടിൽ","emotion:elation prosody:pitch_low"),
("unni","അപ്പോ നാളെ ഞായറാഴ്ച, അവധിയല്ലേ?","So tomorrow is Sunday, a holiday, right?","അവധിയല്ലേ","emotion:contentment "+hi),
("school","നാളെ... സ്പെഷ്യൽ ക്ലാസ്!","Tomorrow... special class!","സ്പെഷ്യൽ ക്ലാസ്","emotion:amusement prosody:pitch_low"),
("first","ഓടിക്കോ!","Run!","ഓടിക്കോ","emotion:fear "+SH)]
def top(n,title,tune,pos): return {"title":title,"language":"ml","tune":tune,"look":"studio","film":{"samples":8,"shutter":.15},"sound":"wide","sets":True,"captions":"word","captionY":.73,"music":{"volume":0},"voice":{"style":"talk","seed":7,"tempo":1.0,"gap":.12},
 "characters":{k:{"pos":pos,"phone":False,"pose":"idle","face":"smile","turn":0,"show":False,**v} for k,v in CAST[n].items()}}
