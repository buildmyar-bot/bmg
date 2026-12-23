"""Compose Stage 1 Rough Shape Compare Sheet 2 (SLx 1x & SLx 3x MicroPrisms)
with large tiles (640x520 px each): per part 2 real PA gallery photos beside their
matching-angle near-black studio renders, plus side ortho and lighter-grey opposite 3/4.
Usage: python3 blender/compose_sheet2_prisms_v43.py <render_dir> <out_png>
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

render_dir = sys.argv[1]
out_png = sys.argv[2]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
refs = os.path.join(root, 'previews', 'v43_wave2_rough', '_refs')
kb1 = os.path.getsize(os.path.join(root, 'assets', 'optics_slx1x.glb')) / 1024.0
kb3 = os.path.getsize(os.path.join(root, 'assets', 'optics_slx3x.glb')) / 1024.0

def load_font(size):
    for p in [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def load_font_reg(size):
    for p in [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def crop_photo(im, pad=0.04, thresh=242):
    im = im.convert('RGB')
    w, h = im.size
    px = im.load()
    xs, ys = [], []
    step = max(1, min(w, h) // 260)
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

def crop_render_rgba(im, pad=0.04):
    im = im.convert('RGBA')
    bbox = im.getbbox()
    if not bbox:
        return im
    w, h = im.size
    x0, y0, x1, y1 = bbox
    pw, ph = int((x1 - x0) * pad), int((y1 - y0) * pad)
    crop = im.crop((max(0, x0 - pw), max(0, y0 - ph), min(w, x1 + pw), min(h, y1 + ph)))
    bg = Image.new('RGB', crop.size, (248, 249, 250))
    bg.paste(crop, mask=crop.split()[3])
    return bg

TW, TH = 640, 520
GAP = 12
HDR_H = 52
ROW_HDR_H = 44
COLS = 6
ROWS = 2

W = GAP + COLS * (TW + GAP)
H = HDR_H + ROWS * (ROW_HDR_H + TH + GAP) + GAP

canvas = Image.new('RGB', (W, H), (235, 237, 240))
draw = ImageDraw.Draw(canvas)
f_col = load_font(22)
f_row = load_font(24)
f_sub = load_font_reg(18)

col_headers = [
    "Real Photo (Front-Left 3/4)",
    "Render (Matching Angle)",
    "Real Photo (Rear-Right 3/4)",
    "Render (Matching Angle)",
    "Render (Side Ortho)",
    "Render (Opp. 3/4 Grey Clay)",
]
for ci, ch in enumerate(col_headers):
    x = GAP + ci * (TW + GAP)
    draw.rectangle([x, 8, x + TW, HDR_H - 4], fill=(42, 46, 54))
    draw.text((x + 14, 16), ch, fill=(245, 247, 250), font=f_col)

rows_spec = [
    (
        f"Primary Arms SLx 1x MicroPrism — SKU 710034 (optics_slx1x.glb — 2.48 in L, Straight Spacer 1.535 in axis, {kb1:.1f} KB)",
        [
            ('photo',  os.path.join(refs, 'extra/slx1x_pa_03.jpg')),
            ('render', os.path.join(render_dir, 'optics_slx1x_pa03.png')),
            ('photo',  os.path.join(refs, 'extra/slx1x_pa_04.jpg')),
            ('render', os.path.join(render_dir, 'optics_slx1x_pa04.png')),
            ('render', os.path.join(render_dir, 'optics_slx1x_side_l.png')),
            ('render', os.path.join(render_dir, 'optics_slx1x_grey_34.png')),
        ],
    ),
    (
        f"Primary Arms SLx 3x MicroPrism — SKU 710036 (optics_slx3x.glb — 2.95 in L, Cantilever High Spacer 1.64 in axis, {kb3:.1f} KB)",
        [
            ('photo',  os.path.join(refs, 'extra/slx3x_pa_03.jpg')),
            ('render', os.path.join(render_dir, 'optics_slx3x_pa03.png')),
            ('photo',  os.path.join(refs, 'extra/slx3x_pa_04.jpg')),
            ('render', os.path.join(render_dir, 'optics_slx3x_pa04.png')),
            ('render', os.path.join(render_dir, 'optics_slx3x_k3.png')),
            ('render', os.path.join(render_dir, 'optics_slx3x_grey_34.png')),
        ],
    ),
]

for ri, (title, tiles) in enumerate(rows_spec):
    ry = HDR_H + ri * (ROW_HDR_H + TH + GAP)
    draw.rectangle([GAP, ry + 4, W - GAP, ry + ROW_HDR_H - 2], fill=(220, 224, 230))
    draw.text((GAP + 14, ry + 10), title, fill=(20, 24, 30), font=f_row)
    ty = ry + ROW_HDR_H
    for ci, (kind, path) in enumerate(tiles):
        tx = GAP + ci * (TW + GAP)
        bg_col = (255, 255, 255) if kind == 'photo' else (248, 249, 250)
        draw.rectangle([tx, ty, tx + TW, ty + TH], fill=bg_col, outline=(195, 200, 208), width=2)
        im = Image.open(path)
        cropped = crop_photo(im) if kind == 'photo' else crop_render_rgba(im)
        cropped.thumbnail((TW - 32, TH - 32), Image.Resampling.LANCZOS)
        px = tx + (TW - cropped.width) // 2
        py = ty + (TH - cropped.height) // 2
        canvas.paste(cropped, (px, py))

os.makedirs(os.path.dirname(out_png), exist_ok=True)
canvas.save(out_png)
print(f"Saved {out_png} ({W}x{H})")
