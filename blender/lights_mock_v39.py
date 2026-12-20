"""v39 ROUGH mockups: weapon lights (SureFire M640DFT-PRO, M600DF, M300C, Streamlight HL-X, Cloud Defensive REIN 2.0, Modlite OKW-18650).
Not wired into the app. Silhouette + major sub-shapes only: lathe body from the v20 traced profiles (blender/lights/, SureFire/Streamlight/
Cloud/Modlite photos), smooth grip bands instead of knurl, major grooves/steps, recessed lens + reflector, tail button, and the mounts
that ship with each light as plain blocks (Scout Pro saddle + clamp, ring mounts, HL-X integral clamp, REIN kit clamp, OKW Scout lugs).
Fine knurl, scallops, small screws, text: detail pass. No logos or text.
Frame = lights.py: x = 0 at the tail end, x = L at the bezel front, y = 0 on the light axis. Mounts hang below (-y); the M640 thumb screw is on +z.
Usage: blender -b --python blender/lights_mock_v39.py -- <out.glb> <m640|m600df|m300c|hlx|rein2|okw>"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'm640'
reset()
COL = {'body': (0.055, 0.055, 0.06), 'grip': (0.045, 0.045, 0.05), 'mount': (0.07, 0.07, 0.075), 'glass': (0.55, 0.6, 0.66),
       'reflector': (0.78, 0.78, 0.8), 'rubber': (0.025, 0.025, 0.025), 'steel': (0.35, 0.35, 0.36)}
MATS = {}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.6 if name in ('reflector', 'steel') else 0.3, 0.45)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat='body'):
    clean(ob); finish_normals(ob); M(ob, mat); parts.append(ob); return ob

def smooth_prof(prof, keep=()):
    return prof

def lathe(prof, segs=96):
    return lathe_x('lathe', prof, segs)

def rb(name, x0, x1, y0, y1, z0, z1, bev=0.03, seg=3):
    ob = box(name, x0, x1, y0, y1, z0, z1); clean(ob)
    if bev: bevel(ob, bev, seg, 30)
    return ob

def lens_set(L, gx, gr, tir=True):
    """Recessed reflector + lens inside the bezel front (gx = reflector plane)."""
    P(lathe_x('refl', [(gx + 0.005, 0.1), (gx + 0.005, gr - 0.01), (gx + 0.02, gr - 0.01), (gx + 0.02, 0.1)], 64), 'reflector')
    P(cyl('lens', (gx + 0.03, 0, 0), 'x', gr - 0.01, 0.02, 64), 'glass')

def grip_band(x0, x1, r):
    P(lathe_x('grip', [(x0, 0.0), (x0, r), (x0 + 0.02, r + 0.012), (x1 - 0.02, r + 0.012), (x1, r), (x1, 0.0)], 64), 'grip')

def ring_mount(xa, xb, r_body, drop, z_off=0.0, thumb=False):
    """Ring-style light mount: collar band(s) round the body + block below with a rail slot, plain. drop = how far below the axis."""
    rc = r_body + 0.07
    band = lathe_x('ring', [(xa, r_body - 0.02), (xa, rc), (xb, rc), (xb, r_body - 0.02)], 64)
    P(band, 'mount')
    P(rb('blk', xa - 0.05, xb + 0.05, -drop, -rc + 0.05, -0.42 + z_off, 0.42 + z_off, 0.04), 'mount')
    if thumb:
        P(cyl('knob', ((xa + xb) / 2, -drop + 0.2, 0.42 + z_off + 0.08), 'z', 0.17, 0.16, 32), 'mount')

# ---------------- SureFire Scout family ----------------
TAIL = [(0.06, 0.0), (0.06, 0.30), (0.0, 0.31), (0.0, 0.44), (0.03, 0.476), (0.53, 0.476), (0.55, 0.455), (0.62, 0.40), (0.67, 0.355),
        (1.06, 0.355), (1.06, 0.45)]
def scout(L, head):
    if head == 'turbo':
        hx = 3.56
        H = [(hx, 0.45), (hx + 0.04, 0.55), (4.37, 0.55), (4.37, 0.51), (4.42, 0.51), (4.42, 0.56), (4.91, 0.629), (L - 0.03, 0.629),
             (L, 0.60), (L, 0.56), (L - 0.22, 0.56), (L - 0.22, 0.0)]
    else:
        hx = L - 2.0 if L > 5 else L - 1.9
        H = [(hx, 0.45), (hx + 0.04, 0.55), (hx + 0.46, 0.55), (hx + 0.46, 0.50), (hx + 0.50, 0.50), (hx + 0.50, 0.565),
             (hx + 0.98, 0.565), (hx + 0.98, 0.52), (hx + 1.02, 0.52), (hx + 1.02, 0.5625), (L - 0.03, 0.5625), (L, 0.54), (L, 0.49),
             (L - 0.2, 0.49), (L - 0.2, 0.0)]
    B = [(1.06, 0.45), (1.38, 0.45), (1.38, 0.41), (1.42, 0.41), (1.42, 0.425), (hx - 0.55, 0.425), (hx - 0.55, 0.40), (hx - 0.51, 0.40),
         (hx - 0.51, 0.45), (hx, 0.45)]
    if hx - 1.06 < 1.4: B = [(1.06, 0.45), (1.38, 0.45), (1.38, 0.41), (1.42, 0.41), (1.42, 0.45), (hx, 0.45)]
    P(lathe(TAIL + B + H))
    grip_band(0.68, 1.05, 0.36)
    P(cyl('btn', (0.065, 0, 0), 'x', 0.27, 0.05, 48), 'rubber')
    lens_set(L, L - (0.22 if head == 'turbo' else 0.2), 0.56 if head == 'turbo' else 0.49)
    return hx

def scout_pro_mount():
    """M640DFT-PRO: Scout Light Pro saddle (two bands joined by side rails under the rear body) + low-profile clamp with thumb screw.
    Positions traced from SureFire's M640DFT-PRO left profile (mount drop approx)."""
    for x0, x1 in ((1.40, 1.78), (2.42, 2.80)):
        P(lathe_x('band', [(x0, 0.43), (x0, 0.52), (x1, 0.52), (x1, 0.43)], 64), 'body')
    P(rb('saddle', 1.42, 2.78, -0.66, -0.40, -0.50, 0.50, 0.04), 'body')
    P(rb('clamp', 1.62, 2.60, -0.98, -0.62, -0.46, 0.62, 0.04), 'mount')
    P(cyl('tscrew', (2.11, -0.80, 0.70), 'z', 0.15, 0.18, 32), 'mount')
    P(rb('jaw', 1.62, 2.60, -0.98, -0.80, -0.62, -0.46, 0.03), 'mount')

