from PIL import Image,ImageDraw,ImageFont,ImageChops
import os
P='/workspace/bmg-scratch/wt_wave2_scopes/previews/v43_wave2_rough/'
def find(f):
    for d in ('extra/','_refs/extra/','_refs/',''):
        if os.path.exists(P+d+f): return P+d+f
    raise SystemExit(f)
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
W,H=680,460
def crop(im,flat):
    im=im.convert('RGBA'); b=Image.new('RGBA',im.size,flat); b.alpha_composite(im); b=b.convert('RGB')
    bg=Image.new('RGB',b.size,b.getpixel((2,2))); d=ImageChops.difference(b,bg).convert('L').point(lambda v:255 if v>14 else 0)
    x=d.getbbox(); return b.crop(x) if x else b
def tile(path,flat):
    im=crop(Image.open(path),flat); k=min((W-50)/im.width,(H-50)/im.height); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    t=Image.new('RGB',(W,H),flat[:3]); t.paste(im,((W-im.width)//2,(H-im.height)//2)); return t
Wt=(255,255,255,255); G=(236,236,236,255)
def sheet(out,title,rows):
    s=Image.new('RGB',(W*2+30,80+len(rows)*(H+54)),(255,255,255)); d=ImageDraw.Draw(s); d.text((14,20),title,fill=0,font=F(32))
    y=80
    for r in rows:
        for i,(lab,p,f) in enumerate(r):
            x=10+i*(W+10); d.rectangle([x,y,x+W,y+38],fill=(30,36,46)); d.text((x+10,y+8),lab,fill='white',font=F(19)); s.paste(tile(p,f),(x,y+38))
        y+=H+54
    s.save(P+out); print(out,s.size)
f='/workspace/bmg-scratch/fixv/f_'
for k,n,t in(('nx8','nx8_c654','Nightforce NX8 1-8x24 (C654)'),('atacr18','atacr_c653','Nightforce ATACR 1-8x24 (C653)')):
    sheet(f'sheet3_{k}.png',t+' - shape check',[
     [('Real photo: side',find(n+'_4_w.png'),Wt),('3D model: side',f+k+'_side.png',G)],
     [('Real photo: front angle',find(n+'_1_w.png'),Wt),('3D model: front angle',f+k+'_front.png',G)],
     [('Real photo: rear angle',find(n+'_2_w.png'),Wt),('3D model: rear angle',f+k+'_rear.png',G)],
     [('Real photo: other side',find(n+'_3_w.png'),Wt),('3D model: lighter grey',f+k+'_grey.png',G)]])
sheet('sheet3_credo16.png','Trijicon Credo 1-6x24 - shape check',[
 [('Real photo: side (Trijicon gallery)',find('credo15_tj_90.jpg'),Wt),('3D model: side',f+'credo16_side.png',G)],
 [('Real photo: front angle',find('credo16_1.jpg'),Wt),('3D model: front angle',f+'credo16_front.png',G)],
 [('3D model: from the other side',f+'credo16_rear.png',G),('3D model: lighter grey',f+'credo16_grey.png',G)]])
