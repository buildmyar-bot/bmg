"""Compose Stage 1 pass-2 sheets for the 5 scopes/prisms. Photos are tracing refs only (uncommitted)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
WT = "/workspace/bmg-scratch/wt_wave2_scopes"
REFS = f"{WT}/previews/v43_wave2_rough/_refs"
OUT = f"{WT}/previews/v43_wave2_rough"
R = "/tmp/sc2"
def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()

def flat(p):
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    return bg.convert("RGB")

def crop_obj(im, pad=14):
    a = np.array(im).astype(int)
    corners = np.concatenate([a[:6, :6].reshape(-1, 3), a[:6, -6:].reshape(-1, 3), a[-6:, :6].reshape(-1, 3), a[-6:, -6:].reshape(-1, 3)])
    bgc = np.median(corners, axis=0)
    m = np.abs(a - bgc).sum(axis=2) > 60
    ys, xs = np.where(m)
    return im.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(im.width, xs.max() + pad), min(im.height, ys.max() + pad)))

def sheet(title, cols, rows, out, cw=640, ch=500):
    hdr, colh, lab = 64, 42, 36
    W = cw * len(cols); H = hdr + colh + ch * len(rows)
    S = Image.new("RGB", (W, H), (242, 243, 246)); d = ImageDraw.Draw(S)
    d.rectangle([0, 0, W, hdr], fill=(28, 32, 38)); d.text((22, 16), title, fill=(245, 246, 248), font=font(28))
    d.rectangle([0, hdr, W, hdr + colh], fill=(48, 53, 62))
    for ci, c in enumerate(cols): d.text((ci * cw + 18, hdr + 10), c, fill=(230, 232, 236), font=font(20))
    for ri, (label, paths) in enumerate(rows):
        y0 = hdr + colh + ri * ch
        d.rectangle([0, y0, W, y0 + lab], fill=(224, 227, 232)); d.text((18, y0 + 7), label, fill=(22, 25, 30), font=font(20))
        for ci, p in enumerate(paths):
            cx, cy, hh = ci * cw, y0 + lab, ch - lab
            d.rectangle([cx + 4, cy + 4, cx + cw - 4, cy + hh - 4], fill=(255, 255, 255), outline=(205, 208, 214))
            im = crop_obj(flat(p))
            im.thumbnail((cw - 24, hh - 24), Image.LANCZOS)
            S.paste(im, (cx + (cw - im.width) // 2, cy + (hh - im.height) // 2))
    S.save(os.path.join(OUT, out)); print("SAVED", out, S.size)

sheet("Wave 2 Stage 1 - second shape pass: MicroPrisms (v43)",
      ["Real Reference Photo", "3D Render (Matching Angle)", "3D Side Ortho", "3D Opposite 3/4"],
      [("Primary Arms SLx 1x MicroPrism (optics_slx1x - 2.48 in L, tall straight riser)",
        [f"{REFS}/slx1x_k1.webp", f"{R}/s_slx1x_match.png", f"{R}/s_slx1x_sideL.png", f"{R}/s_slx1x_opp.png"]),
       ("Primary Arms SLx 3x MicroPrism (optics_slx3x - 2.95 in L, cantilever riser)",
        [f"{REFS}/slx3x_k3.webp", f"{R}/s_slx3x_match.png", f"{R}/s_slx3x_sideR.png", f"{R}/s_slx3x_opp.png"])],
      "sheet2_prisms.png", cw=720, ch=560)

cols = ["Real Reference Photo", "3D Render (Matching Angle)", "3D Side Ortho", "3D Opposite 3/4", "Turret Close-up"]
rows = []
for label, ref, k, side in [
    ("Trijicon Credo 1-6x24, CR624-C-2900015 (optics_credo16 - 10.9 in L, 30mm tube, bare)", f"{REFS}/credo16_1.jpg", "credo", "sideL"),
    ("Nightforce NX8 1-8x24 F1, C654 capped (optics_nx8 - 8.7 in L, 30mm tube, bare)", f"{REFS}/nx8_1.png", "nx8", "sideR"),
    ("Nightforce ATACR 1-8x24 F1, C653 (optics_atacr18 - 10.1 in L, 34mm tube, bare)", f"{REFS}/atacr18_1.png", "atacr", "sideR")]:
    rows.append((label, [ref, f"{R}/s_{k}_match.png", f"{R}/s_{k}_{side}.png", f"{R}/s_{k}_opp.png", f"{R}/s_{k}_tur.png"]))
sheet("Wave 2 Stage 1 - second shape pass: LPVOs (v43)", cols, rows, "sheet3_lpvos.png", cw=600, ch=470)
