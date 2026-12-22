"""v41 ROUGH mockups: muzzle devices (16 catalog parts, 16 GLBs).
Not wired into the app. Silhouette + primary features only: overall length, OD profile, rear collar / wrench flats / hex,
QD interface (SOCOM flange, KeyMo threads, Rugged Dual-Taper threads, HUXWRX QD collar, ASR ratchet ring, KAC QDC collar),
tine / prong / slot / port counts and arrangement, nose profile. Knurl, fine chamfers, serrations, text: detail pass.
No logos or text.
Frame = app frame for muzzle devices: x = 0 at the barrel thread shoulder, +x toward the muzzle, +y up, +z right.
Length L = overall length incl. the part that covers the 0.6 in of barrel threads.
Usage: blender -b --python blender/muzzles_mock_v41.py -- <out.glb> <variant>
variants: warcomp556 warcomp762 bcm0 bcm2 bcm4 aeroa2 bcma2 ddfs sf3p keymo m2 r3 huxfh huxmb asr kac"""
import sys, math, bpy, bmesh
from mathutils import Matrix
from mathutils import Vector
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1]
reset()
FIN = {'black': ((0.035, 0.036, 0.040), 0.25, 0.5), 'phos': ((0.05, 0.05, 0.052), 0.2, 0.62)}
MATS = {}; parts = []
def M(ob, name):
    if name not in MATS: c, m, r = FIN[name]; MATS[name] = material(name, c, m, r)
    ob.data.materials.append(MATS[name]); return ob
def P(ob, mat='black'):
    clean(ob); finish_normals(ob); M(ob, mat); parts.append(ob); return ob
def rot_x(ob, a):
    ob.rotation_euler = (a, 0, 0); apply_all(ob); return ob

def body(prof, mat='black'):
    """closed lathe profile [(x, r), ...]"""
    return P(lathe_x('body', prof, 96), mat)

def tube(prof, bore, L, sock=0.55, rb=0.22, mat='black'):
    """outer profile [(x, r)...] from rear face x=0 to front x=L; hollow: rear thread socket to x=sock, bore from there on."""
    p = [(0.0, rb)] + prof + [(L, bore), (sock, bore), (sock, rb)]
    return body(p, mat)

