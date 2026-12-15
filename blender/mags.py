"""v19 AR-15 magazines in Blender, real inch frame = the app's mag() frame: +x front (muzzle), +y up, +z right,
x = 0 at the middle of the magwell section, feed-lip top at y = +0.36 (same seat as the old procedural mags).
One base traced from Magpul's left-side photo of the PMAG 30 AR/M4 Gen M3 (blender/pmag30_side.json, sized to the
published Length, max 7.5 in). The lower body is a fitted curve (front/rear edges are quadratics in y), so the 20/40/10
are the same body cut or extended along that curve to Magpul's published Length, max (5.6 / 9.7 / 3.6 in), with the
floorplate kept square to the body. Variants: p30 p30w (window) p20 p40 p10 lancer (L5AWM, 7.32 in, smoke body, steel lips).
Width 0.98 in (PMAG) / 1.02 in (Lancer spec) is not published for the PMAG -> approx. No logos or text."""
import sys, math, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1]
reset()
MATS = {}
def M(ob, name):
    rgb = {'polymer': (0.03, 0.03, 0.032), 'polyMatte': (0.05, 0.05, 0.055), 'smoke': (0.06, 0.06, 0.07), 'brass': (0.7, 0.5, 0.2),
           'steel': (0.5, 0.5, 0.52)}[name]
    if name not in MATS: MATS[name] = material(name, rgb, 0.0, 0.7)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=2, ang=35):
    clean(ob)
    if bev: bevel(ob, bev, segs, ang)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob

LEN = {'p30': 7.5, 'p30w': 7.5, 'p20': 5.6, 'p40': 9.7, 'p10': 3.6, 'lancer': 7.32}[VAR]
LANCER = VAR == 'lancer'
W = 1.02 if LANCER else 0.98
TOP, DX, YCUT = 0.36, 0.054, -2.55
T = [(x + DX, y) for x, y in json.load(open(__file__.rsplit('/', 1)[0] + '/pmag30_side.json'))['outer']]

def ext(poly, y):
    xs = []
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i - 1], poly[i]
        if (y0 - y) * (y1 - y) < 0: xs.append(x0 + (y - y0) / (y1 - y0) * (x1 - x0))
    return (min(xs), max(xs)) if xs else None
def clip(poly, a, b, c):
    """Keep the part of poly with a*x + b*y + c >= 0 (Sutherland-Hodgman, one half-plane)."""
    f = lambda p: a * p[0] + b * p[1] + c; o = []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]; fp, fq = f(p), f(q)
        if fq >= 0:
            if fp < 0: t = fp / (fp - fq); o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            o.append(q)
        elif fp >= 0: t = fp / (fp - fq); o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return o

