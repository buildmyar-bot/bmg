"""Magpul MOE (1.2" thick, door in the core) and MOE SL (1.1" thick, open core, pebble texture) AR-15 grips,
real-world inch frame in the app's grip mount frame: origin = grip screw boss, the level top pad bears on the lower's tang (y 0),
front of the top kept behind the trigger guard ears (x <= 0.40) and the top slice narrowed to 1.0" so it stays inside the lower
(same seat rules as grip() in models.js). v13: the side profile is TRACED (blender/magpul_grip_profile.py -> magpul_moe_side.json /
magpul_sl_side.json) from the maker's side drawing (MOE) and a side photo on a rifle (SL), calibrated on the published 4.0" height:
beavertail horn + palm shelf, flat front shelf, front/rear strap curves, toe lip, and the MOE bottom door recess are all in the outline.
Materials: 'polymer' body, 'gripTex' texture panels (bump map in the app), 'polyMatte' core door. No logos or marks.
Usage: blender -b --python blender/magpul_grip.py -- out.glb moe|sl"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = args[0] if args else '/tmp/magpul_grip.glb'
VAR = args[1] if len(args) > 1 else 'moe'
reset()

def quad(a, c, b, n=10):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in [i / n for i in range(n + 1)]]

def triangulate(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP'); bm.to_mesh(ob.data); bm.free()

def tprism(name, poly, z0, z1):
    o = prism(name, poly, z0, z1); triangulate(o); return o

def vprism(name, poly, y0, y1):
    """Prism with a polygon drawn in the top view (x, z), extruded along y from y0 to y1."""
    bm = bmesh.new(); a = [bm.verts.new(V(x, y0, z)) for x, z in poly]; b = [bm.verts.new(V(x, y1, z)) for x, z in poly]
    n = len(poly); bm.faces.new(list(reversed(a))); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new([a[j], a[i], b[i], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    from bmg import _obj
    o = _obj(name, bm); triangulate(o); return o

def drop_slivers(ob, amin=1e-7):
    bm = bmesh.new(); bm.from_mesh(ob.data); bad = [f for f in bm.faces if f.calc_area() < amin]
    bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(ob.data); bm.free()

# ---------------- variant data (side profile traced, sheared grip frame) ----------------
import json
GRIP_FRONT, GRIP_TOP_W = 0.40, 1.0
BEV = 0.26
D = __file__.rsplit('/', 1)[0]
if VAR == 'moe': W = 1.18
else: W = 1.10
side_poly = [tuple(p) for p in json.load(open('%s/magpul_%s_side.json' % (D, VAR)))['poly']]
if True:  # keep every point at or behind the seat line
    side_poly = [(min(x, GRIP_FRONT), y) for x, y in side_poly]
def xs_at(P, y):
    out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if (a[1] - y) * (b[1] - y) < 0: out.append(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
    return sorted(out)
fx = lambda y: xs_at(side_poly, y)[-1]      # front edge x at y (below the pad)
rx = lambda y: xs_at(side_poly, y)[0]       # rear edge x at y (below the horn)
YTOP = max(y for x, y in side_poly); YBOT = min(y for x, y in side_poly)
# bottom plane: line through the lowest points of the toe/heel (the face is perpendicular to the handle axis)
low = [(x, y) for x, y in side_poly if y < -3.15]
heel = min(low, key=lambda p: p[0]); toe = min(low, key=lambda p: p[1])
bx = [x for x, y in low if heel[0] + 0.03 < x < (heel[0] + 0.60 if VAR == 'moe' else toe[0] - 0.2)]   # MOE: rear rim only (the door recess breaks the line)
by = [min(y for xx, y in low if abs(xx - x) < 0.04) for x in bx]
if len(bx) > 4: sl_, ic_ = np.polyfit(bx, by, 1)
else: sl_ = (toe[1] - heel[1]) / (toe[0] - heel[0]); ic_ = heel[1] - sl_ * heel[0]
ANG = math.degrees(math.atan(-sl_)); CA, SA = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
C0 = np.array([heel[0], sl_ * heel[0] + ic_ + 0.02])   # heel corner on the bottom line (local origin)
def loc(u, v, z): return V(C0[0] + u * CA + v * SA, C0[1] - u * SA + v * CA, z)      # local frame: u along the bottom toward the toe, v up the handle axis
def lprism(name, poly, v0, v1):
    """Prism with a polygon in the bottom plane (u, z) extruded along the handle axis from v0 to v1."""
    bm = bmesh.new(); a = [bm.verts.new(loc(u, v0, z)) for u, z in poly]; b = [bm.verts.new(loc(u, v1, z)) for u, z in poly]
    n = len(poly); bm.faces.new(list(reversed(a))); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new([a[j], a[i], b[i], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    from bmg import _obj
    o = _obj(name, bm); triangulate(o); return o
def lbox(name, u0, u1, v0, v1, z0, z1): return lprism(name, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], v0, v1)
LB = (toe[0] - C0[0]) * CA - (toe[1] - C0[1]) * SA
print('grip %s: bottom angle %.1f deg, bottom length %.2f, height %.2f..%.2f' % (VAR, ANG, LB, YTOP, YBOT))

# rear-view half width: top slice narrowed to 1.0", full width from y -0.45, 18% taper toward the toe; the horn above the pad narrows to its tip
def hw(y, extra=0.0):
    topT = min(1.0, GRIP_TOP_W / W)
    if y > 0: return (W / 2) * topT * (1 - 0.12 * min(1.0, y / 0.68)) + extra
    t = topT + (1 - topT) * min(1.0, max(0.0, -y) / 0.45) if y > -0.45 else 1.0
    return (W / 2) * t * (1 - min(0.18, max(0.0, -y - 3.2) * 0.15)) + extra
ys = [YTOP, 0.55, 0.4, 0.25, 0.12, 0.0, -0.45] + [-0.45 - i * 0.2 for i in range(1, 19)] + [YBOT]
ys = sorted(set(round(y, 3) for y in ys), reverse=True)
def rear_prism(name, extra=0.0):
    sec = [(hw(y, extra), y) for y in ys]; sec = sec + [(-z, y) for z, y in reversed(sec)]
    return xprism(name, [(z, y + (0.3 if y == YTOP else 0) - (0.3 if y == YBOT else 0)) for z, y in sec], -8, 6)

# ---------------- body ----------------
body = tprism('body', side_poly, -2, 2)
boolean(body, rear_prism('rear'), 'INTERSECT')
clean(body); triangulate(body)
bevel(body, BEV, 4, 35)          # round the whole blank first (crowned straps, soft horn, pad edges); pockets and ribs are cut after
# tang pocket in the top pad (real grips receive the lower's tang lip)
pk = vprism('c_tang', rrect(-0.48, 0.22, -0.20, 0.20, 0.06, 3), -0.12, 1.0)   # pocket stays inside the tang; bearing rims at z +-0.3 keep y 0 (test-clip seating rays)
cuts = [pk]
if VAR == 'sl':
    # open storage core: wide oval opening in the toe (thin rim), cavity up the handle
    cuts.append(lprism('c_core', rrect(0.20, LB - 0.17, -0.36, 0.36, 0.26, 6), -0.5, 1.9))
if VAR == 'moe':
    # ribbed front strap (ridges across the front corners) and a lighter ribbed rear strap, both sides
    for i in range(20):
        y = -1.5 - i * 0.1; xf = fx(y)
        for s in (1, -1):
            z0 = s * (hw(y) - 0.045); z1 = s * (hw(y) + 0.3)
            cuts.append(box('c_gf', xf - 0.46, xf - 0.06, y - 0.022, y + 0.022, min(z0, z1), max(z0, z1)))
    for i in range(15):
        y = -0.9 - i * 0.14; xr = rx(y)
        for s in (1, -1):
            z0 = s * (hw(y) - 0.045); z1 = s * (hw(y) + 0.3)
            cuts.append(box('c_gr', xr + 0.06, xr + 0.40, y - 0.022, y + 0.022, min(z0, z1), max(z0, z1)))
boolean(body, cuts, 'DIFFERENCE')
clean(body); triangulate(body)
finish_normals(body)
body.data.materials.append(material('polymer', (0.075, 0.076, 0.08), 0.0, 0.62))
drop_slivers(body)

# ---------------- texture panels (proud 0.02, gripTex) ----------------
def panel_poly(yf0, yr0, y1, inf, inr, r=0.22):
    """Outline between the front and rear strap, inset by inf / inr; the top edge runs from (front, yf0) to (rear, yr0); rounded corners of radius r."""
    n = 24
    def e(y, y0):
        d = min(y0 - y, y - y1); return 0.0 if d >= r else r - math.sqrt(max(r * r - (r - d) ** 2, 0.0))
    left = [(fx(y) - inf - e(y, yf0), y) for y in [yf0 - (yf0 - y1) * i / n for i in range(n + 1)]]
    right = [(rx(y) + inr + e(y, yr0), y) for y in reversed([yr0 - (yr0 - y1) * i / n for i in range(n + 1)])]
    return left + right
def strip(side, y0, y1, a, b, n=28):
    ysr = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    f = fx if side == 'f' else rx; sg = 1 if side == 'f' else -1
    return [(f(y) - sg * a, y) for y in ysr] + [(f(y) - sg * b, y) for y in reversed(ysr)]
panels = []
if VAR == 'moe':
    polys = [panel_poly(-1.40, -0.98, -3.55, 0.26, 0.40, 0.2)]
else:
    polys = [panel_poly(-1.35, -1.0, -3.72, 0.20, 0.34, 0.45)]
    polys.append(strip('f', -1.35, -3.7, -0.04, 0.12))       # fine-rib strips down both straps
    polys.append(strip('r', -1.0, -3.65, -0.04, 0.12))
pans = []
for i, pp in enumerate(polys):
    for sgn in (1, -1):                       # one slab per side, starting past the core cavity (|z| > 0.34), clipped to the body skin + 0.02
        p_ = tprism('pan%d_%d' % (i, sgn), pp, 0.34 if sgn > 0 else -2, 2 if sgn > 0 else -0.34)
        boolean(p_, rear_prism('rp%d_%d' % (i, sgn), 0.02), 'INTERSECT')
        clean(p_); triangulate(p_); bevel(p_, 0.008, 1, 35); drop_slivers(p_)
        pans.append(p_)
pan = join(pans); pan.name = 'panels'; finish_normals(pan)
pan.data.materials.append(material('gripTex', (0.11, 0.11, 0.115), 0.0, 0.88))

parts = [body, pan]
# ---------------- MOE core door plate + latch (sits in the bottom recess of the outline) ----------------
if VAR == 'moe':
    # find the recess in the outline: where the lowest boundary point (local v) rises above the rim line
    import bmesh as _bm
    Pl = []
    for x, y in side_poly:
        dx, dy = x - C0[0], y - C0[1]; Pl.append((dx * CA - dy * SA, dx * SA + dy * CA))
    def vlow(u):
        c = []
        for i in range(len(Pl)):
            a, b = Pl[i], Pl[(i + 1) % len(Pl)]
            if (a[0] - u) * (b[0] - u) < 0: c.append(a[1] + (u - a[0]) / (b[0] - a[0]) * (b[1] - a[1]))
        return min(c) if c else None
    us = [i * 0.02 for i in range(5, int(LB / 0.02) - 3)]; vs = [(u, vlow(u)) for u in us]; vs = [(u, v) for u, v in vs if v is not None]
    rec = [(u, v) for u, v in vs if v > 0.06]
    if rec:
        ua, ub = rec[0][0], rec[-1][0]; vc = float(np.median([v for u, v in rec])); print('door recess u %.2f..%.2f ceiling v %.3f' % (ua, ub, vc))
        door = lprism('door', rrect(ua + 0.03, ub - 0.03, -0.34, 0.34, 0.08, 4), vc - 0.02, vc + 0.05)
        lat = lbox('latch', ub - 0.30, ub - 0.06, vc - 0.07, vc + 0.05, -0.15, 0.15)
        boolean(door, lat, 'UNION'); clean(door); triangulate(door); bevel(door, 0.012, 1, 35); finish_normals(door)
        door.data.materials.append(material('polyMatte', (0.085, 0.085, 0.09), 0.0, 0.9))
        parts.append(door)
print('TRIS', sum(tris(o) for o in parts), ' '.join('%s %d' % (o.name, tris(o)) for o in parts))
export_glb(out, parts)