def m75_mount(xc):
    """M75-style ring mount that ships on the M600DF / M300C: ring around the body, clamp block under it (approx size)."""
    P(lathe_x('ring', [(xc - 0.42, 0.43), (xc - 0.42, 0.53), (xc + 0.42, 0.53), (xc + 0.42, 0.43)], 64), 'mount')
    P(rb('blk', xc - 0.62, xc + 0.62, -0.98, -0.45, -0.40, 0.55, 0.04), 'mount')
    P(rb('jaw', xc - 0.62, xc + 0.62, -0.98, -0.80, -0.55, -0.40, 0.03), 'mount')
    for dx in (-0.42, 0.42):
        P(cyl('scr', (xc + dx, -0.72, 0.58), 'z', 0.09, 0.06, 24), 'steel')

# ---------------- Streamlight HL-X ----------------
def hlx():
    L = 5.43
    prof = [(0.0, 0.0), (0.0, 0.33), (0.10, 0.475), (0.12, 0.47), (1.22, 0.47), (1.22, 0.5), (1.31, 0.5), (1.56, 0.445), (1.93, 0.445),
            (1.93, 0.36), (1.98, 0.36), (1.98, 0.47), (3.33, 0.47), (3.37, 0.50), (3.70, 0.55), (4.04, 0.648), (4.37, 0.71)]
    for g in (4.43, 4.56, 4.69, 4.82):
        prof += [(g, 0.71), (g, 0.65), (g + 0.05, 0.65), (g + 0.05, 0.71)]
    prof += [(L - 0.03, 0.70), (L, 0.67), (L, 0.62), (L - 0.12, 0.62), (L - 0.12, 0.0)]
    body = lathe(prof)
    for z in (-1, 1):   # side flats on the body tube
        boolean(body, box('fl', 2.1, 3.25, -0.6, 0.6, min(z * 0.43, z * 0.8), max(z * 0.43, z * 0.8)))
    P(body)
    grip_band(0.14, 1.20, 0.49)
    lens_set(L, L - 0.12, 0.61)
    # integral Picatinny clamp under the flat body section + thumb wheel on top (sizes from the HL-X 3/4 photo, approx)
    P(rb('clamp', 1.90, 3.16, -0.86, -0.40, -0.44, 0.44, 0.04), 'mount')
    P(rb('jaw', 1.90, 3.16, -0.86, -0.68, -0.58, -0.44, 0.03), 'mount')
    P(cyl('wheel', (2.52, 0.62, 0.0), 'y', 0.24, 0.30, 40), 'mount')
    P(cyl('stem', (2.52, 0.46, 0.0), 'y', 0.12, 0.12, 24), 'mount')

