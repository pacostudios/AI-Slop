import sys,glob,subprocess,pathlib
from PIL import Image
src,out,title,big,low,c1,c2,c3=sys.argv[1:9]; Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS).save('base.png')
top=int(sys.argv[9]) if len(sys.argv)>9 else 240; s1,s2,s3=(int(v) for v in (sys.argv[10] if len(sys.argv)>10 else '76,150,92').split(','))
h=f'''<body style="margin:0;width:1080px;height:1920px;overflow:hidden;background:url(base.png);position:relative;font-family:'Nirmala UI';font-weight:700;text-align:center">
<style>div{{position:absolute;left:0;width:1080px;white-space:nowrap;paint-order:stroke fill;-webkit-text-stroke:26px #1c0a45;filter:drop-shadow(0 9px 0 #1c0a45)}}</style>
<div style="top:{top}px;font-size:{s1}px;line-height:{int(s1*1.6)}px;color:{c1}">{title}</div><div style="top:{top+int(s1*1.75)}px;font-size:{s2}px;line-height:{int(s2*1.35)}px;color:{c2};-webkit-text-stroke-width:32px">{big}</div>
<div style="top:1540px;font-size:{s3}px;line-height:{int(s3*1.45)}px;color:{c3}">{low}</div></body>'''
open('c.html','w',encoding='utf-8').write(h); P=pathlib.Path('.').resolve()
subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless','--disable-gpu',f'--user-data-dir={P}\\edge','--hide-scrollbars','--window-size=1080,1920',f'--screenshot={P}\\cover.png',(P/'c.html').as_uri()],capture_output=True,timeout=60)
c=Image.open('cover.png').convert('RGB'); print(c.size); c.save(out,quality=95); c.resize((540,960)).save('v.jpg',quality=90)
