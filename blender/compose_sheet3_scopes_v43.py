
exec(open('/workspace/bmg-scratch/scp3_finish/sh/prep.py').read().split('from PIL import ImageDraw')[0])
from PIL import ImageDraw, ImageFont
import os
OUT='/workspace/bmg-scratch/wt_wave2_scopes/previews/v43_wave2_rough/'
try:
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40)
    f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
except: F=f2=ImageFont.load_default()
TW,TH=800,520
def tile(im,label):
    t=Image.new('RGB',(TW,TH),'white'); im=im.copy(); im.thumbnail((TW-30,TH-60))
    t.paste(im,((TW-im.width)//2, 40+(TH-60-im.height)//2))
    ImageDraw.Draw(t).text((14,8),label,fill=(20,20,20),font=f2)
    return t
def turret(im, cx, w=0.36):
    W,H=im.size; return im.crop((max(int((cx-w/2)*W),0),0,min(int((cx+w/2)*W),W),H))
def grey34(s, flip): return rend(S+s+'_34_g.png', flip)
specs={
 'credo16': dict(title='Trijicon Credo 1-6x24 (CR624-C-2900015) - Stage 1 rough',
   side_p=(R+'extra/credo15_tj_90.jpg','Real side: Trijicon gallery spin image (credo15_tj_90, used as side ref)'),
   side_r=rend(S+'credo16_side_d.png',False), tside=0.653, tsr=0.646,
   p34=(R+'credo16_1.jpg','Real 3/4: EuroOptic CR624-C-2900015 slant photo'),
   r34=rend(S+'credo16_34_d.png',False), g34=grey34('credo16',False), t34=0.40),
 'nx8': dict(title='Nightforce NX8 1-8x24 F1 C654 (capped) - Stage 1 rough',
   side_p=(R+'extra/nx8_c654_4_w.png','Real side: Nightforce NX8 C654 gallery side view'),
   side_r=rend(S+'nx8_side_d.png',True), tside=0.403, tsr=0.262,
   p34=(R+'extra/nx8_c654_1_w.png','Real 3/4: Nightforce NX8 C654 gallery view'),
   r34=rend(S+'nx8_34_d.png'), g34=grey34('nx8',False), t34=0.46),
 'atacr18': dict(title='Nightforce ATACR 1-8x24 F1 C653 - Stage 1 rough',
   side_p=(R+'extra/atacr_c653_4_w.png','Real side: Nightforce ATACR C653 gallery side view'),
   side_r=rend(S+'atacr18_side_d.png',True), tside=0.354, tsr=0.237,
   p34=(R+'extra/atacr_c653_1_w.png','Real 3/4: Nightforce ATACR C653 gallery view'),
   r34=rend(S+'atacr18_34_d.png'), g34=grey34('atacr18',False), t34=0.46),
}
for k,v in specs.items():
    sp=photo(v['side_p'][0]); p34=photo(v['p34'][0])
    rows=[
     (tile(sp,v['side_p'][1]), tile(v['side_r'],'Render, side (near-black)')),
     (tile(p34,v['p34'][1]), tile(v['r34'],'Render, 3/4 approx same view (near-black)')),
     (tile(turret(sp,v['tside']),'Real turret area, side photo crop'), tile(turret(v['side_r'],v['tsr']),'Render turret area, side crop')),
     (tile(p34,'Real 3/4 (same photo)'), tile(v['g34'],'Render 3/4, lighter grey')),
    ]
    TOP=90
    sh=Image.new('RGB',(TW*2+30, TOP+len(rows)*(TH+10)+10),'white')
    d=ImageDraw.Draw(sh); d.text((20,22),v['title'],fill='black',font=F)
    for i,(a,b) in enumerate(rows):
        y=TOP+i*(TH+10); sh.paste(a,(10,y)); sh.paste(b,(TW+20,y))
    sh.save(OUT+'sheet3_'+k+'.png'); print(k, sh.size)
