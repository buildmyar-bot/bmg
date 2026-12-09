"""v19 AR-15 charging handles in Blender, app frame: x = 0 at the T-handle front face (upper receiver rear), +x forward along
the shaft, y = 0 on the handle axis, +z right. Planforms are traced from maker / retailer top-view photos (blender/ch/t_*.json):
  aero  Aero mil-spec (APRH100000C)    scale: overall width 2.050 in (SpiceTac measured photo, standard AR15 handle)
  raptor Radian Raptor (R0001)         scale: shaft width 0.40 in (from the Aero trace); left lever traced, right lever = left
                                        x 1.037 so the overall width is SpiceTac's measured 2.567 in (right lever is longer)
  aeroambi / aerosmall  Aero BREACH ambi large / small lever (APRA700101C / APRA700100C)   scale: shaft 0.40 in
  bcm   BCM Asymmetric MK2 medium (left latch)                                              scale: shaft 0.40 in
Derived (approx): raptorlt (Raptor planform, polymer levers), bcmambi (BCM left latch mirrored), ach / gnr (no usable top
view found; planforms are the earlier approx shapes on the shared Aero body). Heights are approx: shaft 0.22 in, head 0.30 in.
Materials are named after app finishes. No logos or text."""
import sys, math, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
from bmg import _obj
import bmesh
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1]
reset()
MATS = {}
def M(ob, name):
    rgb = {'anoBlack': (0.05, 0.05, 0.055), 'polymer': (0.03, 0.03, 0.032)}[name]
    if name not in MATS: MATS[name] = material(name, rgb, 0.4, 0.5)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=2, ang=35):
    clean(ob)
    if bev: bevel(ob, bev, segs, ang)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
def yprism(name, pts, y0, y1):
    """Extrude a planform drawn in the (x, z) plane across y0..y1."""
    bm = bmesh.new()
    lo = [bm.verts.new(V(x, y0, z)) for x, z in pts]; hi = [bm.verts.new(V(x, y1, z)) for x, z in pts]
    n = len(pts); bm.faces.new(lo); bm.faces.new(list(reversed(hi)))
    for i in range(n):
        j = (i + 1) % n; bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)
def clip(poly, a, b, c):
    f = lambda p: a * p[0] + b * p[1] + c; o = []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]; fp, fq = f(p), f(q)
        if fq >= 0:
            if fp < 0: t = fp / (fp - fq); o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            o.append(q)
        elif fp >= 0: t = fp / (fp - fq); o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return o
D = __file__.rsplit('/', 1)[0] + '/ch/'
def load(n, zsign):
    d = json.load(open(D + 't_%s.json' % n)); f = lambda poly: [(x, zsign * y) for x, y in poly]
    return f(d['outer']), [f(h) for h in d['holes']]
SRC = {'aero': ('aero', -1), 'raptor': ('raptor', -1), 'raptorlt': ('raptor', -1), 'aeroambi': ('aeroambi', -1),
       'aerosmall': ('aerosmall', -1), 'bcm': ('bcm', 1), 'bcmambi': ('bcm', 1), 'ach': ('aero', -1), 'gnr': ('aero', -1)}[VAR]
outer, holes = load(*SRC)
if VAR == 'bcmambi':   # left latch (z < 0) mirrored to the right
    L = clip(outer, 0, -1, 0); outer = L + [(x, -z) for x, z in reversed(L)]
if VAR in ('ach', 'gnr'):   # shared Aero body + approx ambi lever planform (earlier procedural shapes, not traced)
    body = clip(clip(outer, 0, 1, 0.2), 0, -1, 0.2)
    lev = {'ach': [(0.02, -0.98), (-0.15, -1.08), (-0.48, -1.0), (-0.52, 0), (-0.48, 1.0), (-0.15, 1.08), (0.02, 0.98)],
           'gnr': [(0.05, -1.35), (-0.3, -1.5), (-0.7, -1.4), (-0.62, 0), (-0.7, 1.4), (-0.3, 1.5), (0.05, 1.35)]}[VAR]
    lv = yprism('lev', rounded_poly(lev, 0.08, 4), -0.15, 0.15)
HS, HH, XH = 0.11, 0.15, 0.32          # shaft half-height, head half-height, head zone ends at x = XH
shaft = yprism('shaft', outer, -HS, HS)
head = yprism('head', clip(outer, -1, 0, XH), -HH, HH)
boolean(shaft, head, 'UNION')
if VAR in ('ach', 'gnr'): boolean(shaft, lv, 'UNION')
for k, h in enumerate(holes): boolean(shaft, yprism('h%d' % k, h, -1, 1))
# serrations on lever tips (traced ambi / Raptor levers): shallow grooves across the rear face near each tip
zmax = max(abs(z) for x, z in outer)
if VAR in ('raptor', 'raptorlt', 'aeroambi', 'aerosmall', 'gnr'):
    cuts = []
    for s in (1, -1):
        for i in range(6):
            cuts.append(box('s', -2, 0.6, -0.5, 0.5, s * (zmax - 0.05 - i * 0.07) - 0.015, s * (zmax - 0.05 - i * 0.07) + 0.015))
    g = join(cuts); boolean(g, yprism('band', [(-2, -3), (-0.25, -3), (-0.25, 3), (-2, 3)], -0.5, 0.5), 'INTERSECT')
    # keep only the grooves' rear 0.06 in: the grooves bite the lever's rear face
    rear = min(x for x, z in outer)
    boolean(g, box('rb', rear - 1, rear + 0.06 + 0.25, -1, 1, -3, 3), 'INTERSECT')
    boolean(shaft, g)
P(shaft, 'anoBlack', 0.02, 2, 35)
if VAR == 'raptorlt':   # polymer over-moulded levers: colour the outer lever zones
    for s in (1, -1):
        zone = yprism('z', [(-2, s * 0.62), (0.4, s * 0.62), (0.4, s * 3), (-2, s * 3)], -HH - 0.003, HH + 0.003)
        lv = yprism('lv', clip(outer, -1, 0, XH), -HH - 0.003, HH + 0.003); boolean(lv, zone, 'INTERSECT')
        P(lv, 'polymer', 0.02)
X = [x for x, z in outer]; Z = [z for x, z in outer]
print('BMG', VAR, 'len', round(max(X) - min(X), 3), 'width', round(max(Z) - min(Z), 3), 'z', round(min(Z), 3), round(max(Z), 3))
print('TRIS', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
