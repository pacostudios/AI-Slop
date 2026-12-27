import glob,subprocess,pathlib,shutil
O=pathlib.Path('F:/AI-Instagram/Outputs/Images/blox-machan/school'); O.mkdir(parents=True,exist_ok=True)
f=lambda n:[pathlib.Path(x).resolve().as_uri() for x in sorted(glob.glob(f'work/{n}/still-*'))]
c,g,e=f('c'),f('g'),f('e')
CSS='''*{box-sizing:border-box;margin:0}body{width:2400px;background:#120f2b;color:#fff;font-family:"Nirmala UI",sans-serif;padding:60px}
h1{font-size:84px;color:#ffd92e;font-weight:900;line-height:1.25}h1 span{color:#fff}.g{display:grid;gap:30px;margin-top:36px}.c{background:#1f1a45;border-radius:26px;overflow:hidden;display:flex;flex-direction:column}
.c i{display:block;background-size:cover}.t{padding:24px 28px 30px}.t b{display:block;font-size:44px;color:#ffd92e;line-height:1.3}.t p{font-size:29px;line-height:1.42;color:#e6e2ff}.s{display:flex;gap:10px;margin-top:16px}.s u{width:44px;height:44px;border-radius:50%;border:3px solid #fff4}'''
def card(img,h,name,text,cols=(),pos='50% 50%',size='cover'): return f'<div class=c><i style="height:{h}px;background-image:url({img});background-position:{pos};background-size:{size}"></i><div class=t><b>{name}</b><p>{text}</p>'+('<div class=s>'+''.join(f'<u style="background:{k}"></u>' for k in cols)+'</div>' if cols else '')+'</div></div>'
def page(name,h1,n,cards,H):
    p=pathlib.Path(name+'.html'); p.write_text(f'<meta charset=utf8><style>{CSS}.g{{grid-template-columns:repeat({n},1fr)}}</style><h1>{h1}</h1><div class=g>{"".join(cards)}</div>',encoding='utf8')
    edge=[x for x in ('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','C:/Program Files/Microsoft/Edge/Application/msedge.exe') if pathlib.Path(x).exists()][0]
    out=pathlib.Path(name+'.png').resolve(); subprocess.run([edge,'--headless=new','--hide-scrollbars','--allow-file-access-from-files',f'--user-data-dir={pathlib.Path("edge").resolve()}',f'--window-size=2400,{H}',f'--screenshot={out}',p.resolve().as_uri()],capture_output=True,timeout=60)
    from PIL import Image; Image.open(out).convert('RGB').save(O/(name+'.jpg'),quality=92); print(name,Image.open(out).size)
page('characters','ഈ നാട്ടിൽ സ്കൂൾ നടക്കും! <span>Characters</span>',3,[
 card(c[0],900,'Unni, the hero','Always late. Crooked tie, orange school bag, big messy hair. The only child the school missed.',['#fbf6ea','#f07a26','#24406e','#b9784f'],'50% 64%'),
 card(c[1],900,'Appu, the friend','Yellow cap, green tie and bag, red shoes. He is the one who asks the scary question.',['#fbf6ea','#2fa866','#f2c230','#d23b3b'],'50% 64%'),
 card(c[2],900,'Ammu, the class topper (new)','Two plaits with red ribbons, pink bag. Never late, but swallowed anyway.',['#fbf6ea','#c3222a','#d8488a','#1c1310'],'50% 64%'),
 card(c[3],900,'The first pupil','Very small. A uniform from 100 years ago, bare feet, a slate that counts the days, and a faint blue glow.',['#d9c6a0','#6e5a3c','#8fd0ff','#1c2a26'],'50% 72%'),
 card(c[4],900,'The first headmaster','The villain. Black coat, white moustache, turban, burning eyes. Part 1 shows only his eyes.',['#16131c','#e9e6dc','#ff3a1c','#ffbe2e'],'50% 60%'),
 card(c[5],900,'The School','Angry sunshades for eyebrows, door for a mouth, a clock for a nose stuck at 3:59. Children in every window.',['#e9c25c','#94302a','#ff1408','#17181d'],'50% 40%')],2760)
page('environments','ഈ നാട്ടിൽ സ്കൂൾ നടക്കും! <span>Giant and places</span>',4,[
 card(g[0],960,'The giant standing','Laterite and yellow plaster. Water tanks for knees and elbows, school steps for feet, classroom benches for arms.'),
 card(g[2],960,'It walks','Roots and earth still hang under it. The doors open and it has teeth.'),
 card(e[1],960,'Size','This is Unni in front of it, for scale.'),
 card(g[3],960,'Freedom','The bell rings, the eyes go dark, it sits down and the children fly out glowing.'),
 card(e[0],960,'The school road','Broken gate ("Be on time!"), footprints in the road, lost bags, and a hole where the school used to be.'),
 card(g[1],960,'The windows','Sad faces behind the bars, all the way down to the ankles.'),
 card(e[3],960,"The headmaster's room",'Behind the eyes. A chair far too big, levers that make it walk, a bell rope nobody can reach.'),
 card(e[2],960,'The boy in the chair','100 years of waiting. The board says: "When is the bell?"')],2840)
