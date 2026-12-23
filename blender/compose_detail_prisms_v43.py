"""Compose Stage 2 detail sheets for the SLx 1x & 3x MicroPrisms (phone friendly).
Exactly 2 columns, 680 px tiles: part name on top; two rows of real photo | render from the same
side and tilt; a close-up pair of the most distinctive detail; last row rear 3/4 render | lighter grey view.
Usage: python3 blender/compose_detail_prisms_v43.py <render_dir> <out_dir>
Photos are reference only and are never committed.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

render_dir, out_dir = sys.argv[1], sys.argv[2]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
refs = os.path.join(root, 'previews', 'v43_wave2_rough', '_refs', 'extra')
os.makedirs(out_dir, exist_ok=True)

def font(size, bold=True):
    p = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()

def crop_photo(im, box=None, pad=0.05, thresh=238):
    im = im.convert('RGB')
    if box:
        im = im.crop(box)
        return im
    w, h = im.size
    px = im.load()
    xs, ys = [], []
    step = max(1, min(w, h) // 300)
    for y in range(0, h, step):
        for x in range(0, w, step):
            r, g, b = px[x, y]
            if r < thresh or g < thresh or b < thresh:
                xs.append(x); ys.append(y)
    if not xs:
        return im
    x0, x1 = max(0, min(xs) - int(w * pad)), min(w, max(xs) + int(w * pad))
    y0, y1 = max(0, min(ys) - int(h * pad)), min(h, max(ys) + int(h * pad))
    return im.crop((x0, y0, x1, y1))

def crop_render(im, box=None, pad=0.05):
    im = im.convert('RGBA')
    bg = Image.new('RGB', im.size, (248, 249, 250))
    bg.paste(im, mask=im.split()[3])
    if box:
        return bg.crop(box)
    bb = im.getbbox()
    if not bb:
        return bg
    w, h = im.size
    x0, y0, x1, y1 = bb
    pw, ph = int((x1 - x0) * pad), int((y1 - y0) * pad)
    return bg.crop((max(0, x0 - pw), max(0, y0 - ph), min(w, x1 + pw), min(h, y1 + ph)))

TW = TH = 680
GAP = 14
HDR = 70
LBL = 40
ROWS = 4
W = GAP + 2 * (TW + GAP)
H = HDR + ROWS * (LBL + TH + GAP) + GAP

SHEETS = {
    'slx1x': dict(
        title='Primary Arms SLx 1x - detail check',
        rows=[
            [('photo', 'slx1x_pa_03.jpg', None, 'Real photo (front-left 3/4)'),
             ('render', 'optics_slx1x_pa03.png', None, 'Render (same side and tilt)')],
            [('photo', 'slx1x_pa_04.jpg', None, 'Real photo (rear-right 3/4)'),
             ('render', 'optics_slx1x_pa04.png', None, 'Render (same side and tilt)')],
            [('photo', 'slx1x_pa_02.jpg', (560, 120, 1500, 1060), 'Real photo close-up: illumination dial + saddle'),
             ('render', 'optics_slx1x_cu02.png', None, 'Render close-up: illumination dial + saddle')],
            [('render', 'optics_slx1x_r4l.png', None, 'Render (rear-left 3/4)'),
             ('render', 'optics_slx1x_grey_34.png', None, 'Render (lighter grey)')],
        ]),
    'slx3x': dict(
        title='Primary Arms SLx 3x - detail check',
        rows=[
            [('photo', 'slx3x_pa_03.jpg', None, 'Real photo (front-left 3/4)'),
             ('render', 'optics_slx3x_pa03.png', None, 'Render (same side and tilt)')],
            [('photo', 'slx3x_pa_04.jpg', None, 'Real photo (rear-right 3/4)'),
             ('render', 'optics_slx3x_pa04.png', None, 'Render (same side and tilt)')],
            [('photo', 'slx3x_pa_03.jpg', (560, 420, 1500, 1300), 'Real photo close-up: cantilever pocket + clamp'),
             ('render', 'optics_slx3x_cu03.png', None, 'Render close-up: cantilever pocket + clamp')],
            [('render', 'optics_slx3x_prof_l.png', 'flip', 'Render (left side profile)'),
             ('render', 'optics_slx3x_grey_34.png', None, 'Render (lighter grey)')],
        ]),
}

# close-up render crops (render pixels, 800x640 frames)
RCROP = {}

for key, spec in SHEETS.items():
    canvas = Image.new('RGB', (W, H), (232, 234, 238))
    d = ImageDraw.Draw(canvas)
    d.text((GAP + 6, 16), spec['title'], fill=(15, 18, 24), font=font(34))
    for ri, row in enumerate(spec['rows']):
        y0 = HDR + ri * (LBL + TH + GAP)
        for ci, (kind, fname, box, label) in enumerate(row):
            x0 = GAP + ci * (TW + GAP)
            d.rectangle([x0, y0, x0 + TW, y0 + LBL - 4], fill=(38, 42, 50))
            d.text((x0 + 12, y0 + 7), label, fill=(240, 242, 245), font=font(22))
            ty = y0 + LBL
            d.rectangle([x0, ty, x0 + TW, ty + TH], fill=(255, 255, 255) if kind == 'photo' else (248, 249, 250),
                        outline=(190, 195, 204), width=2)
            flip = box == 'flip'
            if flip:
                box = None
            if kind == 'photo':
                im = crop_photo(Image.open(os.path.join(refs, fname)), box)
            else:
                rb = RCROP.get((key, fname)) if ri == 2 else None
                rim = Image.open(os.path.join(render_dir, fname))
                if flip:
                    rim = rim.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                im = crop_render(rim, rb)
            im.thumbnail((TW - 28, TH - 28), Image.Resampling.LANCZOS)
            canvas.paste(im, (x0 + (TW - im.width) // 2, ty + (TH - im.height) // 2))
    out = os.path.join(out_dir, f'{key}.png')
    canvas.save(out)
    print('Saved', out, canvas.size)
