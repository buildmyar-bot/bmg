# Stage 2 detail sheets for Credo 1-6x24, NX8 C654, ATACR C653
# usage: python3 blender/compose_detail_scopes_v43.py <render_dir>
# render_dir holds <key>_<view>.png (key = nx8, atacr18, credo16)
from PIL import Image, ImageDraw, ImageFont, ImageChops
import os, sys
RR = sys.argv[1] if len(sys.argv) > 1 else '/workspace/bmg-scratch/sd5/fx/'
P = '/workspace/bmg-scratch/wt_wave2_scopes/previews/v43_wave2_rough/'
OUT = '/workspace/bmg-scratch/wt_wave2_scopes/previews/v43_wave2_detail/'
os.makedirs(OUT, exist_ok=True)
def find(f):
    for d in ('extra/', '_refs/extra/', '_refs/', ''):
        if os.path.exists(P + d + f): return P + d + f
    raise SystemExit(f)
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
W, H = 680, 460
MARGIN = 0.06   # same margin fraction on photo and render tiles
BG = (255, 255, 255)
def flat_bg(im):
    im = im.convert('RGBA'); b = Image.new('RGBA', im.size, BG + (255,)); b.alpha_composite(im); return b.convert('RGB')
def content_bbox(b):
    bg = Image.new('RGB', b.size, b.getpixel((2, 2)))
    d = ImageChops.difference(b, bg).convert('L').point(lambda v: 255 if v > 14 else 0)
    return d.getbbox()
def fit(im, box_px):
    """Scale crop box_px of im to fit tile with MARGIN, centred."""
    im = im.crop(box_px)
    k = min(W * (1 - 2 * MARGIN) / im.width, H * (1 - 2 * MARGIN) / im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    t = Image.new('RGB', (W, H), BG); t.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return t
def tile_auto(path):
    im = flat_bg(Image.open(path)); bb = content_bbox(im)
    return fit(im, bb)
def tile_frac(path, box):
    im = flat_bg(Image.open(path)); w, h = im.size
    return fit(im, (int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
def tile_alpha_crop(path, box):
    """Render crop given as fractions; if the crop cuts the object, fall back to content bbox of the crop."""
    im = flat_bg(Image.open(path)); w, h = im.size
    return fit(im, (int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
def tile_obj(path, box):
    """Crop given as fractions of the object's own bounding box, so photo and render crops match."""
    im = flat_bg(Image.open(path)); x0, y0, x1, y1 = content_bbox(im); w, h = x1 - x0, y1 - y0
    return fit(im, (int(x0 + box[0] * w), int(y0 + box[1] * h), int(x0 + box[2] * w), int(y0 + box[3] * h)))
def sheet(out, title, rows):
    s = Image.new('RGB', (W * 2 + 30, 80 + len(rows) * (H + 54)), (255, 255, 255)); d = ImageDraw.Draw(s)
    d.text((14, 20), title, fill=0, font=F(32))
    y = 80
    for r in rows:
        for i, (lab, tile) in enumerate(r):
            x = 10 + i * (W + 10); d.rectangle([x, y, x + W, y + 38], fill=(30, 36, 46))
            d.text((x + 10, y + 8), lab, fill='white', font=F(19)); s.paste(tile, (x, y + 38))
        y += H + 54
    s.save(OUT + out); print(OUT + out, s.size)
def R(k, v): return os.path.join(RR, k + '_' + v + '.png')
for k, n, t in (('nx8', 'nx8_c654', 'Nightforce NX8 1-8x24 (C654)'), ('atacr18', 'atacr_c653', 'Nightforce ATACR 1-8x24 (C653)')):
    sheet(k + '.png', t + ' - detail check', [
        [('Real photo: side', tile_auto(find(n + '_4_w.png'))), ('3D model: side', tile_auto(R(k, 'sideL')))],
        [('Real photo: front angle', tile_auto(find(n + '_1_w.png'))), ('3D model: front angle', tile_auto(R(k, 'front')))],
        [('Real photo: rear angle', tile_auto(find(n + '_2_w.png'))), ('3D model: rear angle', tile_auto(R(k, 'rear')))],
        [('Real photo: turret and zoom ring close-up', tile_obj(find(n + '_1_w.png'), (0.08, 0.12, 0.85, 0.85))),
         ('3D model: turret and zoom ring close-up', tile_obj(R(k, 'front'), (0.08, 0.12, 0.85, 0.85)))],
        [('Real photo: other side', tile_auto(find(n + '_3_w.png'))), ('3D model: other side', tile_auto(R(k, 'sideR')))],
        [('Real photo: front angle', tile_auto(find(n + '_1_w.png'))), ('3D model: front angle, lighter grey', tile_auto(R(k, 'grey')))]])
sheet('credo16.png', 'Trijicon Credo 1-6x24 - detail check', [
    [('Real photo: side (Trijicon gallery)', tile_auto(find('credo15_tj_270.jpg'))), ('3D model: side', tile_auto(R('credo16', 'side2')))],
    [('Real photo: front angle', tile_auto(find('credo16_1.jpg'))), ('3D model: front angle', tile_auto(R('credo16', 'frontL')))],
    [('Real photo: front view (Trijicon gallery)', tile_auto(find('credo15_tj_0.jpg'))), ('3D model: front view', tile_auto(R('credo16', 'frontview')))],
    [('Real photo: turret and zoom ring close-up', tile_obj(find('credo16_1.jpg'), (0.18, 0.0, 0.72, 0.85))),
     ('3D model: turret and zoom ring close-up', tile_obj(R('credo16', 'frontL'), (0.18, 0.0, 0.72, 0.85)))],
    [('Real photo: other side (Trijicon gallery)', tile_auto(find('credo15_tj_90.jpg'))), ('3D model: other side', tile_auto(R('credo16', 'side')))],
    [('Real photo: front angle', tile_auto(find('credo16_1.jpg'))), ('3D model: front angle, lighter grey', tile_auto(R('credo16', 'greyL')))]])
