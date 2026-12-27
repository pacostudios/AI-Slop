# mk.py <name> <looks.py> [film 0/1] : full-size stills of the school world
import json,sys,subprocess,glob,os,pathlib
sys.dont_write_bytecode=True; sys.path.insert(0,'app'); import make_video as m; from PIL import Image
N=sys.argv[1]; FILM=int(sys.argv[3]) if len(sys.argv)>3 else 1
RX,RZ=400,520; HX,HZ=400,520; CH=json.load(open('chars3.json',encoding='utf-8')); NIGHT=1; EXTRA={}
def cam(on,d,h,l,fov=48,**k): return {"at":0,"on":on,"cam":"wide","yaw":0,"push":0,"dist":d,"height":h,"look":l,"fov":fov,"steady":1,**k}
def who(w,x,z,turn,**d): return {"at":0,"who":w,"place":[x,z],"turn":turn,"dur":.01,"show":True,**d}
def giant(**k): return {"at":0,"dur":.01,"giant":k}
def line(c,*do): return {"by":"unni","text":"ഒന്ന് രണ്ട് മൂന്ന് നാല്.","en":"x","pause":1.6,"shots":[c],"do":[{"at":0,"who":"all","show":False},{"at":0,"dur":.01,"night":NIGHT},*do]}
exec(open(sys.argv[2],encoding='utf-8').read())
o={"title":"c","language":"ml","post":"x","look":"studio","sets":True,"series":"school","captions":"none","music":{"volume":0},"voice":{"style":"talk","seed":7},"characters":{k:{"phone":False,"pos":[RX,RZ],"turn":0,"pose":"idle","face":"smile","show":False,**v} for k,v in CH.items()},"lines":L}
if FILM: o['film']={"samples":8,"shutter":.05,"grain":.2,"noise":.6,**EXTRA}
d=pathlib.Path('stories')/N; d.mkdir(parents=True,exist_ok=True); (d/'story.json').write_text(json.dumps(o,ensure_ascii=False),encoding='utf8')
q=m.load(d); t=m.timeline(m.guess_lengths(q),[l['pause'] for l in L]); print("stills"); ts=[round(a['voiceEnd']+.7,2) for a in t['lines']]
for f in glob.glob(f'work/{N}/still-*'): os.remove(f)
r=subprocess.run([sys.executable,'-I','-X','utf8','app/make_video.py',N,'--silent','--no-captions','--stills',','.join(map(str,ts))],capture_output=True,text=True,encoding='utf8'); print(r.returncode,r.stdout[-150:],r.stderr[-900:])
f=sorted(glob.glob(f'work/{N}/still-*')); w=min(480,1900//max(1,len(f))) ; S=Image.new('RGB',(w*len(f),w*16//9)); [S.paste(Image.open(x).convert('RGB').resize((w,w*16//9)),(w*i,0)) for i,x in enumerate(f)]; S.save(N+'.jpg',quality=88)
