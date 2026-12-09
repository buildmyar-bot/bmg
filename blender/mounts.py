"""v20 scope ring mounts in Blender, app frame of ringMount(): x along the rail (+ toward the muzzle), y = 0 on the rail top,
+z right; ring centres at x = -0.6 / 3.1 (same as the procedural mount, so optics sit where they did), tube axis at the published
height. Unity FAST LPVO 2.05 in (unitytactical.com; < 2.0 W x 5.5 L), Vortex Precision Extended Cantilever 1.574 in (40 mm,
vortexoptics.com), KAC 30/34 mm one-piece 1.5 in (knightarmco.com). Shapes from maker 3/4 photos (no side drawings published):
approx. Deep features: ring split lines, counterbored cap screws, cross bolts, skeleton windows. Materials: body, screw. No text."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'unity30'
reset()
MATS = {}
COL = {'body': (0.06, 0.06, 0.065), 'screw': (0.15, 0.15, 0.16)}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.5, 0.5)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0):
    clean(ob)
    if bev: bevel(ob, bev, 1, 35)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
STY = {'unity30': ('unity', 30, 2.05), 'unity34': ('unity', 34, 2.05), 'pec30': ('pec', 30, 1.574), 'pec34': ('pec', 34, 1.574),
       'kac30': ('kac', 30, 1.5), 'kac34': ('kac', 34, 1.5)}
sty, tube, H = STY[VAR]
r = tube / 25.4 / 2; XS = (-0.6, 3.1)
RW = {'unity': 0.5, 'pec': 0.8, 'kac': 0.6}[sty]          # ring width along x
wall = {'unity': 0.17, 'pec': 0.22, 'kac': 0.17}[sty]
BW = 0.98                                                 # base width across the rail
# ---- rail base + clamp ----
if sty == 'kac': b0, b1 = XS[0] - 0.5, XS[1] + 0.5
else: b0, b1 = XS[0] - 0.6, XS[0] + 1.9
base = box('base', b0, b1, 0.0, 0.3, -BW / 2, BW / 2)
jaws = [box('j', b0, b1, -0.15, 0.05, s * 0.43 if s > 0 else -BW / 2, BW / 2 if s > 0 else -0.43) for s in (1, -1)]
base = join([base] + jaws)
bolts = [b0 + 0.45, (b0 + b1) / 2, b1 - 0.45] if sty == 'unity' else ([XS[0], XS[1]] if sty == 'kac' else [b0 + 0.5, b1 - 0.5])
P(base, 'body', 0.03)
for x in bolts:                                            # cross bolts: head on the right, nut on the left
    P(cyl('bh', (x, -0.06, BW / 2 + 0.05), 'z', 0.12 if sty != 'kac' else 0.22, 0.1, 24), 'screw')
    P(cyl('bn', (x, -0.06, -BW / 2 - 0.04), 'z', 0.11, 0.08, 6), 'screw')
    if sty == 'kac':                                       # big knurled thumb nuts: 16 deep grip flutes
        k = cyl('kn', (x, -0.06, -BW / 2 - 0.2), 'z', 0.24, 0.2, 48)   # thumb nuts on the left (KAC photo)
        boolean(k, [cyl('g', (x + 0.26 * math.cos(2 * math.pi * i / 16), -0.06 + 0.26 * math.sin(2 * math.pi * i / 16), -BW / 2 - 0.2), 'z', 0.04, 0.3, 10) for i in range(16)])
        P(k, 'screw')
# ---- arm (cantilever) / risers ----
ry0 = H - r - wall                                         # ring bottom
if sty != 'kac':                                           # cantilever beam over the rail, both rings stand on it
    by1 = 0.62
    arm = box('arm', XS[0] - RW / 2 - 0.1, XS[1] + RW / 2 + 0.1, 0.25, by1, -0.36, 0.36)
    if sty == 'unity':                                     # skeleton: through-windows + 0.08 side pockets
        for (x0, x1) in ((-0.05, 0.75), (1.0, 1.8), (2.05, 2.6)):
            boolean(arm, prism('w', [(x0, 0.36), (x1, 0.36), (x1, by1 - 0.1), (x0, by1 - 0.1)], -0.5, 0.5))
    else:                                                  # PEC: long lightening pockets on both sides, 0.08 deep
        boolean(arm, [box('pk', XS[0] + 0.35, XS[1] - 0.35, 0.34, by1 - 0.09, s * 0.28 if s > 0 else -0.5, 0.5 if s > 0 else -0.28) for s in (1, -1)])
    P(arm, 'body', 0.02)
    top = by1
else:
    top = 0.3
# ---- rings ----
for x in XS:
    ow = r + wall + 0.04
    if sty == 'pec':                                       # PEC ring block: big corner chamfers (octagonal outline)
        c = 0.26; y0, y1 = ry0, H + r + wall
        sec = [(-ow + c, y0), (ow - c, y0), (ow, y0 + c), (ow, y1 - c), (ow - c, y1), (-ow + c, y1), (-ow, y1 - c), (-ow, y0 + c)]
    else: sec = rrect(-ow, ow, ry0, H + r + wall, ow * 0.85, 6)
    ring = xprism('ring', sec, x - RW / 2, x + RW / 2)
    if ry0 > top - 0.02:                                   # riser down to the beam / base
        rs = box('rs', x - RW / 2, x + RW / 2, top - 0.05, ry0 + 0.3, -ow + 0.14, ow - 0.14)
        if sty == 'unity' and ry0 - top > 0.5: boolean(rs, cyl('lw', (x, (top + ry0) / 2, 0), 'x', min(0.22, (ry0 - top) / 2 - 0.08), RW + 0.2, 32))
        boolean(ring, rs, 'UNION')
    boolean(ring, cyl('tube', (x, H, 0), 'x', r, RW + 0.2, 64))
    for s in (1, -1):                                      # horizontal split line, 0.04 gap, 0.12 deep
        boolean(ring, box('sp', x - RW / 2 - 0.01, x + RW / 2 + 0.01, H - 0.02, H + 0.02, s * (r + 0.02) if s > 0 else -ow - 0.01, ow + 0.01 if s > 0 else -(r + 0.02)))
    for s in (1, -1):                                      # cap screws: counterbores from the top flats
        for dx in ((-RW / 4, RW / 4) if RW > 0.55 else (0.0,)):
            zc = s * (r + wall * 0.55)
            boolean(ring, cyl('cb', (x + dx, H + 0.62, zc), 'y', 0.075, 0.9, 20))
            sh = cyl('sh', (x + dx, H + 0.1, zc), 'y', 0.07, 0.2, 20)
            boolean(sh, cyl('hx', (x + dx, H + 0.2, zc), 'y', 0.035, 0.08, 6))
            P(sh, 'screw')
    P(ring, 'body', 0.02)
xs = [v.co.x for o in parts for v in o.data.vertices]; zs = [v.co.y for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  top %.3f  axis %.3f' % (min(xs), max(xs), max(v.co.z for o in parts for v in o.data.vertices), H), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
