"""v41 DETAIL PASS (approved v41 rough shapes + Rugged M2 shortened to 1.3 in): muzzle devices (16 catalog parts, 15 GLBs).
Wired into the app as assets/muzzles_<variant>.glb (Aero A2 and BCM A2 share muzzles_a2.glb).
Frame = app frame for muzzle devices: x = 0 at the barrel thread shoulder, +x toward the muzzle, +y up, +z right.
Length L = overall length incl. the part that covers the ~0.6 in of barrel threads.
No logos or text.
Usage: blender -b --python blender/muzzles_detail_v41.py -- <out.glb> <variant>
variants: warcomp556 warcomp762 sf3p bcm0 bcm2 bcm4 a2 ddfs keymo m2 r3 huxfh huxmb asr kac"""
import sys, math, bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
VAR = argv[1]
reset()

# Material names match src/models.js glbPart remapping ({body: fin, pin: 'phosphate'})
FIN = {
    'body': ((0.032, 0.034, 0.038), 0.55, 0.40),
    'pin':  ((0.055, 0.057, 0.060), 0.35, 0.65),
}
MATS = {}
parts = []

def M(ob, name):
    if name not in MATS:
        c, m, r = FIN[name]
        MATS[name] = material(name, c, m, r)
    ob.data.materials.append(MATS[name])
    return ob

def P(ob, mat='body'):
    clean(ob)
    finish_normals(ob)
    M(ob, mat)
    parts.append(ob)
    return ob

def rot_x(ob, a):
    ob.rotation_euler = (a, 0, 0)
    apply_all(ob)
    return ob

def tube(prof, bore, L, sock=0.55, rb=0.25, mat='body', segs=72):
    """Closed hollow lathe from rear face x=0 to front x=L: rear thread socket to x=sock, bore from sock..L."""
    # Rear bevel into thread socket, front bevel into bore
    p = [(0.0, rb + 0.015), (0.015, rb)] + prof + [(L, bore + 0.02), (L - 0.02, bore), (sock, bore), (sock, rb)]
    # Fix order: prof goes from x=0 to x=L on outside, then return inside from L to 0
    outer = [(0.0, rb)] + prof + [(L, bore + 0.02), (L - 0.02, bore), (sock, bore), (sock, rb)]
    return P(lathe_x('body', outer, segs), mat)