# ---------------- Cloud Defensive REIN 2.0 ----------------
def rein():
    L = 5.96
    prof = [(0.06, 0.0), (0.06, 0.32), (0.0, 0.34), (0.0, 0.44), (0.05, 0.48), (0.48, 0.48), (0.48, 0.49), (0.98, 0.49), (0.98, 0.48),
            (1.42, 0.48), (1.45, 0.43), (1.79, 0.43), (1.79, 0.455), (2.67, 0.455), (2.67, 0.43), (3.66, 0.43), (3.92, 0.57), (4.36, 0.57),
            (4.36, 0.53), (4.40, 0.53), (4.40, 0.58), (4.62, 0.58), (4.62, 0.57), (4.98, 0.57), (4.98, 0.54), (5.03, 0.54), (5.03, 0.6),
            (L - 0.03, 0.6), (L, 0.58), (L, 0.52), (L - 0.16, 0.52), (L - 0.16, 0.0)]
    body = lathe(prof)
    # octagonal flat band on the body: major silhouette of the REIN body
    big = cyl('big', (2.23, 0, 0), 'x', 0.9, 0.84, 48)
    sec = [(0.43 / math.cos(math.pi / 8) * math.cos(2 * math.pi * (i + 0.5) / 8), 0.43 / math.cos(math.pi / 8) * math.sin(2 * math.pi * (i + 0.5) / 8)) for i in range(8)]
    boolean(big, xprism('oct', sec, 1.80, 2.66)); boolean(body, big)
    P(body)
    for x0, x1 in ((0.06, 0.47), (0.99, 1.41), (4.63, 4.97)):
        grip_band(x0, x1, 0.5 if x1 < 2 else 0.59)
    P(cyl('btn', (0.065, 0, 0), 'x', 0.27, 0.05, 48), 'rubber')
    lens_set(L, L - 0.16, 0.51)

def rein_mount():
    """REIN 2.0 kit Picatinny mount: ring around the octagonal body band + clamp below (approx size, from kit photos)."""
    P(lathe_x('ring', [(1.85, 0.44), (1.85, 0.56), (2.62, 0.56), (2.62, 0.44)], 8), 'mount')
    P(rb('blk', 1.80, 2.68, -1.00, -0.48, -0.42, 0.56, 0.04), 'mount')
    P(rb('jaw', 1.80, 2.68, -1.00, -0.82, -0.56, -0.42, 0.03), 'mount')
    P(cyl('scr', (2.24, -0.74, 0.60), 'z', 0.14, 0.1, 32), 'mount')

# ---------------- Modlite OKW ----------------
def okw():
    L = 5.62
    prof = [(0.05, 0.0), (0.05, 0.30), (0.0, 0.32), (0.0, 0.42), (0.06, 0.494), (0.52, 0.494), (0.64, 0.41)]
    for g in (0.70, 0.83, 0.96):
        prof += [(g, 0.43), (g + 0.07, 0.43), (g + 0.07, 0.38), (g + 0.11, 0.38)]
    prof += [(1.10, 0.43), (1.20, 0.43), (1.24, 0.40), (1.26, 0.43), (3.58, 0.43), (3.60, 0.46), (3.78, 0.47), (4.07, 0.594), (L - 0.04, 0.594),
             (L, 0.56), (L, 0.50), (L - 0.14, 0.50), (L - 0.14, 0.0)]
    body = lathe(prof)
    for i in range(6):
        a = 2 * math.pi * i / 6
        for f in (box('fl', 4.33, 5.17, -0.08, 0.08, 0.534, 0.8), cyl('e1', (4.33, 0, 0.667), 'z', 0.08, 0.27, 20), cyl('e2', (5.17, 0, 0.667), 'z', 0.08, 0.27, 20)):
            f.rotation_euler = (a, 0, 0); apply_all(f); boolean(body, f)
    P(body)
    for x0, x1 in ((1.24, 1.58), (2.19, 2.52)):   # Scout lugs: octagonal band + rail tab
        sec = [(0.47 / math.cos(math.pi / 8) * math.cos(math.pi / 8 + 2 * math.pi * i / 8), 0.47 / math.cos(math.pi / 8) * math.sin(math.pi / 8 + 2 * math.pi * i / 8)) for i in range(8)]
        lug = lathe_x('lug', [(x0, 0.0), (x0, 0.52), (x1, 0.52), (x1, 0.0)], 8)
        lug.rotation_euler = (math.pi / 8, 0, 0); apply_all(lug)
        boolean(lug, box('cut', x0 - 0.01, x1 + 0.01, -1, 1, -1, 1), 'INTERSECT')
        tab = rb('tab', x0 + 0.02, x1 - 0.02, -0.3, 0.3, -0.62, -0.3, 0.02)
        P(join([lug, tab]))
    P(cyl('btn', (0.055, 0, 0), 'x', 0.27, 0.05, 48), 'rubber')
    lens_set(L, L - 0.14, 0.49)

if VAR == 'm640': scout(5.9, 'turbo'); scout_pro_mount()
elif VAR == 'm600df': scout(5.56, 'df'); m75_mount(2.35)
elif VAR == 'm300c': scout(4.1, 'df'); m75_mount(1.75)
elif VAR == 'hlx': hlx()
elif VAR == 'rein2': rein(); rein_mount()
elif VAR == 'okw': okw()
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.z for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f y %.3f..%.3f' % (min(xs), max(xs), min(ys), max(ys)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
