"""v21 scope ring mounts in Blender, app frame of ringMount(): x along the rail (+ toward the muzzle), y = 0 on the rail top,
+z right; ring centres at x = -0.6 / 3.1 (same stations as the procedural mount), tube axis at the published height:
Unity FAST LPVO 2.05 in, Vortex Precision Extended Cantilever 1.574 in (40 mm), KAC 30/34 mm one-piece 1.5 in.
Built as a side-profile web (x-y outline with fillets) intersected with a front-view taper (z-y), plus ring bands, the rail clamp and
hardware. Outlines follow the makers' 3/4 photos (no side drawings published): approx. Materials: body, screw. No text."""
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
STY = {'unity30': ('unity', 30, 2.05), 'pec30': ('pec', 30, 1.574), 'pec34': ('pec', 34, 1.574), 'kac30': ('kac', 30, 1.5), 'kac34': ('kac', 34, 1.5)}
sty, tube, H = STY[VAR]
r = tube / 25.4 / 2; XS = (-0.6, 3.1)
RW = {'unity': 0.55, 'pec': 0.8, 'kac': 0.5}[sty]          # ring width along x
wall = {'unity': 0.17, 'pec': 0.22, 'kac': 0.15}[sty]
ow = r + wall; ry0 = H - ow                                   # ring outer radius, ring bottom
BW = 0.98
def screw_head(c, axis, rr=0.075, ln=0.08):
    s = cyl('sh', c, axis, rr, ln, 20); P(s, 'screw')
def slot(x0, x1, y0, y1, rad):                              # rounded through-window (z), as a cutter
    return prism('w', rounded_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], min(rad, (y1 - y0) / 2 - 0.01, (x1 - x0) / 2 - 0.01), 4), -1.5, 1.5)

# ---------------- rail clamp (all styles) ----------------
if sty == 'kac': b0, b1 = XS[0] - 0.5, XS[1] + 0.5
else: b0, b1 = XS[0] - 0.65, XS[0] + 1.95
clamp = prism('clamp', rounded_poly([(b0, -0.15), (b1, -0.15), (b1, 0.12), (b0, 0.12)], 0.04, 2), -BW / 2, BW / 2)
boolean(clamp, box('railcut', b0 - 0.1, b1 + 0.1, -0.3, 0.0, -0.42, 0.42))           # rides on the rail, jaws down the sides
P(clamp, 'body', 0.025)

# ---------------- side-profile web ----------------
if sty == 'unity':
    WEB = 0.34                                               # half-width of the web at the beam
    prof = [(b0, 0.1), (b1, 0.1), (b1 + 0.45, 0.5), (XS[1] + 0.5, 0.5), (XS[1] + 0.36, ry0 - 0.05), (XS[1] + 0.3, H), (XS[1] - 0.3, H),
            (XS[1] - 0.36, ry0 - 0.05), (XS[1] - 0.9, 0.9), (XS[0] + 0.9, 0.9), (XS[0] + 0.36, ry0 - 0.05), (XS[0] + 0.3, H), (XS[0] - 0.3, H),
            (XS[0] - 0.36, ry0 - 0.05), (b0, 0.7)]
    rad = [0.04, 0.12, 0.25, 0.1, 0.1, 0, 0, 0.1, 0.45, 0.45, 0.1, 0, 0, 0.1, 0.12]
elif sty == 'pec':
    WEB = 0.31
    prof = [(b0, 0.1), (b1, 0.1), (b1 + 0.25, 0.32), (XS[1] + 0.3, 0.32), (XS[1] + 0.55, ry0 - 0.17), (XS[1] + 0.55, ry0 - 0.05),
            (b0 + 0.25, ry0 - 0.05), (b0, 0.55)]
    rad = [0.03, 0.08, 0.12, 0.05, 0.05, 0, 0, 0.05]
else:
    WEB = 0.26
    prof = [(b0, 0.1), (b1, 0.1), (b1, 0.3), (XS[1] + 0.3, 0.3), (XS[1] + 0.2, ry0 + 0.2), (XS[1] - 0.2, ry0 + 0.2), (XS[1] - 0.45, 0.3),
            (XS[0] + 0.45, 0.3), (XS[0] + 0.2, ry0 + 0.2), (XS[0] - 0.2, ry0 + 0.2), (XS[0] - 0.3, 0.3), (b0, 0.3)]
    rad = [0.03, 0.03, 0.05, 0.1, 0, 0, 0.18, 0.18, 0, 0, 0.1, 0.05]
web = prism('web', rounded_poly(prof, rad, 5), -1.2, 1.2)
# front-view taper: narrow web at the beam, flaring out to the ring width at the ring bottom (towers), chamfered at the base
fz = {'unity': ow - 0.2, 'pec': WEB, 'kac': ow - 0.25}[sty]; FL = {'unity': 0.75, 'pec': 0.3, 'kac': 0.35}[sty]
sec = [(-WEB + 0.06, -0.2), (WEB - 0.06, -0.2), (WEB, 0.18), (WEB, max(0.3, ry0 - FL)), (fz, ry0 + 0.02), (fz, H + 2), (-fz, H + 2), (-fz, ry0 + 0.02),
       (-WEB, max(0.3, ry0 - FL)), (-WEB, 0.18)]
boolean(web, xprism('taper', sec, -3, 6), 'INTERSECT')
boolean(web, [cyl('bore', (x, H, 0), 'x', r, 1.4, 64) for x in XS])
# lightening: windows through the web, side pockets
if sty == 'unity':
    for (x0, x1, y0, y1) in ((-0.05, 0.6, 0.3, 0.72), (0.8, 1.45, 0.3, 0.72), (1.95, 2.5, 0.62, 0.8), (-0.8, -0.4, 0.88, 1.18), (2.9, 3.3, 0.88, 1.18)):
        boolean(web, slot(x0, x1, y0, y1, 0.1))
