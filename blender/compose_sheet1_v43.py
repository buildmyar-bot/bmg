"""Compose per-part check strips and full sheet1_magnifiers_dots.png using system python3 + PIL."""
import sys, os
from PIL import Image, ImageDraw, ImageChops, ImageFont

OUT_DIR, REFS_DIR = sys.argv[1], sys.argv[2]
TARGETS = set(sys.argv[3:]) if len(sys.argv) > 3 else None

SPECS = [
    ('optics_g33', 'EOTech G33 3x Magnifier (optics_g33.glb — 4.00" L, 1.69" axis, STS mount)', 'g33_1.webp'),
    ('optics_g45', 'EOTech G45 5x Magnifier (optics_g45.glb — 3.90" L, 1.69" axis, STS mount)', 'g45_1.webp'),
    ('optics_aems', 'Holosun AEMS (optics_aems.glb — 2.20" L, 1.63" axis, lower-1/3 mount)', 'aems_d1.jpg'),
    ('optics_romeo4t', 'Sig Sauer ROMEO4T-Pro (optics_romeo4t.glb — 2.66" L, 1.41" axis, 1/2" hex mount, no spacer)', 'romeo4t_eo1.jpg'),
]

try:
    FONT_HDR = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    FONT_SUB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception:
    FONT_HDR = ImageFont.load_default()
    FONT_SUB = ImageFont.load_default()

def crop_photo_close(img, pad_frac=0.06):
    if img.mode in ('RGBA', 'LA') or ('transparency' in img.info):
        rgba = img.convert('RGBA')
        bg_c = Image.new('RGBA', rgba.size, (246, 247, 249, 255))
        rgb = Image.alpha_composite(bg_c, rgba).convert('RGB')
    else:
        rgb = img.convert('RGB')
    w, h = rgb.size
    corners = [rgb.getpixel((2, 2)), rgb.getpixel((w-3, 2)), rgb.getpixel((2, h-3)), rgb.getpixel((w-3, h-3))]
    bg_col = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    bg = Image.new('RGB', rgb.size, bg_col)
    diff = ImageChops.difference(rgb, bg).convert('L')
    mask = diff.point(lambda p: 255 if p > 18 else 0)
    bbox = mask.getbbox()
    if not bbox:
        return rgb
    x0, y0, x1, y1 = bbox
    pw = int((x1 - x0) * pad_frac)
    ph = int((y1 - y0) * pad_frac)
    return rgb.crop((max(0, x0 - pw), max(0, y0 - ph), min(w, x1 + pw), min(h, y1 + ph)))

def fit_cell(im, cw, ch, bg=(242, 244, 247)):
    im = im.convert('RGB')
    s = min((cw - 14) / im.width, (ch - 14) / im.height)
    nw, nh = max(1, int(im.width * s)), max(1, int(im.height * s))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new('RGB', (cw, ch), bg)
    canvas.paste(im, ((cw - nw) // 2, (ch - nh) // 2))
    return canvas

cols = ['Real Reference Photo', 'Render (Matching Angle)', 'Render (Side Ortho)', 'Render (Opposite 3/4)', 'Render (Rear 3/4)']
cw, ch = 460, 380
hdr_h, sub_h = 38, 32

done = []
for key, label, photo_fn in SPECS:
    if TARGETS is not None and key not in TARGETS:
        continue
    vpaths = {k: os.path.join(OUT_DIR, f'{key}_{k}.png') for k in ['match', 'side', 'opp34', 'rear34']}
    if not all(os.path.exists(p) for p in vpaths.values()):
        continue
    W = cw * 5
    H = hdr_h + sub_h + ch
    row = Image.new('RGB', (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(row)
    draw.rectangle([0, 0, W, hdr_h], fill=(24, 28, 36))
    for i, c in enumerate(cols):
        draw.text((i * cw + 12, 9), c, fill=(242, 245, 248), font=FONT_HDR)
    draw.rectangle([0, hdr_h, W, hdr_h + sub_h], fill=(228, 232, 238))
    draw.text((12, hdr_h + 7), label, fill=(20, 24, 30), font=FONT_SUB)
    p_im = crop_photo_close(Image.open(os.path.join(REFS_DIR, photo_fn)), pad_frac=0.06)
    row.paste(fit_cell(p_im, cw, ch, bg=(246, 247, 249)), (0, hdr_h + sub_h))
    for i, k in enumerate(['match', 'side', 'opp34', 'rear34'], start=1):
        row.paste(fit_cell(Image.open(vpaths[k]), cw, ch, bg=(232, 235, 240)), (i * cw, hdr_h + sub_h))
        draw.line([(i * cw, hdr_h + sub_h), (i * cw, H)], fill=(205, 210, 218), width=2)
    fp = os.path.join(OUT_DIR, f'check_{key}.png')
    row.save(fp)
    print(f'Saved {fp}')
    done.append((label, os.path.join(REFS_DIR, photo_fn), vpaths))

if len(done) == 4 and TARGETS is None:
    W = cw * 5
    H = hdr_h + len(done) * (sub_h + ch)
    full = Image.new('RGB', (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(full)
    draw.rectangle([0, 0, W, hdr_h], fill=(24, 28, 36))
    for i, c in enumerate(cols):
        draw.text((i * cw + 12, 9), c, fill=(242, 245, 248), font=FONT_HDR)
    y = hdr_h
    for label, ppath, vpaths in done:
        draw.rectangle([0, y, W, y + sub_h], fill=(228, 232, 238))
        draw.text((12, y + 7), label, fill=(20, 24, 30), font=FONT_SUB)
        y += sub_h
        p_im = crop_photo_close(Image.open(ppath), pad_frac=0.06)
        full.paste(fit_cell(p_im, cw, ch, bg=(246, 247, 249)), (0, y))
        for i, k in enumerate(['match', 'side', 'opp34', 'rear34'], start=1):
            full.paste(fit_cell(Image.open(vpaths[k]), cw, ch, bg=(232, 235, 240)), (i * cw, y))
            draw.line([(i * cw, y), (i * cw, y + ch)], fill=(205, 210, 218), width=2)
        y += ch
    out_sheet = os.path.join(OUT_DIR, 'sheet1_magnifiers_dots.png')
    full.save(out_sheet)
    print(f'SAVED FULL SHEET: {out_sheet}')
