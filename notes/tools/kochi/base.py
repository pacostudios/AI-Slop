"Shared by parts 4, 5 and 6: people, camera and helpers (from part3.py)."
import json,sys,os,shutil,copy
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import C
from math import atan2,degrees,hypot,asin
V=dict(meera=2,roshan=-1.5,freddy=.5,principal=-3,kuttappan=-4); HX,HZ=300,300; YX,YZ=420,100; RX,RZ=-250,0; LX,LZ=700,100; KX,KZ=840,100
for k,v in C.items(): v.pop('pos'); v.update(pos=[HX,340],show=False); v.update({'voice':V[k]} if k in V else {})
for k in ('jithu','meera','freddy','roshan'): C[k]['holds']=True
C['suresh']={**C['freddy'],'shirt':'#e8b23a','pants':'#3a3a48','hair':'#1c1512','hairStyle':'short','edge':'#e8b23a','arms':'#e8b23a','caption':'#ffe08a','voice':1.2,'face':'smile'}; C['suresh'].pop('power'); C['suresh'].pop('inner')
def sh(at,on,yaw=0,dist=14,height=4.8,look=4.6,fov=40,push=.1,**k): return {"at":at,"on":on,"cam":"wide","yaw":yaw,"dist":dist,"height":height,"look":look,"fov":fov,"push":push,**k}
def do(at,who=None,**k): return {"at":at,**({"who":who} if who else {}),**k}
def put(who,x,z,turn=0,at=0,**k): return do(at,who,place=[x,z],turn=turn,dur=.01,show=True,**k)
def prop(at,n,to=None,o=None,**k): return do(at,prop=n,**({"to":to} if to else {}),**({"open":o} if o is not None else {}),**k)
def gone(at,*names): return [do(at,prop=n,show=False) for n in names]
def bug(at,x,z,up,turn=-24,size=.5,**k): return put("kuttappan",x,z,turn,at,**{"up":up,"size":size,"out":0,"hold":None,**k})
def lift(s): return {**s,"look":round(s["look"]-.45,2)} if isinstance(s["on"],str) and s["dist"]<=16 and s["look"]>=4.4 else s
def name(at,text,col,len=1.5): return {"at":at,"text":text,"y":.17,"size":.062,"len":len,"color":col}
def face(a,b): return round(degrees(atan2(b[0]-a[0],b[1]-a[1])))
hi="prosody:expressive_high"; W="style:whispering"; SH="style:shouting"; NOW="emotion:contentment "+hi
clean=do(0,statue=0,swarm=0,cheer=0,empty=0,night=0,blackout=0,fear=0,dur=.01)
def off(at=0): return do(at,"all",show=False,spark=0,tag=None,out=0,hold=None,up=0,smoke=0,nobag=1,dur=.01)
L=[]
def line(by,text,en,keys,tone,shots,acts,pause=.1,**k): L.append({"by":by,"text":text,"en":en,"keys":keys.split(),"tone":tone.split(),"pause":pause,**k,"shots":[{"steady":1,**lift(s)} for s in shots],"do":acts})
def save(folder,title,post,places,outro,tune=None):
    use=json.dumps(L,ensure_ascii=False); cast={k:v for k,v in C.items() if f'"{k}"' in use}
    for l in L:
        e=1-l['pause']/(l['pause']+max(1.0,len(l['text'])/15)); late=[q['at'] for q in l['shots']+l['do'] if q['at']!='end' and q['at']>e and any(z['at']=='end' for z in l['shots'])]
        if late: print('TOO LATE',l['en'],late,round(e,2))
    S={"film":{"samples":8,"shutter":.15},"title":title,"language":"ml","post":post+"\n\nThis audio was created with Boson AI's Higgs Audio - https://www.boson.ai/higgs-audio\n\n#malayalamcomedy #malayalamreels #hushushus #inthistown #powernaadu","look":"studio","series":"power","places":places,"sound":"wide","sets":True,"captions":"word","captionY":.73,**({"tune":tune} if tune else {}),"outro":outro,"music":{"volume":0},"voice":{"style":"talk","seed":7,"tempo":1.0,"gap":.12}}
    j=lambda o:json.dumps(o,ensure_ascii=False); d='stories/'+folder; os.makedirs(d,exist_ok=True); shutil.copy('stories/27-kochi-power-3-v2/MAKE THIS VIDEO.bat',d)
    b='{\n'+''.join(f'  {j(k)}: {j(v)},\n' for k,v in S.items())+'  "characters": {\n'+',\n'.join(f'    {j(k)}: {j(v)}' for k,v in cast.items())+'\n  },\n  "lines": [\n'+',\n'.join('    '+j(l) for l in L)+'\n  ]\n}\n'
    json.loads(b); open(d+'/story.json','w',encoding='utf-8',newline='\n').write(b); print(folder,len(L),'lines',sum(len(l['shots']) for l in L),'shots')
