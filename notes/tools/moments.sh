cd /f/AI-Instagram/Roblox-Video-Setup; H=F:/AI-Instagram/Roblox-Video-Setup; T=/f/AI-Instagram/Environment/temp/pt; P=/f/AI-Instagram/Environment/venv/Scripts/python.exe; rm -f $T/shots/$1-m/*.jpg
for w in 0 1; do D=$T/shard$w/r; cp -r app $D/; cp -r assets/audio/tunes $D/assets/audio/; mkdir -p $D/stories/$1; cp -r stories/$1/. $D/stories/$1/; (cd $D; timeout 170 $P -X utf8 $H/notes/tools/moments.py $1 $2 $w 2 $H 2>&1 | tail -1) & done; wait
$P -X utf8 - $1 $T $3 <<'Q'
import sys,glob; from PIL import Image,ImageDraw,ImageFont
N,T,C=sys.argv[1],sys.argv[2].replace('/f/','F:/'),int(sys.argv[3]); f=sorted(glob.glob(f'{T}/shots/{N}-m/*.jpg')); W=1900//C; H=W*16//9; F=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18); per=C*(1500//H)
for p in range(0,len(f),per):
    g=f[p:p+per]; S=Image.new('RGB',(C*W,-(-len(g)//C)*H))
    for i,x in enumerate(g): S.paste(Image.open(x).resize((W,H)),(i%C*W,i//C*H)); ImageDraw.Draw(S).text((i%C*W+4,i//C*H+2),x[-7:-4],font=F,fill='#ffe45a',stroke_width=3,stroke_fill='#000')
    S.save(f'{T}/{N[:2]}-{p//per+1}.jpg',quality=88); print(f'{T}/{N[:2]}-{p//per+1}.jpg',len(g))
Q