def hexr(ob, x0, x1, rf, rot=0.0, n=6):
    big = cyl('big', ((x0 + x1) / 2, 0, 0), 'x', 1.5, x1 - x0, 48)
    k = rf / math.cos(math.pi / n)
    poly = [(k * math.cos(rot + 2 * math.pi * (i + 0.5) / n), k * math.sin(rot + 2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    boolean(big, xprism('p', poly, x0 - 0.01, x1 + 0.01), keep=False)
    boolean(ob, big)

def flats(ob, x0, x1, rf, angles):
    """Wrench flats at given angles (rad, 0 = +y top), across-flats radius rf."""
    for a in angles:
        c = rot_x(box('f', x0, x1, rf, rf + 1.0, -1.0, 1.0), a)
        boolean(ob, c)

def groove(ob, x, R, w=0.025, d=0.025, segs=72):
    """Circumferential relief/seal groove at x on radius R."""
    g = lathe_x('gr', [(x, R + 0.02), (x + w, R + 0.02), (x + w - 0.004, R - d), (x + 0.004, R - d)], segs)
    boolean(ob, g)

def oblong(name, x0, x1, w, axis_r0, axis_r1, a, segs=10):
    """Rounded-end slot cutter: capsule along x from x0..x1, width w, radial axis_r0..axis_r1, rotated by a about x."""
    r = w / 2
    b = box(name, x0 + r, x1 - r, axis_r0, axis_r1, -r, r) if x1 - r > x0 + r else None
    cs = [
        cyl('c', (x0 + r, (axis_r0 + axis_r1) / 2, 0), 'y', r, axis_r1 - axis_r0, segs * 2),
        cyl('c', (x1 - r, (axis_r0 + axis_r1) / 2, 0), 'y', r, axis_r1 - axis_r0, segs * 2),
    ]
    if b:
        cs.append(b)
    o = cs[0]
    for c in cs[1:]:
        boolean(o, c, 'UNION')
    return rot_x(o, a)

def radial_box(x0, x1, w, r0, r1, a):
    return rot_x(box('rb', x0, x1, r0, r1, -w / 2, w / 2), a)

def holes_around(xc, rp, n, r_from, r_to, rot=0.0, segs=16):
    cs = []
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        c = cyl('h', (xc, (r_from + r_to) / 2 * math.cos(a), (r_from + r_to) / 2 * math.sin(a)),
                (0, math.cos(a), math.sin(a)), rp, r_to - r_from, segs)
        cs.append(c)
    return cs

def threads(x0, x1, r_root, r_crest, pitch):
    """Crisp ACME/QD thread ridges along x from x0..x1."""
    pts = []
    x = x0
    while x < x1 - 1e-6:
        pts += [
            (x, r_root),
            (x + pitch * 0.22, r_crest),
            (x + pitch * 0.56, r_crest),
            (x + pitch * 0.78, r_root),
        ]
        x += pitch
    return pts

# ------------------------------------------------------------------ SureFire WARCOMP (SOCOM)
def warcomp(L, R, k=1.0, rb=0.25):
    """Rear threaded boss, SOCOM Fast-Attach flange w/ 6 o'clock index notch, labyrinth groove,
    wrench flats, two staggered rows of neutral-timed comp ports (upper/side, closed bottom), 3 open tines."""
    rf = R * 1.15
    prof = [
        (0.0, R * 0.76), (0.02, R * 0.80), (0.31 * k, R * 0.80),
        (0.325 * k, rf), (0.415 * k, rf), (0.43 * k, R * 0.96),
        (0.47 * k, R * 0.96), (0.49 * k, R), (1.20 * k, R),
        (1.23 * k, R * 0.985), (L - 0.10, R * 0.965), (L - 0.02, R * 0.91), (L, R * 0.85),
    ]
    t = tube(prof, 0.17 if rb < 0.28 else 0.22, L, sock=0.55, rb=rb)
    # 6 o'clock SOCOM alignment index notch on the flange
    boolean(t, box('idx', 0.30 * k, 0.44 * k, -rf - 0.05, -rf + 0.045, -0.04, 0.04))
    # Crisp wrench flats (left & right)
    flats(t, 0.50 * k, 0.84 * k, R * 0.87, [math.pi / 2, -math.pi / 2])
    # Two staggered rows of comp ports across top & upper sides (no 6 o'clock ground blast)
    cs = []
    for deg in (-105, -75, -45, -15, 15, 45, 75, 105):
        a = math.radians(deg)
        cs.append(cyl('p', (0.86 * k, R * math.cos(a), R * math.sin(a)), (0, math.cos(a), math.sin(a)), 0.050 * k, 0.5, 14))
    for deg in (-90, -60, -30, 0, 30, 60, 90):
        a = math.radians(deg)
        cs.append(cyl('p', (1.06 * k, R * math.cos(a), R * math.sin(a)), (0, math.cos(a), math.sin(a)), 0.056 * k, 0.5, 14))
    boolean(t, cs)
    # 3 open tines
    gaps = [oblong('g', 1.28 * k, L + 0.3, 0.175 * k, 0.09, R + 0.3, 2 * math.pi * (i + 0.5) / 3 + math.pi / 6) for i in range(3)]
    boolean(t, gaps)
    return t

# ------------------------------------------------------------------ SureFire SOCOM 3-Prong (SF3P)
def sf3p():
    L, R = 2.60, 0.435
    rf = 0.50
    prof = [
        (0.0, 0.34), (0.02, 0.36), (0.31, 0.36),
        (0.325, rf), (0.415, rf), (0.43, R * 0.96),
        (0.46, R), (0.98, R), (1.02, R * 0.985),
        (L - 0.12, R * 0.96), (L - 0.025, R * 0.89), (L, R * 0.82),
    ]
    t = tube(prof, 0.17, L, sock=0.55, rb=0.25)
    boolean(t, box('idx', 0.30, 0.44, -rf - 0.05, -rf + 0.045, -0.04, 0.04))
    flats(t, 0.49, 0.84, R * 0.87, [math.pi / 2, -math.pi / 2])
    groove(t, 0.88, R, 0.028, 0.032)
    groove(t, 0.935, R, 0.028, 0.032)
    gaps = [oblong('g', 1.02, L + 0.3, 0.20, 0.09, R + 0.3, 2 * math.pi * (i + 0.5) / 3 + math.pi / 6) for i in range(3)]
    boolean(t, gaps)
    return t

# ------------------------------------------------------------------ A2 Birdcage (Aero Precision & BCM)
def a2():
    L, R = 2.10, 0.432
    prof = [
        (0.0, 0.34), (0.015, 0.365), (0.21, 0.365),
        (0.22, 0.405), (0.30, 0.405), (0.31, 0.370),
        (0.41, 0.370), (0.42, 0.415), (0.53, 0.415),
        (0.54, 0.400), (0.60, R), (L - 0.16, R),
        (L - 0.15, R + 0.008), (L - 0.03, R + 0.008), (L, R - 0.035),
    ]
    t = tube(prof, 0.29, L, sock=0.55, rb=0.25)
    flats(t, -0.01, 0.21, 0.318, [0.0, math.pi])  # 3/4" wrench flats on sides
    # 5 evenly spaced slots, closed bottom at 6 o'clock (-pi/2)
    angs = [math.pi / 2 + d for d in (0, math.radians(72), -math.radians(72), math.radians(144), -math.radians(144))]
    boolean(t, [oblong('s', 0.76, L - 0.24, 0.105, 0.19, R + 0.2, a) for a in angs])
    return t

# ------------------------------------------------------------------ Daniel Defense Flash Suppressor Assembly
def ddfs():
    L, R = 1.875, 0.43
    prof = [
        (0.0, 0.41), (0.018, 0.44), (0.23, 0.44),
        (0.245, 0.37), (0.355, 0.37), (0.39, R),
        (L - 0.025, R), (L, R - 0.025),
    ]
    t = tube(prof, 0.29, L, sock=0.55, rb=0.25)
    hexr(t, -0.01, 0.24, 0.395, rot=0.0)
    angs = [math.pi / 2, 0.0, math.pi, -math.pi / 2 + math.radians(50), -math.pi / 2 - math.radians(50)]
    flats(t, 0.41, L + 0.01, R * 0.935, [a + math.radians(36) for a in angs])
    boolean(t, [oblong('s', 0.60, L - 0.24, 0.118, 0.19, R + 0.2, a) for a in angs])
    # Scalloped front rim notches aligned with the 5 slots
    boolean(t, [cyl('n', (L + 0.02, (R - 0.015) * math.cos(a), (R - 0.015) * math.sin(a)), 'x', 0.068, 0.12, 14) for a in angs])
    return t

# ------------------------------------------------------------------ BCM Compensators (Mod 0, Mod 2, Mod 4)
def bcm0():
    L, R = 2.00, 0.44
    prof = [
        (0.0, 0.34), (0.018, 0.37), (0.21, 0.37),
        (0.22, 0.41), (0.32, 0.41), (0.33, 0.365),
        (0.44, 0.365), (0.45, 0.43), (0.55, 0.43),
        (0.57, R), (L - 0.03, R), (L, R - 0.035),
    ]
    t = tube(prof, 0.29, L, sock=0.55, rb=0.25)
    flats(t, -0.01, 0.21, 0.325, [0.0, math.pi])
    angs = [math.pi / 2 + 2 * math.pi * i / 6 for i in range(6)]
    boolean(t, [oblong('s', 0.78, L - 0.30, 0.165, 0.19, R + 0.2, a) for a in angs])
    groove(t, 0.66, R, 0.025, 0.02)
    groove(t, L - 0.22, R, 0.025, 0.022)
    return t

def bcm2():
    L, R = 1.90, 0.44
    prof = [
        (0.0, 0.34), (0.018, 0.365), (0.11, 0.405),
        (0.23, 0.405), (0.24, 0.365), (0.33, 0.365),
        (0.35, R), (L - 0.11, R), (L - 0.10, R + 0.008),
        (L - 0.025, R + 0.008), (L, R - 0.03),
    ]
    t = tube(prof, 0.29, L, sock=0.55, rb=0.25)
    flats(t, -0.01, 0.23, 0.34, [0.0, math.pi])
    # Large left/right side windows + top window
    cs = [radial_box(0.62, 1.54, 0.60, 0.18, R + 0.2, a) for a in (math.pi / 2, -math.pi / 2)]
    cs.append(radial_box(0.70, 1.44, 0.25, 0.18, R + 0.2, 0.0))
    boolean(t, cs)
    groove(t, 0.50, R, 0.022, 0.018)
    return t

def bcm4():
    L = 2.20
    prof = [
        (0.0, 0.415), (0.02, 0.44), (0.48, 0.44),
        (0.51, 0.425), (1.20, 0.415), (L - 0.10, 0.395),
        (L - 0.025, 0.382), (L, 0.355),
    ]
    t = tube(prof, 0.17, L, sock=0.55, rb=0.25)
    flats(t, -0.01, 0.46, 0.385, [math.pi / 2, -math.pi / 2])
    boolean(t, [oblong('w', 1.04, 1.78, 0.29, 0.11, 0.7, a) for a in (math.pi / 2, -math.pi / 2)])
    for a in (math.pi / 2, -math.pi / 2):
        boolean(t, rot_x(cyl('sc', (1.84, 0.59, 0), 'y', 0.195, 0.5, 24), a))
    # Top compensation ports
    boolean(t, [
        cyl('p1', (0.80, 0.45, 0), 'y', 0.085, 0.5, 16),
        cyl('p2', (1.35, 0.45, 0), 'y', 0.060, 0.5, 14),
    ])
    return t

# ------------------------------------------------------------------ Dead Air KeyMo GOV Flash Hider
def keymo():
    L = 2.70
    prof = (
        [(0.0, 0.40), (0.02, 0.43), (0.28, 0.43), (0.31, 0.395), (0.58, 0.395), (0.60, 0.44)]
        + threads(0.61, 1.03, 0.44, 0.50, 0.082)
        + [(1.04, 0.50), (1.09, 0.475), (1.16, 0.42), (1.24, 0.40), (L - 0.06, 0.385), (L - 0.02, 0.365), (L, 0.335)]
    )
    t = tube(prof, 0.165, L, sock=0.55, rb=0.25)
    hexr(t, -0.01, 0.29, 0.375)
    gaps = [oblong('g', 1.28, L + 0.3, 0.155, 0.08, 0.7, math.pi / 2 + 2 * math.pi * i / 3 + math.pi / 3) for i in range(3)]
    boolean(t, gaps)
    # Flat outer faces + shallow longitudinal flute on each prong
    flats(t, 1.28, L + 0.01, 0.352, [math.pi / 2 + 2 * math.pi * i / 3 for i in range(3)])
    flutes = [oblong('fl', 1.48, L - 0.25, 0.09, 0.332, 0.45, math.pi / 2 + 2 * math.pi * i / 3) for i in range(3)]
    boolean(t, flutes)
    return t

# ------------------------------------------------------------------ Rugged Dual-Taper (M2 Brake 1.3 in, R3 1.9 in)
def m2():
    """Rugged M2 Brake shortened to 1.30 in overall length per Chad's feedback (matching Silencer Shop 1.3 in spec).
    Rear hex, Dual-Taper rear lock, 4 crisp Dual-Taper threads, front seal taper, compact ported nose."""
    L = 1.30
    prof = (
        [(0.0, 0.415), (0.018, 0.445), (0.265, 0.445), (0.285, 0.415),
         (0.32, 0.475), (0.37, 0.51), (0.39, 0.48)]
        + threads(0.395, 0.675, 0.48, 0.54, 0.070)
        + [(0.68, 0.515), (0.74, 0.46), (0.78, 0.445), (1.08, 0.435),
           (1.18, 0.405), (1.26, 0.355), (L, 0.31)]
    )
    t = tube(prof, 0.18, L, sock=0.52, rb=0.25)
    hexr(t, -0.01, 0.275, 0.395)
    groove(t, 0.78, 0.445, 0.022, 0.015)
    # 6 radial round ports alternating with 6 oval scallops on the compact nose shoulder
    boolean(t, holes_around(1.11, 0.052, 6, 0.16, 0.55, rot=0.0, segs=14))
    rec = []
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6
        c = cyl('o', (1.11, 0.435 * math.cos(a), 0.435 * math.sin(a)), (0, math.cos(a), math.sin(a)), 0.050, 0.09, 14)
        c.scale = (1.0, 1.0, 1.45)
        apply_all(c)
        rec.append(c)
    boolean(t, rec)
    return t

def r3():
    L = 1.90
    prof = (
        [(0.0, 0.415), (0.018, 0.45), (0.28, 0.45), (0.30, 0.42),
         (0.34, 0.48), (0.40, 0.52), (0.43, 0.48)]
        + threads(0.44, 0.78, 0.49, 0.545, 0.085)
        + [(0.79, 0.52), (0.86, 0.47), (0.95, 0.415), (1.02, 0.39),
           (L - 0.04, 0.375), (L, 0.345)]
    )
    t = tube(prof, 0.155, L, sock=0.55, rb=0.25)
    hexr(t, -0.01, 0.29, 0.40)
    gaps = [oblong('g', 1.06, L + 0.3, 0.145, 0.08, 0.7, math.pi / 2 + 2 * math.pi * i / 3) for i in range(3)]
    boolean(t, gaps)
    # Subtle outer flats on prongs
    flats(t, 1.06, L + 0.01, 0.362, [math.pi / 2 + 2 * math.pi * i / 3 + math.pi / 3 for i in range(3)])
    return t

# ------------------------------------------------------------------ HUXWRX QD (FH-QD 556 & MB-QD 556)
def hux_base():
    return (
        [(0.0, 0.43), (0.018, 0.46), (0.25, 0.46), (0.27, 0.51), (0.33, 0.51), (0.35, 0.485)]
        + threads(0.36, 0.56, 0.49, 0.53, 0.050)
        + [(0.57, 0.505), (0.62, 0.465), (0.70, 0.405)]
    )

def huxfh():
    L, R = 2.30, 0.43
    prof = hux_base() + [(0.79, R), (L - 0.03, R), (L, R - 0.035)]
    t = tube(prof, 0.28, L, sock=0.55, rb=0.25)
    hexr(t, -0.01, 0.26, 0.41)
    # 3 helical slots, closed front ring
    cs = []
    for i in range(3):
        a = math.pi / 2 + 2 * math.pi * i / 3
        c = oblong('s', 0.98, L - 0.40, 0.29, 0.17, R + 0.2, 0.0)
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=((0.98 + L - 0.40) / 2, 0, 0), matrix=Matrix.Rotation(math.radians(-32), 3, 'Z'))
        bm.to_mesh(c.data)
        bm.free()
        rot_x(c, a)
        cs.append(c)
    boolean(t, cs)
    groove(t, L - 0.18, R, 0.022, 0.016)
    return t

def huxmb():
    L, R = 2.30, 0.42
    prof = hux_base() + [(0.79, R), (L - 0.025, R), (L, R - 0.03)]
    t = tube(prof, 0.165, L, sock=0.55, rb=0.25)
    hexr(t, -0.01, 0.26, 0.41)
    cs = []
    for x in (1.00, 1.34, 1.68, 2.02):
        for side in (0.0, math.pi):
            cs.append(radial_box(x - 0.115, x + 0.115, 0.29, 0.11, R + 0.2, side + math.pi / 2))
    # Subtle top compensation holes
    for x in (1.17, 1.51, 1.85):
        cs.append(cyl('tp', (x, R, 0), 'y', 0.042, 0.35, 12))
    boolean(t, cs)
    return t

# ------------------------------------------------------------------ SilencerCo ASR Flash Hider 5.56
def asr():
    L, R = 2.40, 0.40
    prof = (
        [(0.0, 0.47), (0.018, 0.50), (0.19, 0.50), (0.21, 0.465), (0.27, 0.465)]
        + threads(0.28, 0.60, 0.475, 0.525, 0.080)
        + [(0.61, 0.52), (0.65, 0.465), (0.73, 0.44), (0.81, R), (1.03, R), (L - 0.03, R * 0.975), (L, R * 0.93)]
    )
    t = tube(prof, 0.165, L, sock=0.55, rb=0.25)
    # 36 crisp ratchet teeth on rear ring
    cs = [rot_x(box('t', -0.01, 0.195, 0.472, 0.56, -0.017, 0.017), 2 * math.pi * i / 36) for i in range(36)]
    boolean(t, cs)
    gaps = [oblong('g', 1.04, L + 0.3, 0.19, 0.09, R + 0.3, math.pi / 2 + 2 * math.pi * i / 3 + math.pi / 3) for i in range(3)]
    boolean(t, gaps)
    flats(t, 1.04, L + 0.01, 0.37, [math.pi / 2 + 2 * math.pi * i / 3 for i in range(3)])
    return t

# ------------------------------------------------------------------ KAC 5.56 QDC 3-Prong Flash Eliminator
def kac():
    L, R = 2.15, 0.36
    prof = [
        (0.0, 0.445), (0.02, 0.47), (0.40, 0.47), (0.43, 0.44),
        (0.49, R), (0.65, R), (L - 0.10, R * 0.97), (L - 0.02, R * 0.93), (L, R * 0.87),
    ]
    t = tube(prof, 0.165, L, sock=0.55, rb=0.25)
    # 8 QDC ball-bearing dimples/holes around the collar
    boolean(t, holes_around(0.21, 0.068, 8, 0.39, 0.53, rot=0.0, segs=16))
    # Wrench flats behind the prongs
    flats(t, 0.49, 0.65, R * 0.89, [math.pi / 2, -math.pi / 2])
    # Bottom index pin (chamfered)
    pin = box('pin', 0.11, 0.29, -0.555, -0.44, -0.034, 0.034)
    P(pin, 'pin')
    gaps = [oblong('g', 0.67, L + 0.3, 0.17, 0.08, R + 0.3, math.pi / 2 + 2 * math.pi * i / 3 + math.pi / 3) for i in range(3)]
    boolean(t, gaps)
    return t

BUILD = {
    'warcomp556': lambda: warcomp(2.70, 0.44, 1.0, 0.25),
    'warcomp762': lambda: warcomp(2.60, 0.50, 1.0, 0.31),
    'sf3p': sf3p,
    'bcm0': bcm0,
    'bcm2': bcm2,
    'bcm4': bcm4,
    'a2': a2,
    'ddfs': ddfs,
    'keymo': keymo,
    'm2': m2,
    'r3': r3,
    'huxfh': huxfh,
    'huxmb': huxmb,
    'asr': asr,
    'kac': kac,
}

BUILD[VAR]()
xs = [v.co.x for o in parts for v in o.data.vertices]
ys = [v.co.z for o in parts for v in o.data.vertices]
zs = [v.co.y for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  dia %.3f' % (min(xs), max(xs), max(max(ys) - min(ys), max(zs) - min(zs))), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts)
print('WROTE', out)