# lower-body edges fitted on the traced 30 (y -3.0 .. -6.3, above the floorplate)
ys = np.arange(-3.0, -6.31, -0.05); FR = np.array([ext(T, y) for y in ys])
cR = np.polyfit(ys, FR[:, 0], 2); cF = np.polyfit(ys, FR[:, 1], 2)
# Lancer uses the same curve (its 2.84 in spec depth is not reproduced; see refs.md v19)
Ff = lambda y: float(np.polyval(cF, y)); Rf = lambda y: float(np.polyval(cR, y))
C = lambda y: (Ff(y) + Rf(y)) / 2
tilt = lambda y: math.atan((C(y - 0.05) - C(y + 0.05)) / 0.1)            # body axis lean (rad), front-down positive
# traced floorplate: below the line through its front-top (1.458, -6.31) and rear-top (-0.66, -6.82) (+DX)
P1, P2 = (1.458 + DX, -6.31), (-0.66 + DX, -6.82)
phi0 = math.atan2(P1[1] - P2[1], P1[0] - P2[0])
a, b = -(P1[1] - P2[1]), (P1[0] - P2[0]); c0 = -(a * P1[0] + b * P1[1])
FP0 = clip(T, -a, -b, -c0)                                                # floorplate (below the line)
A0 = ((P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2)

def place(ye):
    """Floorplate for a body whose axis ends at y = ye: rotate the traced plate so it stays square to the body."""
    short = ye > YCUT - 0.1
    ax = (0.0 if short else C(ye)) + (A0[0] - C(A0[1])); th = 0.0 if short else tilt(ye)
    d = th - tilt(A0[1]); cs, sn = math.cos(d), math.sin(d)
    return [(ax + (x - A0[0]) * cs - (y - A0[1]) * sn, ye + (x - A0[0]) * sn + (y - A0[1]) * cs) for x, y in FP0], (ax, ye), phi0 + d, short
ye_lo, ye_hi = -12.0, -1.0
for _ in range(60):
    ye = (ye_lo + ye_hi) / 2; fp = place(ye)[0]; L = TOP - min(p[1] for p in fp)
    if L > LEN: ye_lo = ye
    else: ye_hi = ye
FP, AX, PHI, SHORT = place(ye)
fa, fb = -math.sin(PHI), math.cos(PHI); fc = -(fa * AX[0] + fb * AX[1])     # floor line; body keeps fa*x+fb*y+fc >= 0

# body side outline: traced top section + fitted lower body, both clipped at the floor line
if SHORT:
    body = clip(clip(T, 0, 1, -(YCUT + 0.1)), fa, fb, fc + 0.02)
    lower = None
else:
    top = clip(T, 0, 1, -YCUT)
    yl = np.arange(YCUT + 0.08, ye - 1.5, -0.05)
    fr = [(Ff(y), y) for y in yl]; rr = [(Rf(y), y) for y in yl]
    lower = clip(fr + rr[::-1], fa, fb, fc + 0.02)
    body = None

# ---- body ----
if SHORT:
    ob = prism('body', body, -W / 2, W / 2)
else:
    ob = prism('top', top, -W / 2, W / 2); lo = prism('lower', lower, -W / 2, W / 2); boolean(ob, lo, 'UNION')
# feed-lip opening and follower (open top between the lips)
cut = box('lipcut', -1.0 + DX, 0.82 + DX, TOP - 0.22, TOP + 1, -0.31, 0.31); boolean(ob, cut)
# front finger grooves (two pairs) on the magwell section, both sides
if not LANCER:
    g = [box('g%d' % i, 0.8 + DX, 1.4 + DX, y, y + 0.045, s * (W / 2 - 0.035), s * (W / 2 + 0.2)) for i, (y, s) in
         enumerate([(yy, s) for yy in (-0.10, -0.22, -1.66, -1.78) for s in (1, -1)])]
    boolean(ob, join(g))
# mag catch slot, left side only (Magpul photo: 0.55 x 0.25 in, rear half of the magwell section)
boolean(ob, box('catch', -0.91 + DX, -0.36 + DX, -0.98, -0.73, -W / 2 - 0.2, -W / 2 + 0.22))
# side panels (recessed 0.035 in) on the lower body: 3 rows on the 30, scaled by what fits; dot-matrix panel at the bottom
def quad(y0, y1, u0, u1, r=0.07, yoff=lambda x: 0.0):
    pts = []
    for (y, u) in ((y0, u0), (y0, u1), (y1, u1), (y1, u0)):
        x = Ff(y) - u * (Ff(y) - Rf(y)); pts.append((x, y + yoff(x)))
    return rounded_poly(pts, r, 4)
floor_y = lambda x: -(fa * x + fc) / fb
panels, dots = [], []
if not SHORT and not LANCER:
    yc = floor_y(C(ye))                                                   # floor height at the body axis
    yr = YCUT - 0.11; rows = 0
    while yr - 0.96 > yc + 0.72 and rows < 6:
        for u0, u1 in ((0.03, 0.14), (0.18, 0.64), (0.68, 0.96)):
            panels.append(quad(yr, yr - 0.95, u0, u1)); 
        yr -= 1.01; rows += 1
    # dot-matrix panel: from the last row down to 0.1 in above the floor line
    yd0 = yr; yd1 = yc + 0.1
    tl = lambda x: math.tan(PHI) * (x - C(ye))
    if yd0 - yd1 > 0.35:
        panels.append(quad(yd0, yd1, 0.1, 0.9, 0.06, lambda x: 0.0))
    ROWS = rows
cutters = []
for k, pp in enumerate(panels):
    for s in (1, -1):
        cutters.append(prism('pn%d%d' % (k, s), pp, W / 2 - 0.05, W / 2 + 0.2) if s > 0 else prism("pn%d%d" % (k, s), pp, -W / 2 - 0.2, -W / 2 + 0.05))
if VAR == 'p30w':   # window slot between the centre and rear columns, through rows 1-3 (Magpul window photo)
    wq = quad(YCUT - 0.13, YCUT - 0.11 - 3 * 1.01 + 0.06, 0.62, 0.73, 0.068)
if VAR == 'p30w':   # v28: round count holes beside the window (one every 5 rounds), recessed 0.05 on both sides
    for k in range(6):
        yy = YCUT - 0.35 - k * 0.5; xx = Ff(yy) - 0.52 * (Ff(yy) - Rf(yy))
        cutters.append(cyl('ch%d' % k, (xx, yy, W / 2 + 0.05), 'z', 0.03, 0.2, 12)); cutters.append(cyl('cj%d' % k, (xx, yy, -W / 2 - 0.05), 'z', 0.03, 0.2, 12))
if cutters: boolean(ob, join(cutters))
if VAR == 'p30w':
    boolean(ob, prism('wn', wq, W / 2 - 0.1, W / 2 + 0.2)); boolean(ob, prism('wn2', wq, -W / 2 - 0.2, -W / 2 + 0.1))
P(ob, 'smoke' if LANCER else 'polymer', 0.035, 2, 35)
# v28 dots: dense grid of small round raised dots (0.07 in pitch, r 0.022) on the recessed dot panel, both sides
if panels and not LANCER and yd0 - yd1 > 0.35:
    bxs = []
    ny = max(2, int((yd0 - yd1 - 0.2) / 0.07)); nu = 17
    for i in range(nu):
        u = 0.14 + 0.72 * i / (nu - 1)
        for j in range(ny):
            y = yd0 - 0.1 - j * 0.07 - (0.035 if i % 2 else 0.0)
            if y < yd1 + 0.06: continue
            x = Ff(y) - u * (Ff(y) - Rf(y))
            for s_ in (1, -1):
                z0, z1 = (W / 2 - 0.06, W / 2 - 0.02) if s_ > 0 else (-W / 2 + 0.02, -W / 2 + 0.06)
                bxs.append(cyl('d', (x, y, (z0 + z1) / 2), 'z', 0.022, z1 - z0, 8))
    P(join(bxs), 'polymer')
# v28 edge grip ribs: small raised bars across the front and rear edges of the lower body
if not SHORT and not LANCER:
    rb = []
    y = YCUT - 0.35
    while y > (yd0 if panels else yc) - 0.05:
        rb.append(cyl('rf', (Ff(y) - 0.004, y, 0), 'z', 0.034, W - 0.22, 8)); rb.append(cyl('rr', (Rf(y) + 0.004, y, 0), 'z', 0.034, W - 0.22, 8)); y -= 0.15
    if rb: P(join(rb), 'polymer')
    # stronger ridge band where the magwell section meets the lower body, with a small tab each end
    band = clip(clip(lower, 0, 1, -(YCUT - 0.13)), 0, -1, YCUT + 0.02); bcx = sum(p[0] for p in band) / len(band)
    band = [(bcx + (x - bcx) * 1.03 + (0.025 if x > bcx else -0.025), y) for x, y in band]
    P(prism('ridge', band, -W / 2 - 0.035, W / 2 + 0.035), 'polymer', 0.025, 2, 35)
    P(box('lugF', Ff(YCUT - 0.03) - 0.02, Ff(YCUT - 0.03) + 0.07, YCUT - 0.2, YCUT + 0.02, -W / 2 + 0.2, W / 2 - 0.2), 'polymer', 0.02)
    P(box('lugR', Rf(YCUT - 0.03) - 0.07, Rf(YCUT - 0.03) + 0.02, YCUT - 0.2, YCUT + 0.02, -W / 2 + 0.2, W / 2 - 0.2), 'polymer', 0.02)
if VAR == 'p30w':
    P(prism('wbrass', wq, -W / 2 + 0.09, W / 2 - 0.09), 'brass')   # clear window: the cartridges show through
    ticks = []
    y0w, y1w = YCUT - 0.25, YCUT - 3.0
    for i in range(10):
        y = y0w + (y1w - y0w) * i / 9; xa = Ff(y) - 0.62 * (Ff(y) - Rf(y)); xb = Ff(y) - 0.73 * (Ff(y) - Rf(y))
        ticks.append(box('t', xb, xa, y - 0.015, y + 0.015, -W / 2 + 0.075, W / 2 - 0.075))
    P(join(ticks), 'polymer')
# follower between the lips (grey) and the lips themselves
fol = box('fol', -0.95 + DX, 0.75 + DX, TOP - 0.3, TOP - 0.12, -0.3, 0.3)
P(fol, 'polyMatte', 0.02)
if LANCER:   # opaque black upper band with steel feed lips (Lancer photo), stacked rounds seen through the smoke body
    band = clip(T, 0, 1, -(TOP - 0.95)); bc = (max(p[0] for p in band) + min(p[0] for p in band)) / 2
    band = [(bc + (x - bc) * 1.006, y) for x, y in band]
    bd = prism('band', band, -W / 2 - 0.004, W / 2 + 0.004); boolean(bd, box('lc', -1.0 + DX, 0.82 + DX, TOP - 0.22, TOP + 1, -0.31, 0.31))
    P(bd, 'polymer', 0.02)
    P(box('lips', -0.98 + DX, 0.8 + DX, TOP - 0.2, TOP - 0.01, -0.33, 0.33), 'steel')
    rd = []; y = TOP - 0.42; k = 0
    while y > floor_y(C(ye)) + 0.3:
        th = 0.0 if y > YCUT else tilt(y); cx = (Ff(y) + Rf(y)) / 2 if y < YCUT else DX
        rd.append(cyl('r', (cx - 0.05, y, 0.17 if k % 2 else -0.17), (math.cos(th), math.sin(th), 0), 0.188, 2.05, 16)); y -= 0.2; k += 1
    P(join(rd), 'brass')
# floorplate (wider than the body, flared), polymer
fpo = prism('floor', FP, -W / 2 - 0.06, W / 2 + 0.06)
P(fpo, 'polymer', 0.04, 2, 35)
print('BMG', VAR, 'ye', round(ye, 3), 'len', round(TOP - min(p[1] for p in FP), 3), 'tilt', round(math.degrees(tilt(ye)), 1),
      'xmin', round(min(min(p[0] for p in FP), min(p[0] for p in (lower or body))), 3), 'xmax', round(max(max(p[0] for p in FP), max(p[0] for p in (lower or body))), 3))
print('TRIS', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
if len(argv) > 2:   # v27 mockup sheet: orthographic renders, light grey so the panel recesses read
    REN = argv[2]
    for o in parts:
        m = o.data.materials[0]; m.diffuse_color = (0.55, 0.55, 0.57, 1) if m.name != 'smoke' else (0.55, 0.55, 0.57, 1)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sc.display.shading.object_outline_color = (0.2, 0.2, 0.2); sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 1.5; sh.cavity_valley_factor = 1.5
    sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
    for o in parts: o.color = (0.6, 0.6, 0.62, 1)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    from mathutils import Vector
    ys = [v.co.z for o in parts for v in o.data.vertices]; yc = (min(ys) + max(ys)) / 2
    def shot(n, az, el):
        a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)))
        cam.location = V(0, yc, 0) + V(*d) * 30; cam.rotation_euler = (V(0, yc, 0) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = 8.6; cam.data.clip_end = 100; sc.render.resolution_x = 620; sc.render.resolution_y = 900
        sc.render.filepath = REN + '/' + VAR + '_' + n + '.png'; bpy.ops.render.render(write_still=True)
    shot('left', -90, 0); print('CAM', tuple(round(c,2) for c in cam.location), tuple(round(math.degrees(c),1) for c in cam.rotation_euler)); shot('right', 90, 0); shot('q', -50, 18)
