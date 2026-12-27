"Covers of parts 3 (V2), 4, 5 and 6. Run from the main folder: python notes/tools/kochi/covers.py -> stories/<part>/cover.jpg"
import subprocess,glob,sys
from base import *
from PIL import Image,ImageEnhance,ImageDraw,ImageFilter
sys.path.insert(0,'app'); import make_video as m
C['roshan']['plaster']=True; C['principal']['power']='all'
def T(t,y,size,c): return {"at":0,"text":t,"x":.5,"y":y,"size":size,"len":2.6,"color":c}
def title(a,b,part,s=.082,f=.05,y=.182): return [T(a,y,f,"#ffffff"),T(b,.262,s,"#ffd92e"),T(part,.845,.045,"#8dffc0")]
def cam(x,z,d=16.5,h=1.8,look=6.9,yaw=0,fov=48): return [sh(0,[x,z],yaw,d,h,look,fov,0)]
P,JX={},RX+7
P['27-kochi-power-3-v2']=(cam(YX,YZ),[do(0,night=.75,blackout=.35,fear=1,dur=.01),put("jithu",YX-2.05,YZ+2.8,24,pose="halt",face="smug",spark=1),put("roshan",YX+2,YZ+1.2,-10,pose="shock",face="shock",bites=1),prop(0,"blaze",[YX+2,0,YZ+.2,3.2],.62,dur=.01),prop(0,"cloud",[YX,12.8,YZ-5,8.5],.5,dur=.01),prop(0,"board",[YX,0,YZ,0],1,dur=.01)],title("ഒരു ലക്ഷം","സുരേഷ്!","ഭാഗം 3"))
P['31-kochi-power-4']=(cam(LX,LZ),[do(0,night=1,dur=.01),put("jithu",LX-2.1,LZ+2.8,20,pose="halt",face="shock",spark=1),prop(0,"stone2",[LX+2.5,0,LZ+.4,-10],.55,dur=.01),put("freddy",LX+2.5,LZ+.4,-10,pose="scared",face="scared")],title("പവറുള്ളവരെ","കാണാനില്ല!","ഭാഗം 4",.068))
P['32-kochi-power-5']=(cam(JX,RZ+9,17.5,2,8.5,0,54),[do(0,night=1,dur=.01),put("jithu",JX-2.3,RZ+11.6,20,pose="halt",face="smug",spark=1),prop(0,"elephant",[JX+2.4,0,RZ-5,-16,0],1,dur=.01)],title("കൊച്ചി ബ്ലോക്കിൽ","ആന!","ഭാഗം 5",.095,.043,.176))
P['33-kochi-power-6']=(cam(HX,HZ-3),[do(0,night=.7,empty=1,statue=1,dur=.01),prop(0,"crack",[0,0,0,0],1,dur=.01),put("jithu",HX-2.1,HZ-.2,20,pose="halt",face="angry"),put("principal",HX+2.1,HZ-1.8,-10,pose="shock",face="shock")],title("അവസാനത്തെ","പേര്!","അവസാന ഭാഗം",.088,.05,.166))
sel=[k for k in P if not sys.argv[1:] or k in sys.argv[1:]]; N='cover-tmp'; d=m.ROOT/'stories'/N; d.mkdir(exist_ok=True)
for shots,acts,st in (P[k] for k in sel): L.append({"text":"ഒന്ന് രണ്ട് മൂന്ന് നാല്.","en":"x","pause":1.6,"shots":shots,"do":[off(),clean,*acts],"stickers":st})
o=json.load(open(m.ROOT/'stories/31-kochi-power-4/story.json',encoding='utf8')); [o.pop(k) for k in ('outro','post','sound')]
o.update(title='c',post='x',captions='none',places=['library','jam','finale','yard'],characters={k:C[k] for k in ('jithu','freddy','roshan','principal')},lines=L)
(d/'story.json').write_text(json.dumps(o,ensure_ascii=False),encoding='utf8')
try:
    q=m.load(d); t=m.timeline(m.guess_lengths(q),[l['pause'] for l in L]); ts=','.join(f"{a['voiceEnd']+.7:.2f}" for a in t['lines']); w=str(m.ROOT/'work'/N/'still-*')
    for f in glob.glob(w): os.remove(f)
    r=subprocess.run([sys.executable,'-I',str(m.ROOT/'app/make_video.py'),N,'--silent','--no-captions','--width','1080','--stills',ts],capture_output=True,text=True,encoding='utf8')
    if r.returncode: print(r.stdout[-300:],r.stderr[-800:])
finally: shutil.rmtree(d)
for k,f in zip(sel,sorted(glob.glob(w))):
    a=Image.open(f).convert('RGB'); W,H=a.size; b=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(a).enhance(1.14)).enhance(1.05)).enhance(1.06)
    k1=Image.new('L',(W,H),0); ImageDraw.Draw(k1).ellipse((-260,-120,W+260,H+120),fill=255); k1=k1.filter(ImageFilter.GaussianBlur(220))
    Image.composite(b,ImageEnhance.Brightness(b).enhance(.55),k1).save(m.ROOT/'stories'/k/'cover.jpg',quality=94); print(k,W,H)
