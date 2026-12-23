# Stage 2 detail sheets for Credo 1-6x24, NX8 C654, ATACR C653 (adapted from compose_sheet3_scopes_v43.py)
# usage: python3 blender/compose_detail_scopes_v43.py <render_root>   (expects <root>/d4_<key>/{side,front,rear,close,grey}.png)
from PIL import Image, ImageDraw, ImageFont, ImageChops
import os, sys
RR = sys.argv[1] if len(sys.argv) > 1 else '/workspace/bmg-scratch/sd_detail/'
P = '/workspace/bmg-scratch/wt_wave2_scopes/previews/v43_wave2_rough/'
OUT = '/workspace/bmg-scratch/wt_wave2_scopes/previews/v43_wave2_detail/'
os.makedirs(OUT, exist_ok=True)
def find(f):
    for d in ('extra/', '_refs/extra/', '_refs/', ''):
        if os.path.exists(P + d + f): return P + d + f
    raise SystemExit(f)
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
W, H = 680, 460
Wt = (255, 255, 255, 255); G = (236, 236, 236, 255)
def flat_bg(im, flat):
    im = im.convert('RGBA'); b = Image.new('RGBA', im.size, flat); b.alpha_composite(im); return b.convert('RGB')
def autocrop(b):
    bg = Image.new('RGB', b.size, b.getpixel((2, 2))); d = ImageChops.difference(b, bg).convert('L').point(lambda v: 255 if v > 14 else 0)
    x = d.getbbox(); return b.crop(x) if x else b
def tile(path, flat, box=None):
    im = flat_bg(Image.open(path), flat)
    if box:
        w, h = im.size; im = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))
    im = autocrop(im) if box is None else im
    k = min((W-50)/im.width, (H-50)/im.height); im = im.resize((max(1, int(im.width*k)), max(1, int(im.height*k))), Image.LANCZOS)
    t = Image.new('RGB', (W, H), flat[:3]); t.paste(im, ((W-im.width)//2, (H-im.height)//2)); return t
def sheet(out, title, rows):
    s = Image.new('RGB', (W*2+30, 80+len(rows)*(H+54)), (255, 255, 255)); d = ImageDraw.Draw(s); d.text((14, 20), title, fill=0, font=F(32))
    y = 80
    for r in rows:
        for i, (lab, p, f, box) in enumerate(r):
            x = 10+i*(W+10); d.rectangle([x, y, x+W, y+38], fill=(30, 36, 46)); d.text((x+10, y+8), lab, fill='white', font=F(19)); s.paste(tile(p, f, box), (x, y+38))
        y += H+54
    s.save(OUT + out); print(OUT + out, s.size)
for k, n, t in (('nx8', 'nx8_c654', 'Nightforce NX8 1-8x24 (C654)'), ('atacr18', 'atacr_c653', 'Nightforce ATACR 1-8x24 (C653)')):
    r = RR + 'd4_' + ('nx8' if k == 'nx8' else 'atacr') + '/'
    sheet(k + '.png', t + ' - detail check', [
        [('Real photo: side', find(n+'_4_w.png'), Wt, None), ('3D model: side', r+'side.png', G, None)],
        [('Real photo: front angle', find(n+'_1_w.png'), Wt, None), ('3D model: front angle', r+'front.png', G, None)],
        [('Real photo: rear angle', find(n+'_2_w.png'), Wt, None), ('3D model: rear angle', r+'rear.png', G, None)],
        [('Real photo: turret and zoom ring close-up', find(n+'_1_w.png'), Wt, (0.0, 0.0, 1.0, 0.80)), ('3D model: turret and zoom ring close-up', r+'close.png', G, None)],
        [('Real photo: other side', find(n+'_3_w.png'), Wt, None), ('3D model: lighter grey', r+'grey.png', G, None)]])
r = RR + 'd4_credo/'
sheet('credo16.png', 'Trijicon Credo 1-6x24 - detail check', [
    [('Real photo: side (Trijicon gallery)', find('credo15_tj_90.jpg'), Wt, None), ('3D model: side', r+'side.png', G, None)],
    [('Real photo: front angle', find('credo16_1.jpg'), Wt, None), ('3D model: front angle', r+'front.png', G, None)],
    [('Real photo: rear angle (Trijicon gallery)', find('credo15_tj_0.jpg'), Wt, None), ('3D model: rear angle', r+'rear_v2.png', G, None)],
    [('Real photo: turret and zoom ring close-up', find('credo16_1.jpg'), Wt, (0.0, 0.27, 0.62, 0.60)), ('3D model: turret and zoom ring close-up', r+'close.png', G, None)],
    [('Real photo: other side (Trijicon gallery)', find('credo15_tj_270.jpg'), Wt, None), ('3D model: lighter grey', r+'grey.png', G, None)]])