def hexr(ob, x0, x1, rf, rot=0.0, n=6):
    big = cyl('big', ((x0 + x1) / 2, 0, 0), 'x', 1.5, x1 - x0, 64)
    k = rf / math.cos(math.pi / n)
    poly = [(k * math.cos(rot + 2 * math.pi * (i + 0.5) / n), k * math.sin(rot + 2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    boolean(big, xprism('p', poly, x0 - 0.01, x1 + 0.01), keep=False)
    boolean(ob, big)

def flats(ob, x0, x1, rf, angles):
    """wrench flats at given angles (rad, 0 = +y top), across-flats radius rf"""
    for a in angles:
        c = rot_x(box('f', x0, x1, rf, rf + 1.0, -1.0, 1.0), a)
        boolean(ob, c)

def oblong(name, x0, x1, w, axis_r0, axis_r1, a, segs=12):
    """rounded-end slot cutter: capsule along x from x0..x1, width w, radial from axis_r0..axis_r1, rotated by a about x."""
    L = x1 - x0; r = w / 2
    b = box(name, x0 + r, x1 - r, axis_r0, axis_r1, -r, r) if x1 - r > x0 + r else None
    cs = [cyl('c', (x0 + r, (axis_r0 + axis_r1) / 2, 0), 'y', r, axis_r1 - axis_r0, segs * 2),
          cyl('c', (x1 - r, (axis_r0 + axis_r1) / 2, 0), 'y', r, axis_r1 - axis_r0, segs * 2)]
    if b: cs.append(b)
    o = cs[0]
    for c in cs[1:]: boolean(o, c, 'UNION')
    return rot_x(o, a)

def radial_box(x0, x1, w, r0, r1, a):
    return rot_x(box('rb', x0, x1, r0, r1, -w / 2, w / 2), a)

def holes_around(xc, rp, n, r_from, r_to, rot=0.0, stretch=1.0):
    """n radial holes of radius rp at x = xc, from radius r_from to r_to"""
    cs = []
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        c = cyl('h', (xc, (r_from + r_to) / 2 * math.cos(a), (r_from + r_to) / 2 * math.sin(a)), (0, math.cos(a), math.sin(a)), rp, r_to - r_from, 20)
        cs.append(c)
    return cs

def threads(prof_out, x0, x1, r_root, r_crest, pitch):
    """append coarse thread ridges to an outer profile list (rough stand-in for QD threads)"""
    pts = []; x = x0
    while x < x1 - 1e-6:
        pts += [(x, r_root), (x + pitch * 0.25, r_crest), (x + pitch * 0.6, r_crest), (x + pitch * 0.85, r_root)]
        x += pitch
    return pts

# ------------------------------------------------------------------ SureFire WARCOMP (SOCOM)
def warcomp(L, R, k=1.0):
    """Rear threaded boss, SOCOM flange, wrench-flat band with round comp ports in two staggered rows, 3 open tines with
    rounded tips (open-tine WARCOMP)."""
    rf = R * 1.17   # flange radius (approx)
    prof = [(0.0, R * 0.80), (0.30 * k, R * 0.80), (0.30 * k, rf), (0.42 * k, rf), (0.44 * k, R * 0.97),
            (0.50 * k, R), (1.20 * k, R), (1.24 * k, R * 0.985), (L - 0.10, R * 0.97), (L, R * 0.90)]
    t = tube(prof, 0.17, L, sock=0.55)
    flats(t, 0.50 * k, 0.90 * k, R * 0.86, [math.pi / 2, -math.pi / 2])
    cs = []
    n = 12
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        cs.append(cyl('p', (0.82 * k, R * math.cos(a), R * math.sin(a)), (0, math.cos(a), math.sin(a)), 0.055 * k, 0.5, 16))
        a2 = 2 * math.pi * i / n
        cs.append(cyl('p', (1.04 * k, R * math.cos(a2), R * math.sin(a2)), (0, math.cos(a2), math.sin(a2)), 0.062 * k, 0.5, 16))
    boolean(t, cs)
    # 3 open tine gaps: cut from x ~1.26 to past the tip, between tines; rounded root
    gaps = []
    for i in range(3):
        a = math.pi / 2 + 2 * math.pi * (i + 0.5) / 3 + math.pi / 3  # one tine at the bottom? keep one tine on top
        a = 2 * math.pi * (i + 0.5) / 3 + math.pi / 6
        gaps.append(oblong('g', 1.30 * k, L + 0.3, 0.17 * k, 0.10, R + 0.3, a))
    boolean(t, gaps)
    return t

# ------------------------------------------------------------------ SureFire SOCOM 3-Prong (SF3P)
def sf3p():
    L, R = 2.6, 0.435
    prof = [(0.0, 0.36), (0.30, 0.36), (0.30, 0.50), (0.42, 0.50), (0.45, R), (0.98, R), (1.02, R * 0.99), (L - 0.12, R * 0.97), (L, R * 0.88)]
    t = tube(prof, 0.17, L)
    flats(t, 0.50, 0.86, R * 0.86, [math.pi / 2, -math.pi / 2])
    for gx in (0.90, 0.95):   # labyrinth seal grooves
        boolean(t, lathe_x('gr', [(gx, R + 0.01), (gx + 0.03, R + 0.01), (gx + 0.03, R - 0.035), (gx, R - 0.035)], 96))
    gaps = [oblong('g', 1.02, L + 0.3, 0.20, 0.10, R + 0.3, 2 * math.pi * (i + 0.5) / 3 + math.pi / 6) for i in range(3)]
    boolean(t, gaps)
    # bevelled prong tips
    return t

# ------------------------------------------------------------------ A2 birdcage (Aero, BCM)
def a2(L, mat='phos'):
    R = 0.432
    prof = [(0.0, 0.36), (0.20, 0.36), (0.20, 0.40), (0.30, 0.40), (0.30, 0.37), (0.42, 0.37), (0.42, 0.415), (0.54, 0.415),
            (0.54, 0.40), (0.62, R), (L - 0.14, R), (L - 0.14, R + 0.006), (L - 0.02, R + 0.006), (L, R - 0.03)]
    t = tube(prof, 0.29, L, mat=mat)
    flats(t, 0.0, 0.20, 0.315, [0.0, math.pi])   # rear wrench flats (sides)
    # 5 slots, closed bottom: slots at +-36, +-108 from top and top; none at 6 o'clock
    angs = [math.pi / 2 + d for d in (0, math.radians(72), -math.radians(72), math.radians(144), -math.radians(144))]
    cs = [oblong('s', 0.78, L - 0.22, 0.105, 0.20, R + 0.2, a) for a in angs]
    boolean(t, cs)
    return t

# ------------------------------------------------------------------ Daniel Defense Flash Suppressor Assembly
def ddfs():
    L, R = 1.875, 0.43
    prof = [(0.0, 0.44), (0.24, 0.44), (0.24, 0.37), (0.36, 0.37), (0.40, R), (L, R)]
    t = tube(prof, 0.29, L)
    hexr(t, -0.01, 0.25, 0.40, rot=0.0)
    # 4 shallow longitudinal flats between the slots, slots: elongated, on top/sides; bottom closed
    angs = [math.pi / 2, 0.0, math.pi, -math.pi / 2 + math.radians(50), -math.pi / 2 - math.radians(50)]
    flats(t, 0.42, L + 0.01, R * 0.93, [a + math.radians(36) for a in angs])
    cs = [oblong('s', 0.62, L - 0.24, 0.12, 0.20, R + 0.2, a) for a in angs]
    boolean(t, cs)
    # front rim scallops at the slot positions
    cs = [cyl('n', (L + 0.02, (R - 0.02) * math.cos(a), (R - 0.02) * math.sin(a)), 'x', 0.07, 0.12, 16) for a in angs]
    boolean(t, cs)
    return t

# ------------------------------------------------------------------ BCM compensators
def bcm_base_profile(L, R, collar_end=0.62):
    return [(0.0, 0.37), (0.22, 0.37), (0.22, 0.41), (0.33, 0.41), (0.33, 0.36), (0.45, 0.36), (0.45, 0.43), (0.56, 0.43),
            (0.56, R), (L - 0.03, R), (L, R - 0.03)]

def bcm0():
    L, R = 2.0, 0.44
    t = tube(bcm_base_profile(L, R), 0.30, L)
    angs = [math.pi / 2 + 2 * math.pi * i / 6 for i in range(6)]
    boolean(t, [oblong('s', 0.80, L - 0.30, 0.17, 0.20, R + 0.2, a) for a in angs])
    boolean(t, lathe_x('gr', [(L - 0.22, R + 0.01), (L - 0.19, R + 0.01), (L - 0.19, R - 0.02), (L - 0.22, R - 0.02)], 96))
    return t

def bcm2():
    L, R = 1.9, 0.44
    prof = [(0.0, 0.36), (0.12, 0.40), (0.24, 0.40), (0.24, 0.36), (0.34, 0.36), (0.34, R), (L - 0.10, R), (L - 0.10, R + 0.005), (L, R + 0.005)]
    t = tube(prof, 0.30, L)
    # big side windows (left/right) and smaller top window
    cs = [radial_box(0.62, 1.55, 0.62, 0.18, R + 0.2, a) for a in (math.pi / 2, -math.pi / 2)]
    cs.append(radial_box(0.70, 1.45, 0.26, 0.18, R + 0.2, 0.0))
    boolean(t, cs)
    return t

def bcm4():
    """BCM Comp Mod 4: closed front, rear wrench-flat collar, slightly tapered body, one large elongated side window
    per side that opens into a forward scoop, top port. No ground-facing openings."""
    L = 2.2
    prof = [(0.0, 0.44), (0.50, 0.44), (0.52, 0.425), (1.20, 0.415), (L - 0.10, 0.395), (L, 0.375)]
    t = tube(prof, 0.17, L)
    flats(t, 0.0, 0.46, 0.385, [math.pi / 2, -math.pi / 2])
    cs = [oblong('w', 1.05, 1.80, 0.30, 0.12, 0.7, a) for a in (math.pi / 2, -math.pi / 2)]
    boolean(t, cs)
    for a in (math.pi / 2, -math.pi / 2):
        c = cyl('sc', (1.86, 0.60, 0), 'y', 0.20, 0.5, 32)
        boolean(t, rot_x(c, a))
    boolean(t, cyl('p', (0.82, 0.45, 0), 'y', 0.09, 0.5, 20))
    return t

# ------------------------------------------------------------------ Dead Air KeyMo GOV
def keymo():
    L = 2.70
    prof = [(0.0, 0.43), (0.30, 0.43)]
    prof += threads([], 0.62, 1.02, 0.44, 0.50, 0.08)
    prof = [(0.0, 0.43), (0.30, 0.43), (0.34, 0.40), (0.60, 0.40)] + threads([], 0.62, 1.02, 0.44, 0.50, 0.08) + \
           [(1.04, 0.50), (1.10, 0.47), (1.16, 0.42), (1.24, 0.40), (L - 0.05, 0.385), (L, 0.36)]
    t = tube(prof, 0.16, L)
    hexr(t, -0.01, 0.30, 0.375)
    gaps = [oblong('g', 1.30, L + 0.3, 0.15, 0.08, 0.7, math.pi / 2 + 2 * math.pi * i / 3 + math.pi / 3) for i in range(3)]
    boolean(t, gaps)
    # flat outer faces on the prongs + shallow oval recess
    flats(t, 1.30, L + 0.01, 0.35, [math.pi / 2 + 2 * math.pi * i / 3 for i in range(3)])
    return t

# ------------------------------------------------------------------ Rugged Dual-Taper base (M2, R3)
def rugged_base(hex_end=0.30):
    prof = [(0.0, 0.45), (hex_end, 0.45), (hex_end, 0.52), (hex_end + 0.10, 0.52), (hex_end + 0.14, 0.47)]
    prof += threads([], hex_end + 0.16, hex_end + 0.50, 0.49, 0.545, 0.085)
    prof += [(hex_end + 0.52, 0.52)]
    return prof

def m2():
    L = 1.9
    prof = rugged_base() + [(0.86, 0.47), (1.02, 0.43), (1.20, 0.40), (1.55, 0.385), (L - 0.08, 0.37), (L, 0.31)]
    t = tube(prof, 0.16, L)
    hexr(t, -0.01, 0.30, 0.40)
    # nose: ring of round ports alternating with oval recesses (approx 6 + 6)
    cs = holes_around(1.62, 0.055, 6, 0.18, 0.6, rot=0.0)
    boolean(t, cs)
    rec = []
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6
        c = cyl('o', (1.62, 0.40 * math.cos(a), 0.40 * math.sin(a)), (0, math.cos(a), math.sin(a)), 0.06, 0.10, 16)
        c.scale = (1.0, 1.0, 1.7); apply_all(c); rec.append(c)
    boolean(t, rec)
    return t

def r3():
    L = 1.9
    prof = rugged_base() + [(0.86, 0.47), (0.96, 0.41), (1.04, 0.385), (L, 0.37)]
    t = tube(prof, 0.15, L)
    hexr(t, -0.01, 0.30, 0.40)
    gaps = [oblong('g', 1.10, L + 0.3, 0.14, 0.08, 0.7, math.pi / 2 + 2 * math.pi * i / 3) for i in range(3)]
    boolean(t, gaps)
    # inward-hooked prong tips: small lip
    return t

# ------------------------------------------------------------------ HUXWRX QD
def hux_base():
    return [(0.0, 0.46), (0.26, 0.46), (0.26, 0.52), (0.36, 0.52), (0.40, 0.49), (0.44, 0.53), (0.50, 0.53), (0.53, 0.49),
            (0.58, 0.50), (0.62, 0.46)]

def huxfh():
    L, R = 2.3, 0.43
    prof = hux_base() + [(0.70, 0.40), (0.80, R), (L - 0.03, R), (L, R - 0.03)]
    t = tube(prof, 0.28, L)
    hexr(t, -0.01, 0.26, 0.41)
    # helical slots (closed front ring), 3 around (counted on HUXWRX 3/4 photo), twist
    cs = []
    for i in range(3):
        a = math.pi / 2 + 2 * math.pi * i / 3
        c = oblong('s', 1.00, L - 0.42, 0.30, 0.18, R + 0.2, 0.0)
        bm = bmesh.new(); bm.from_mesh(c.data)   # tilt in the tangent plane -> helical slot
        bmesh.ops.rotate(bm, verts=bm.verts, cent=((1.00 + L - 0.42) / 2, 0, 0), matrix=Matrix.Rotation(math.radians(-32), 3, 'Z'))
        bm.to_mesh(c.data); bm.free()
        rot_x(c, a); cs.append(c)
    boolean(t, cs)
    return t

def huxmb():
    L, R = 2.3, 0.42
    prof = hux_base() + [(0.70, 0.40), (0.80, R), (L, R)]
    t = tube(prof, 0.16, L)
    hexr(t, -0.01, 0.26, 0.41)
    cs = []
    for row, x in enumerate((1.00, 1.34, 1.68, 2.02)):
        for side in (0.0, math.pi):
            cs.append(radial_box(x - 0.12, x + 0.12, 0.30, 0.12, R + 0.2, side + math.pi / 2))
    boolean(t, cs)
    return t

# ------------------------------------------------------------------ SilencerCo ASR flash hider
def asr():
    L, R = 2.4, 0.40
    prof = [(0.0, 0.50), (0.20, 0.50), (0.22, 0.47), (0.30, 0.52), (0.40, 0.52), (0.42, 0.47), (0.50, 0.52), (0.60, 0.52),
            (0.64, 0.46), (0.72, 0.44), (0.80, R), (1.05, R), (L - 0.02, R * 0.98)]
    t = tube(prof, 0.16, L)
    # ratchet ring teeth at the rear
    cs = [rot_x(box('t', -0.01, 0.20, 0.475, 0.56, -0.018, 0.018), 2 * math.pi * i / 36) for i in range(36)]
    boolean(t, cs)
    gaps = [oblong('g', 1.05, L + 0.3, 0.19, 0.10, R + 0.3, math.pi / 2 + 2 * math.pi * i / 3 + math.pi / 3) for i in range(3)]
    boolean(t, gaps)
    flats(t, 1.05, L + 0.01, 0.37, [math.pi / 2 + 2 * math.pi * i / 3 for i in range(3)])
    return t

# ------------------------------------------------------------------ KAC QDC 3-prong flash eliminator
def kac():
    L, R = 2.15, 0.36
    prof = [(0.0, 0.47), (0.42, 0.47), (0.44, 0.44), (0.50, R), (0.62, R), (L - 0.10, R * 0.97), (L, R * 0.93)]
    t = tube(prof, 0.16, L)
    cs = holes_around(0.21, 0.07, 8, 0.40, 0.52, rot=0.0)
    boolean(t, cs)
    pin = box('pin', 0.10, 0.30, -0.56, -0.44, -0.035, 0.035); P(pin, 'phos')
    gaps = [oblong('g', 0.66, L + 0.3, 0.17, 0.08, R + 0.3, math.pi / 2 + 2 * math.pi * i / 3 + math.pi / 3) for i in range(3)]
    boolean(t, gaps)
    return t

BUILD = {
    'warcomp556': lambda: warcomp(2.7, 0.44), 'warcomp762': lambda: warcomp(2.6, 0.50, 1.0),
    'bcm0': bcm0, 'bcm2': bcm2, 'bcm4': bcm4, 'aeroa2': lambda: a2(2.1), 'bcma2': lambda: a2(2.1), 'ddfs': ddfs,
    'sf3p': sf3p, 'keymo': keymo, 'm2': m2, 'r3': r3, 'huxfh': huxfh, 'huxmb': huxmb, 'asr': asr, 'kac': kac,
}
BUILD[VAR]()
export_glb(out, parts)
print('OK', VAR, len(parts))
