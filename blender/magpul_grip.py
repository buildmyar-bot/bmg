"""Magpul MOE (25 deg, 1.2" thick, door in the core) and MOE SL (17 deg, 1.1" thick, open core, pebble texture) AR-15 grips,
real-world inch frame in the app's grip mount frame: origin = grip screw boss, the level top pad bears on the lower's tang (y 0),
body sheared back by the grip angle, front of the top kept behind the trigger guard ears (x <= 0.40) and the top slice narrowed to
1.0" so it stays inside the lower (same seat rules as grip() in models.js). Side profile + height 4.0" from magpul.com specs / photos.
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

# ---------------- variant data (profile in the unsheared frame, top level at y 0) ----------------
GRIP_FRONT, GRIP_TOP_W = 0.40, 1.0
if VAR == 'moe':
    ANG, W = 25.0, 1.18
    # handle ~0.95" front-to-back (narrow waist), flared toe (front lip + rear heel), palm shelf at the top rear, finger-ramp horn at the front top
    FRONT = [(0.62, 0.0), (0.62, -0.3)] + quad((0.62, -0.3), (0.50, -0.8), (0.30, -1.35), 10)[1:] + quad((0.30, -1.35), (0.36, -2.6), (0.52, -3.55), 14)[1:] + [(0.78, -3.88), (0.62, -4.05)]
    REAR = [(-1.08, -4.05), (-1.12, -3.9)] + quad((-1.12, -3.9), (-0.74, -2.0), (-0.66, -1.35), 14)[1:] + quad((-0.66, -1.35), (-0.70, -0.8), (-0.84, -0.45), 6)[1:] + [(-0.86, -0.2), (-0.78, 0.0)]
else:
    ANG, W = 17.0, 1.10
    FRONT = [(0.62, 0.0), (0.62, -0.3)] + quad((0.62, -0.3), (0.50, -0.8), (0.30, -1.35), 10)[1:] + quad((0.30, -1.35), (0.36, -2.6), (0.50, -3.55), 14)[1:] + [(0.72, -3.88), (0.58, -4.05)]
    REAR = [(-1.02, -4.05), (-1.06, -3.9)] + quad((-1.06, -3.9), (-0.72, -2.0), (-0.66, -1.35), 14)[1:] + quad((-0.66, -1.35), (-0.70, -0.8), (-0.84, -0.45), 6)[1:] + [(-0.86, -0.2), (-0.78, 0.0)]
K = math.tan(math.radians(ANG))
sh = lambda x, y: x + min(y, 0) * K
seat = lambda x, y: min(x, GRIP_FRONT - min(y, 0) * K) if y > -0.5 else x
FR = [(seat(x, y), y) for x, y in FRONT]
def xs(chain, y):                     # x of a profile chain at height y (chains run monotonic in y)
    c = sorted(chain, key=lambda p: p[1]); return float(np.interp(y, [p[1] for p in c], [p[0] for p in c]))
fx = lambda y: sh(xs(FR, y), y); rx = lambda y: sh(xs(REAR, y), y)
BOT = -4.05
side_poly = [(sh(x, y), y) for x, y in FR] + [(sh(x, y), y) for x, y in REAR]

# rear-view half width: top slice narrowed to 1.0", full width from y -0.45, tapering 18% toward the toe
def hw(y, extra=0.0):
    topT = min(1.0, GRIP_TOP_W / W)
    t = topT + (1 - topT) * min(1.0, max(0.0, -y) / 0.45) if y > -0.45 else 1.0
    bulge = 1 + 0.0 * math.sin(math.pi * min(1.0, max(0.0, (-y - 0.3) / 3.5)))
    return (W / 2) * t * bulge * (1 - min(0.18, max(0.0, -y - 3.2) * 0.15)) + extra
ys = [0.0, -0.45] + [-0.45 - i * 0.2 for i in range(1, 19)] + [BOT]
ys = sorted(set(round(y, 3) for y in ys if y >= BOT), reverse=True)
def rear_prism(name, extra=0.0):
    sec = [(hw(y, extra), y) for y in ys]; sec = sec + [(-z, y) for z, y in reversed(sec)]
    return xprism(name, [(z, y + (0.3 if y == 0.0 else 0) - (0.3 if y == BOT else 0)) for z, y in sec], -8, 6)

# ---------------- body ----------------
body = tprism('body', side_poly, -2, 2)
boolean(body, rear_prism('rear'), 'INTERSECT')
# tang pocket in the top pad (real grips receive the lower's tang lip)
pk = vprism('c_tang', rrect(-0.48, 0.22, -0.20, 0.20, 0.06, 3), -0.12, 1.0)   # pocket stays inside the tang; bearing rims at z +-0.3 keep y 0 (test-clip seating rays)
cuts = [pk]
cx0, cx1 = sh(-0.52, BOT) + 0.02, sh(0.40, BOT) - 0.02
if VAR == 'sl':
    # open storage core: oval opening in the toe, deep cavity up the handle
    cav = vprism('c_core', rrect(sh(-0.52, BOT + 0.9), sh(0.42, BOT + 0.9), -0.30, 0.30, 0.28, 6), BOT - 0.5, BOT + 1.9)
    cuts.append(cav)
else:
    # core door: shallow recess in the toe, the door plate sits in it
    cuts.append(vprism('c_door', rrect(sh(-0.5, BOT), sh(0.36, BOT), -0.30, 0.30, 0.10, 4), BOT - 0.5, BOT + 0.045))
if VAR == 'moe':
    # vertical-strap grooves: horizontal slots across the rear-strap corners, both sides
    for i in range(22):
        y = -0.95 - i * 0.12
        if y < -3.65: break
        xr = rx(y)
        for s in (1, -1):
            z0 = s * (hw(y) - 0.045); z1 = s * (hw(y) + 0.3)
            cuts.append(box('c_gr', xr + 0.06, xr + 0.46, y - 0.025, y + 0.025, min(z0, z1), max(z0, z1)))
boolean(body, cuts, 'DIFFERENCE')
clean(body); triangulate(body)
bevel(body, 0.20, 3, 35)
finish_normals(body)
body.data.materials.append(material('polymer', (0.075, 0.076, 0.08), 0.0, 0.62))
drop_slivers(body)

# ---------------- texture panels (proud 0.02, gripTex) ----------------
def panel_poly(y0, y1, inf, inr, r=0.22, n=7):
    """Outline between the front and rear strap, inset by inf / inr, rounded ends of radius r."""
    yy = [y0 - (y0 - y1) * i / 24 for i in range(25)]
    def e(y):
        d = min(y0 - y, y - y1); return 0.0 if d >= r else r - math.sqrt(max(r * r - (r - d) ** 2, 0.0))
    left = [(fx(y) - inf - e(y), y) for y in yy]; right = [(rx(y) + inr + e(y), y) for y in reversed(yy)]
    return left + right
panels = []
if VAR == 'moe':
    polys = [panel_poly(-1.12, -3.78, 0.20, 0.42, 0.18)]
else:
    polys = [panel_poly(-0.95, -3.8, 0.17, 0.30, 0.5), panel_poly(-1.2, -3.6, 0.03, 0.03, 0.05)][:1]
    # cross-hatched strips down both straps
    polys.append([(fx(y) - 0.075, y) for y in [-0.9 + i * -0.1 for i in range(30)]] + [(fx(y) - 0.02, y) for y in reversed([-0.9 + i * -0.1 for i in range(30)])])
    polys.append([(rx(y) + 0.02, y) for y in [-0.9 + i * -0.1 for i in range(30)]] + [(rx(y) + 0.1, y) for y in reversed([-0.9 + i * -0.1 for i in range(30)])])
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
# ---------------- MOE core door plate + latch ----------------
if VAR == 'moe':
    door = vprism('door', rrect(sh(-0.49, BOT), sh(0.35, BOT), -0.29, 0.29, 0.09, 4), BOT - 0.0, BOT + 0.045)
    # thumb latch tab at the front of the door
    lat = box('latch', sh(0.20, BOT) - 0.02, sh(0.36, BOT) + 0.02, BOT - 0.03, BOT + 0.06, -0.14, 0.14)
    boolean(door, lat, 'UNION'); clean(door); triangulate(door); bevel(door, 0.012, 1, 35); finish_normals(door)
    door.data.materials.append(material('polyMatte', (0.085, 0.085, 0.09), 0.0, 0.9))
    parts.append(door)
for o in parts: o.name = o.name
print('TRIS', sum(tris(o) for o in parts), ' '.join('%s %d' % (o.name, tris(o)) for o in parts))
export_glb(out, parts)
print('WROTE', out)
