# Helpers for writing a story in seconds. Times: a number = seconds after the line starts, "e" or ("e", 0.4) = after the voice ends.
import json,sys,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]; sys.path[:0]=[str(ROOT/'app'),str(ROOT/'notes/tools')]
import make_video as m, lines as W
def lengths(n,folder):
    s=W.top(n,'x','phonk',[0,5]); s['lines']=[{"by":b,"text":x,"tone":o.split()} for b,x,e,k,o in W.LINES[n]]
    try: return [len(c)/m.RATE for c in m.make_voice(s,ROOT/'stories'/folder,m.WORK/folder,saved=True)]
    except LookupError: print('no voices yet, guessing'); return m.guess_lengths(s)
class Reel:
    def __init__(s,n,folder,title,tune,pos): s.n,s.f,s.story,s.D,s.L,s.t=n,folder,W.top(n,title,tune,pos),lengths(n,folder),[],.1
    def line(s,pause,shots,acts,stickers=(),**k):
        i=len(s.L); b,x,en,keys,tone=W.LINES[s.n][i]; d=s.D[i]; tot=d+pause
        def at(q):
            v=q[1]+d if isinstance(q,tuple) else d if q=='e' else q
            assert v<=tot+.01,(i+1,q,round(tot,2)); return round(v/tot,4)
        fix=lambda e:{**e,"at":at(e["at"])}
        if 'hush' in k: k['hush']=[at(q) for q in k['hush']]
        s.L.append({"by":b,"text":x,"en":en,"keys":keys.split(),"tone":tone.split(),"pause":round(pause,3),**k,"shots":[{"steady":1,**fix(q)} for q in shots],"do":[fix(q) for q in acts],"stickers":[fix(q) for q in stickers]})
        print(f"{i+1:2} {s.t:6.2f} voice {d:.2f} pause {pause:.2f}  {en}"); s.t+=tot
    def save(s,**k):
        s.story.update(k); s.story['lines']=s.L; (ROOT/'stories'/s.f/'story.json').write_text(json.dumps(s.story,ensure_ascii=False,indent=1),encoding='utf-8'); print('total',round(s.t+(s.story.get('outro') or {}).get('len',.6),1))
def sh(at,on,yaw=0,dist=14,height=4.8,look=4.6,fov=40,push=.1,**k): return {"at":at,"on":on,"cam":"wide","yaw":yaw,"dist":dist,"height":height,"look":look,"fov":fov,"push":push,**k}
def do(at,who=None,**k): return {"at":at,**({"who":who} if who else {}),**k}
def put(who,x,z,turn=0,at=0,**k): return do(at,who,place=[x,z],turn=turn,dur=.01,show=True,**{'up':0,**k})
def sfx(at,*n): return [do(at,sfx=x) for x in n]
def big(at,text,y=.2,size=.07,len=1.2,color="#ffd92e",x=.5): return {"at":at,"text":text,"x":x,"y":y,"size":size,"len":len,"color":color}