elif sty == 'pec':
    boolean(web, [prism('pk', rounded_poly([(XS[0] + 0.45, 0.47), (XS[1] - 0.45, 0.47), (XS[1] - 0.45, ry0 - 0.12), (XS[0] + 0.45, ry0 - 0.12)], 0.035, 3),
                        s * 0.23 if s > 0 else -0.6, 0.6 if s > 0 else -0.23) for s in (1, -1)])
    boolean(web, slot(b1 + 0.45, XS[1] - 0.6, 0.47, 0.6, 0.06))
else:
    boolean(web, slot(XS[0] + 0.55, XS[1] - 0.55, 0.14, 0.24, 0.04))
P(web, 'body', 0.03)

# ---------------- rings ----------------
for x in XS:
    if sty == 'pec':                                         # faceted octagonal block with pronounced chamfers
        c = 0.26; cb = 0.42; y0, y1 = ry0 - 0.12, H + ow
        sec = [(-ow + cb, y0), (ow - cb, y0), (ow, y0 + cb), (ow, y1 - c), (ow - c, y1), (-ow + c, y1), (-ow, y1 - c), (-ow, y0 + cb)]
    elif sty == 'unity':                                      # flat-sided lower half, round cap with faceted ears
        sec = rounded_poly([(-ow + 0.2, ry0), (ow - 0.2, ry0), (ow, H - 0.05), (ow, H + 0.12), (ow - 0.12, H + ow), (-ow + 0.12, H + ow), (-ow, H + 0.12), (-ow, H - 0.05)], [0, 0, 0.1, 0.12, 0.42, 0.42, 0.12, 0.1], 5)
    else:                                                    # KAC: round ring with small screw ears at the split
        sec = [(ow * math.cos(2 * math.pi * i / 48), H + ow * math.sin(2 * math.pi * i / 48)) for i in range(48)]
    ring = xprism('ring', sec, x - RW / 2, x + RW / 2)
    if sty == 'kac':
        boolean(ring, box('ear', x - RW / 2, x + RW / 2, H - 0.2, H + 0.18, -ow - 0.1, ow + 0.1), 'UNION')
    boolean(ring, cyl('tube', (x, H, 0), 'x', r, RW + 0.2, 64))
    for s in (1, -1):                                        # split line: 0.04 gap
        boolean(ring, box('sp', x - RW / 2 - 0.01, x + RW / 2 + 0.01, H - 0.02, H + 0.02, r - 0.02 if s > 0 else -ow - 0.2, ow + 0.2 if s > 0 else -(r - 0.02)))
    zc = r + (wall + (0.1 if sty == 'kac' else 0)) * 0.55
    if sty == 'unity':                                       # cap screws enter the side facets just above the split
        for s in (1, -1):
            for dx in (-0.13, 0.13):
                boolean(ring, cyl('cb', (x + dx, H + 0.16, s * (ow + 0.1)), 'z', 0.065, 0.36, 20))
                sh = cyl('sh', (x + dx, H + 0.16, s * (ow - 0.1)), 'z', 0.06, 0.12, 20)
                boolean(sh, cyl('hx', (x + dx, H + 0.16, s * (ow - 0.04)), 'z', 0.03, 0.06, 6)); P(sh, 'screw')
    for s in ((1, -1) if sty != 'unity' else ()):            # cap screws: counterbored, hex socket heads
        for dx in ((-RW / 4, RW / 4) if RW > 0.52 else (0.0,)):
            boolean(ring, cyl('cb', (x + dx, H + 0.75, s * zc), 'y', 0.07, 1.1, 20))
            sh = cyl('sh', (x + dx, H + 0.12, s * zc), 'y', 0.065, 0.2, 20)
            boolean(sh, cyl('hx', (x + dx, H + 0.22, s * zc), 'y', 0.032, 0.08, 6)); P(sh, 'screw')
    P(ring, 'body', 0.03)

# ---------------- hardware ----------------
if sty == 'kac':                                             # two round knurled thumb nuts on the left, flat bolt heads on the right
    for x in XS:
        k = cyl('kn', (x, -0.02, -BW / 2 - 0.2), 'z', 0.2, 0.2, 40)
        boolean(k, [cyl('g', (x + 0.215 * math.cos(2 * math.pi * i / 16), -0.02 + 0.215 * math.sin(2 * math.pi * i / 16), -BW / 2 - 0.2), 'z', 0.035, 0.3, 10) for i in range(16)])
        P(k, 'screw', 0.015)
        P(cyl('st', (x, -0.02, -BW / 2 - 0.06), 'z', 0.09, 0.12, 20), 'screw')
        P(cyl('bh', (x, -0.02, BW / 2 + 0.03), 'z', 0.13, 0.06, 6), 'screw')
else:                                                        # clamp-bar cross screws on the right, nuts on the left
    for x in ((b0 + 0.35, (b0 + b1) / 2, b1 - 0.35) if sty == 'unity' else (b0 + 0.5, b1 - 0.5)):
        sd = -1 if sty == 'unity' else 1
        h = cyl('bh', (x, -0.02, sd * (BW / 2 + 0.04)), 'z', 0.12, 0.08, 24); boolean(h, cyl('hx', (x, -0.02, sd * (BW / 2 + 0.09)), 'z', 0.05, 0.08, 6)); P(h, 'screw')
        P(cyl('bn', (x, -0.02, -sd * (BW / 2 + 0.035)), 'z', 0.11, 0.07, 6), 'screw')
xs = [v.co.x for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  top %.3f  axis %.3f' % (min(xs), max(xs), max(v.co.z for o in parts for v in o.data.vertices), H), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
