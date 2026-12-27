# moments.py <story> <per shot> <shard> <shards> : pictures at the real voice timing, several in each shot
import sys,json,subprocess,glob,os,shutil,pathlib; sys.path.insert(0,'app'); sys.dont_write_bytecode=True; import make_video as m
N,k,w,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); HOME=pathlib.Path(sys.argv[5]); s=json.load(open(f'stories/{N}/story.json',encoding='utf8')); m.NARRATOR=HOME/'narrator'
D=[len(c)/m.RATE for c in m.make_voice(s,HOME/'stories'/N,HOME/'work'/N,saved=True)]; real=m.timeline(D,[l['pause'] for l in s['lines']]); src=pathlib.Path('app/make_video.py').read_text(encoding='utf8')
a='timeline(guess_lengths(story) if quiet'; assert src.count(a)==1; pathlib.Path('app/make_timed.py').write_text(src.replace(a,f'timeline({D} if quiet'),encoding='utf8'); ts=[]
for a,l in zip(real['lines'],s['lines']):
    q=a['end']-a['start']; f=lambda v:(a['voiceEnd']-a['start'])/q if v=='end' else v; S=l['shots']
    for i,h in enumerate(S): x=f(h['at']); e=f(S[i+1]['at']) if i+1<len(S) else 1; ts+=[a['start']+(x+(e-x)*(j+.5)/k)*q for j in range(k)]
ids=list(range(len(ts)))[w*len(ts)//n:(w+1)*len(ts)//n]; O=f'../../shots/{N}-m'; os.makedirs(O,exist_ok=True)
for f in glob.glob(f'work/{N}/still-*'): os.remove(f)
q=subprocess.run([sys.executable,'-I','app/make_timed.py',N,'--silent','--stills',','.join(f'{ts[i]:.2f}' for i in ids)],capture_output=True,text=True,encoding='utf8')
for x,i in zip(sorted(glob.glob(f'work/{N}/still-*')),ids): shutil.copy(x,f'{O}/{i+1:03d}.jpg')
print(q.returncode,len(ids),q.stderr[-400:] if q.returncode else '')
