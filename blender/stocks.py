"""v32 stock detail pass (Blender GLBs for the app's stock group). Silhouette + through-holes traced from maker/retailer side photos
(blender/stocks_trace.py -> blender/stocks_profile.json); every other feature is read off an inch-grid of the same photo (approx).
Frame = the app's stock group: +x forward, tube axis y 0 (the procedural tube stays in models.js), closed-top stock top y +0.714.
Baked at the app's single fixed position: carbine stocks front at x -2.55 (as the MOE SL), rifle-tube stocks (PRS, A2) behind the castle nut at -0.66.
No logos or marks.  Usage: blender -b --python blender/stocks.py -- out.glb <ctr|str|slk|mod0|mod3|sls|prs|a2> [render_dir]"""
import sys, json, math, os
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
from bmg import _obj
a = sys.argv[sys.argv.index('--') + 1:]; OUTF, VAR = a[0], a[1]; RDIR = a[2] if len(a) > 2 else None
D = json.load(open(__file__.rsplit('/', 1)[0] + '/stocks_profile.json'))[VAR]
reset()
TOP = 0.714
def tri(ob, split=False):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    if split:
        le = [e for e in bm.edges if e.calc_length() > 0.9]
        bmesh.ops.subdivide_edges(bm, edges=le, cuts=2, use_grid_fill=True, use_single_edge=False); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.to_mesh(ob.data); bm.free()
def tp(name, poly, z0, z1):
    o = prism(name, [tuple(p) for p in poly], z0, z1); tri(o); return o
def rdp(pts, eps):
    if len(pts) < 3: return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1e-9
    d = [abs(dy * (p[0] - x0) - dx * (p[1] - y0)) / L for p in pts[1:-1]]; m = max(d); i = d.index(m) + 1
    if m <= eps: return [pts[0], pts[-1]]
    return rdp(pts[:i + 1], eps)[:-1] + rdp(pts[i:], eps)
def simp(poly, eps=0.025):
    p = [tuple(q) for q in poly]; h = len(p) // 2
    return rdp(p[:h + 1], eps)[:-1] + rdp(p[h:] + [p[0]], eps)[:-1]
def stad(x0, y0, x1, y1, w, n=8):
    """slot polygon between two centres, width w"""
    ang = math.atan2(y1 - y0, x1 - x0); r = w / 2; pts = []
    for cx, cy, s in ((x1, y1, 0.0), (x0, y0, math.pi)):
        for i in range(n + 1):
            t = ang + s - math.pi / 2 + math.pi * i / n; pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts
def rear_x(poly, y):
    """left-most x of the outline at height y"""
    xs = []
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1: xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return min(xs) if xs else None
def front_x(poly, y):
    xs = []
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1: xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return max(xs) if xs else None
POLY = lambda c: c   # (names)
MATS = {}
def mat(n):
    if n not in MATS:
        MATS[n] = material(n, {'polymer': (0.075, 0.076, 0.08), 'rubber': (0.035, 0.035, 0.037), 'steel': (0.5, 0.5, 0.52), 'knob': (0.06, 0.06, 0.065)}[n],
                           {'polymer': 0.0, 'rubber': 0.0, 'steel': 0.9, 'knob': 0.55}[n], {'polymer': 0.62, 'rubber': 0.85, 'steel': 0.35, 'knob': 0.42}[n])
    return MATS[n]
def drop_slivers(ob, amin=1e-7):
    bm = bmesh.new(); bm.from_mesh(ob.data); bad = [f for f in bm.faces if f.calc_area() < amin]
    bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(ob.data); bm.free()
def finish(ob, m, bev=0.03):
    clean(ob); tri(ob)
    if bev: bevel(ob, bev, 2, 35)
    finish_normals(ob); drop_slivers(ob); ob.data.materials.append(mat(m)); return ob
def sym(f):
    """build on the +z side, return objects for both sides (f(s) with s=+1/-1)"""
    return [f(1), f(-1)]
def lever(pv, tip, w0, w1, z0, z1, nrib=0, tab=0.9, tabw=None):
    """arm from pivot to tip (side plane), thumb tab at the tip, optional serrations; z0..z1 thickness (either sign)"""
    ang = math.atan2(tip[1] - pv[1], tip[0] - pv[0]); L = math.hypot(tip[0] - pv[0], tip[1] - pv[1]); ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
    def arm(t0, t1, wa, wb): return [(pv[0] + ux * t0 + nx * wa, pv[1] + uy * t0 + ny * wa), (pv[0] + ux * t1 + nx * wb, pv[1] + uy * t1 + ny * wb),
                                     (pv[0] + ux * t1 - nx * wb, pv[1] + uy * t1 - ny * wb), (pv[0] + ux * t0 - nx * wa, pv[1] + uy * t0 - ny * wa)]
    zl, zh = min(z0, z1), max(z0, z1); tabw = tabw or w1 * 1.35
    o = prism('lev', arm(0.0, L - tab, w0, w1), zl, zh)
    boolean(o, prism('tab', arm(L - tab - 0.02, L, tabw, tabw * 0.95), zl - 0.02, zh), 'UNION')
    for i in range(nrib):
        t = L - tab * 0.85 + i * (tab * 0.85 / max(nrib, 1))
        boolean(o, prism('rb%d' % i, arm(t, t + tab * 0.4 / max(nrib, 1), tabw + 0.03, tabw + 0.03), zh, zh + 0.045) if zl > 0 else prism('rb%d' % i, arm(t, t + tab * 0.4 / max(nrib, 1), tabw + 0.03, tabw + 0.03), zl - 0.045, zl), 'UNION')
    return o
def qdring(x, y, rin, rout, zin, zout, s):
    """steel QD socket ring on side s (z from zin out to zout)"""
    prof = [(s * zin, rin), (s * zin, rout), (s * zout, rout), (s * zout, rin)]
    bm = bmesh.new(); rings = []; segs = 28
    for k in range(segs):
        t = 2 * math.pi * k / segs; rings.append([bm.verts.new(V(x + r * math.cos(t), y + r * math.sin(t), z)) for z, r in prof])
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(len(prof)):
            m_ = (j + 1) % len(prof); bm.faces.new([a_[j], a_[m_], b_[m_], b_[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = _obj('qd', bm)
    for p_ in o.data.polygons: p_.use_smooth = True
    return o
def teeth(poly, y0, y1, pitch, depth, hw, h=0.07, zc=0.0):
    """horizontal rib teeth on the rear face (follows the traced rear edge), joined (overlapping) boxes"""
    objs = []; y = y0
    while y < y1:
        rx = rear_x(poly, y)
        if rx is not None: objs.append(box('t', rx - depth, rx + 0.06, y - h / 2, y + h / 2, zc - hw, zc + hw))
        y += pitch
    return join(objs) if objs else None
def chevrons(poly, y0, y1, pitch, depth, hw, h=0.07, lean=0.4):
    """V-pattern ribs on the rear face: each arm runs from the centre line out to +-hw rising by lean*|z| (point at the centre, as the Mod 3 photo)"""
    objs = []; y = y0
    while y < y1:
        rx = rear_x(poly, y)
        if rx is not None:
            for s_ in (1, -1):
                sec = [(0.0, y - h / 2), (s_ * hw, y - h / 2 + lean * hw), (s_ * hw, y + h / 2 + lean * hw), (0.0, y + h / 2)]
                objs.append(xprism('c', sec, rx - depth, rx + 0.06))
        y += pitch
    return join(objs) if objs else None
def sec_round(hs, ledge, topy=TOP, cr=0.28):
    return [(-hs + cr, topy + 0.1), (hs - cr, topy + 0.1), (hs, topy - 0.2), (hs, ledge + 0.28), (hs - 0.26, ledge - 0.02), (-hs + 0.26, ledge - 0.02), (-hs, ledge + 0.28), (-hs, topy - 0.2)]
def sec_arc(hs, ledge, topy, cr, n=5):
    """shroud section (z, y) with true round top corners (v33 Mod 0)"""
    P = []
    for sgn in (-1, 1):
        for i in range(n + 1):
            t = (math.pi / 2) * (i / n) if sgn == -1 else (math.pi / 2) * (1 - i / n)
            P.append((sgn * (hs - cr + cr * math.cos(t)) if sgn == 1 else -(hs - cr + cr * math.cos(t)), topy - cr + cr * math.sin(t)))
    # left arc runs from the left side up to the top, right arc from the top down the right side; then the chamfered bottom
    L = [(-(hs - cr + cr * math.cos(math.pi / 2 * (1 - i / n))), topy - cr + cr * math.sin(math.pi / 2 * (1 - i / n))) for i in range(n + 1)][::-1]
    R = [((hs - cr + cr * math.cos(math.pi / 2 * (1 - i / n))), topy - cr + cr * math.sin(math.pi / 2 * (1 - i / n))) for i in range(n + 1)]
    return L[::-1][::-1] + R + [(hs, ledge + 0.28), (hs - 0.26, ledge - 0.02), (-hs + 0.26, ledge - 0.02), (-hs, ledge + 0.28)]
def sec_bulge(hs, hb, ya, ledge, topy, cr, n=5, m=6):
    """v34 Mod 0 shroud section (z, y): convex side, widest (hs) at y=ya, easing back to hb above and below, round top corners"""
    ylo, yhi = ledge + 0.28, topy - cr
    def hw(y):
        u = (y - ya) / (yhi - ya) if y >= ya else (ya - y) / (ya - ylo)
        return hb + (hs - hb) * math.cos(math.pi / 2 * min(1.0, abs(u)))
    ys = [yhi - (yhi - ylo) * i / m for i in range(m + 1)]            # top -> bottom
    ys = sorted(set(ys + [ya]), reverse=True)
    left = [(-hb + cr * (1 - math.cos(math.pi / 2 * i / n)) * 0 - cr * (math.cos(math.pi / 2 * i / n) - 1) * 0, 0) for i in range(0)]
    arcL = [(-(hb - cr + cr * math.cos(math.pi / 2 * (1 - i / n))), topy - cr + cr * math.sin(math.pi / 2 * (1 - i / n))) for i in range(n + 1)]   # side -> top
    arcL = [(-(hb - cr + cr * math.cos(t)), topy - cr + cr * math.sin(t)) for t in [math.pi / 2 * i / n for i in range(n + 1)]]
    arcR = [((hb - cr + cr * math.cos(t)), topy - cr + cr * math.sin(t)) for t in [math.pi / 2 * (1 - i / n) for i in range(n + 1)]]            # top -> side
    right = [(hw(y), y) for y in ys[1:]]                              # down the right side (first point is the arc end)
    bot = [(hb, ylo), (hb - 0.26, ledge - 0.02), (-(hb - 0.26), ledge - 0.02), (-hb, ylo)]
    leftup = [(-hw(y), y) for y in reversed(ys[1:-1])]
    return arcL + arcR + right[:-1] + bot + leftup
parts = []   # (obj) with material appended by finish()
def add(o): parts.append(o); return o

outer = simp(D['outer'], 0.05 if VAR == 'mod0' else 0.025); holes = [simp(h, 0.012) for h in D['holes']]
xmin = min(p[0] for p in outer)
bore = lambda x_rear: cyl('bore', ((0.3 + x_rear) / 2, 0, 0), 'x', 0.60, 0.3 - x_rear, 40)

def carbine_body(HS, HF, HW, ledge, padlen, extra_cuts=(), frame_poly=None, shroud_poly=None, round_cr=0.28, pocket=None, arc=None):
    """shroud (wide, rounded, over the tube) + frame (narrow, full outline) + butt pad slice returned separately"""
    sh = tp('shroud', shroud_poly or outer, -HS, HS)
    boolean(sh, box('lo', -14, 2, -9, ledge, -3, 3), 'DIFFERENCE')
    if arc:   # (top y at x=0, shear per inch toward the rear): rounded top corners on a slightly rising top line
        sx = xprism('sec', sec_bulge(HS, arc[2][1], arc[2][0], ledge, arc[0], round_cr) if len(arc) > 2 else sec_arc(HS, ledge, arc[0], round_cr), -14, 2)
        for v in sx.data.vertices:
            w = min(1.0, max(0.0, (v.co.z - (ledge + 0.28)) / (arc[0] - (ledge + 0.28))))
            v.co.z += arc[1] * (-v.co.x) * w
        boolean(sh, sx, 'INTERSECT')
    else: boolean(sh, xprism('sec', sec_round(HS, ledge, cr=round_cr), -14, 2), 'INTERSECT')
    fr = tp('frame', frame_poly or outer, -HF, HF)
    boolean(fr, box('fh', -14, 2, ledge + 0.08, 4, -3, 3), 'DIFFERENCE')
    boolean(sh, fr, 'UNION'); body = sh
    cuts = [tp('c_h%d' % i, h, -3, 3) for i, h in enumerate(holes)] + [bore(xmin + padlen + 0.2)] + list(extra_cuts)
    boolean(body, cuts, 'DIFFERENCE')
    # butt pad slice (own object): full width, rear padlen of the outline, tube cavity cut
    pad = tp('pad', outer, -HW, HW); boolean(pad, box('pk', xmin + padlen, 5, -9, 9, -3, 3), 'DIFFERENCE')
    boolean(pad, [tp('c_h%d' % i, h, -3, 3) for i, h in enumerate(holes) if min(p[0] for p in h) < xmin + padlen + 0.1], 'DIFFERENCE')
    boolean(body, box('pk2', -14, xmin + padlen - 0.02, -9, 9, -3, 3), 'DIFFERENCE')
    return body, pad

# =============================== variants ===============================
body = pad = None; FRONT = -2.55; FRONTX = 0.0; bodyobjs = []; padobjs = []; steel = []; knobs = []
def qdcup(body, x, y, rb, rh, zf, rin, rout, h=0.14, bh=0.12):
    """raised boss with a bore (blind cup) on both sides at wall face zf + steel socket ring"""
    for s_ in (1, -1):
        bs = cyl('boss', (x, y, s_ * (zf + bh / 2 - 0.04)), 'z', rb, bh, 28); boolean(bs, cyl('bb', (x, y, 0), 'z', rh, 3, 24), 'DIFFERENCE'); boolean(body, bs, 'UNION')
        steel.append(qdring(x, y, rin, rout, zf, zf + h, s_))
def housing(body, poly, hw, rear=-3):
    h = tp('hous', poly, -hw, hw); boolean(h, bore(rear), 'DIFFERENCE'); boolean(body, h, 'UNION')
def thin(poly, zc=0.15):      # cut the sides off a traced lever arm so only a centre bar is left
    return [tp('lv1', poly, zc, 3), tp('lv2', poly, -3, -zc)]
def recess(poly, zf, d=0.05):  # shallow panel recess on both faces at wall face zf
    return [tp('rc1', poly, zf - d, 3), tp('rc2', poly, -3, -(zf - d))]
def ribs_diag(p0, p1, n, ln, w, z0, z1, mirror=True):
    """thin hatch ribs across a diagonal band p0 -> p1 (perpendicular strokes of length ln, width w)"""
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L; nx, ny = -uy, ux; objs = []
    for i in range(n):
        c = (p0[0] + ux * L * (i + 0.5) / n, p0[1] + uy * L * (i + 0.5) / n)
        poly = [(c[0] - nx * ln / 2 - ux * w / 2, c[1] - ny * ln / 2 - uy * w / 2), (c[0] + nx * ln / 2 - ux * w / 2, c[1] + ny * ln / 2 - uy * w / 2),
                (c[0] + nx * ln / 2 + ux * w / 2, c[1] + ny * ln / 2 + uy * w / 2), (c[0] - nx * ln / 2 + ux * w / 2, c[1] - ny * ln / 2 + uy * w / 2)]
        for s_ in ((1, -1) if mirror else (1,)): objs.append(prism('r', poly, min(s_ * z0, s_ * z1), max(s_ * z0, s_ * z1)))
    return objs
def storage_tubes(xr0, xr1, yc, r, zc, plug=None):
    """two side storage tubes along x (+ rubber plug boxes at the rear)"""
    ob = []
    for s_ in (1, -1):
        ob.append(cyl('tube', ((xr0 + xr1) / 2, yc, s_ * zc), 'x', r, xr1 - xr0, 28))
    return ob

if VAR == 'ctr':
    HS, HF, HW = 0.80, 0.34, 0.85; ledge = -0.95
    LEV = [(-2.8, -0.97), (-4.2, -1.12), (-4.72, -1.28), (-4.72, -1.52), (-4.25, -1.56), (-2.9, -1.2)]       # the traced arm in the opening: thinned to a centre bar
    recA = stad(-2.3, -0.36, -1.15, -0.36, 0.24)                                                              # dark recess slot (forward), not through
    body, pad = carbine_body(HS, HF, HW, ledge, 0.30, thin(LEV) + recess(recA, HS, 0.10))
    housing(body, [(-2.5, -0.6), (-0.04, -0.6), (-0.04, -1.45), (-2.5, -2.45)], HS - 0.06)                      # friction-lock housing
    qdcup(body, -5.5, -1.25, 0.34, 0.16, HF, 0.16, 0.24)
    for s_ in (1, -1): bodyobjs.append(lever((-2.95, -0.97), (-4.7, -1.42), 0.12, 0.12, s_ * 0.14, s_ * 0.2, nrib=6, tab=0.8))
elif VAR == 'str':
    HS, HF, HW = 0.80, 0.34, 0.85; ledge = -1.0
    LEV = [(-3.0, -1.12), (-4.0, -1.3), (-4.72, -1.58), (-4.7, -1.96), (-4.3, -1.98), (-3.6, -1.72), (-3.0, -1.5)]
    body, pad = carbine_body(HS, HF, HW, ledge, 0.30, thin(LEV))
    housing(body, [(-2.45, -1.0), (-0.05, -1.0), (-0.05, -1.35), (-2.4, -2.6)], HS - 0.06)
    qdcup(body, -6.45, -1.4, 0.34, 0.17, HF, 0.17, 0.27)
    for s_ in (1, -1): bodyobjs.append(lever((-3.1, -1.14), (-4.55, -1.8), 0.12, 0.12, s_ * 0.14, s_ * 0.2, nrib=6, tab=0.75))
    bodyobjs += storage_tubes(-6.2, -0.45, -0.6, 0.44, 0.86)                                                    # waterproof battery tubes (max width 2.6 in published)
    for s_ in (1, -1): bodyobjs.append(box('plug', -6.95, -6.1, -1.15, -0.15, min(s_ * 0.45, s_ * 1.3), max(s_ * 0.45, s_ * 1.3)))
elif VAR == 'slk':
    HS, HF, HW = 0.76, 0.50, 0.85; ledge = -0.78
    PANEL = [(-6.05, -0.92), (-0.5, -0.92), (-0.5, -1.62), (-3.5, -2.0), (-4.4, -2.3), (-5.8, -3.45), (-6.05, -3.45)]
    body, pad = carbine_body(HS, HF, HW, ledge, 0.40, recess(PANEL, HF, 0.05))
    for s_ in (1, -1):
        bodyobjs.append(lever((-3.1, -1.2), (-5.25, -1.45), 0.11, 0.12, s_ * (HF - 0.05), s_ * (HF + 0.1), nrib=7, tab=1.0))
        bodyobjs.append(tp('cap', [(-3.3, -0.8), (-2.65, -0.8), (-2.45, -1.12), (-3.4, -1.28)], min(s_ * (HF - 0.05), s_ * (HF + 0.17)), max(s_ * (HF - 0.05), s_ * (HF + 0.17))))
    t = teeth(outer, -3.4, 0.55, 0.17, 0.05, HW - 0.06)
    if t: padobjs.append(t)
elif VAR == 'mod0':
    # v34: Chad's mark-up of the reference. RED = deep pockets with sharp walls (QD/sling pocket above the strut; the triangle between strut and pad), strut + frame stay at full surface.
    # BLUE = convex side of the upper body, widest on a horizontal line about mid-height (green), easing back above and below. Depths/bulge are rough estimates (approx).
    HS, HF, HW = 0.835, 0.68, 0.835; ledge = -0.98; FL = 0.28          # FL = pocket floor half-width (pocket depth HF - FL = 0.40)
    POCK1 = [(-6.0, ledge + 0.02), (-4.2, ledge + 0.02), (-4.2, -1.55), (-6.0, -1.55)]
    POCK2 = [(-5.98, -1.95), (-4.85, -1.97), (-5.98, -3.27)]
    body, pad = carbine_body(HS, HF, HW, ledge, 0.38, [cyl('sc', (-2.82, -1.28, 0), 'z', 0.06, 3, 12)] + recess(POCK1, HF, HF - FL) + recess(POCK2, HF, HF - FL), round_cr=0.40, arc=(0.78, 0.042, (-0.2, 0.69)))
    lo = tp('lower', outer, -0.74, 0.74); boolean(lo, box('lk', -4.15, 2, -9, ledge + 0.1, -3, 3), 'INTERSECT'); boolean(lo, bore(-4.2), 'DIFFERENCE'); boolean(body, lo, 'UNION')   # lower latch housing
    qdcup(body, -5.15, -1.25, 0.30, 0.14, FL, 0.14, 0.22, h=0.30, bh=0.30)
    for s_ in (1, -1): steel.append(tp('latch', [(-4.62, -1.86), (-4.3, -1.84), (-4.28, -2.1), (-4.5, -2.14)], min(s_ * 0.55, s_ * 0.66), max(s_ * 0.55, s_ * 0.66)))   # latch release tab
elif VAR == 'mod3':
    HS, HF, HW = 0.82, 0.62, 0.85; ledge = -1.0
    CH = [(-6.4, -0.46), (-0.55, -0.46), (-0.55, -0.95), (-6.4, -0.95)]
    TRI = [(-5.5, -2.05), (-3.75, -2.05), (-5.5, -3.7)]
    body, pad = carbine_body(HS, HF, HW, ledge, 0.35, recess(CH, HS, 0.09) + recess(TRI, HF, 0.04))
    rb = []
    for i in range(7): xi = -5.95 + 0.79 * i; rb += [box('rib', xi - 0.05, xi + 0.05, -0.9, -0.52, s_ * (HS - 0.11) if s_ > 0 else -(HS - 0.02), (HS - 0.02) if s_ > 0 else -(HS - 0.11)) for s_ in (1, -1)]
    rb += [box('blk', -2.7, -2.05, -0.92, -0.5, s_ * (HS - 0.11) if s_ > 0 else -(HS - 0.02), (HS - 0.02) if s_ > 0 else -(HS - 0.11)) for s_ in (1, -1)]
    bodyobjs += rb
    LP = [(-4.5, -1.72), (-3.5, -1.5), (-2.5, -1.33), (-2.0, -1.4), (-2.0, -2.0), (-4.4, -2.0)]
    for s_ in (1, -1): bodyobjs.append(tp('lever', LP, min(s_ * (HF - 0.03), s_ * (HF + 0.2)), max(s_ * (HF - 0.03), s_ * (HF + 0.2))))
    c = chevrons(outer, -4.0, 0.5, 0.2, 0.045, HW - 0.1)
    if c: padobjs.append(c)
elif VAR == 'sls':
    HS, HF, HW = 0.72, 0.50, 0.80; ledge = -1.5
    PANEL = [(-6.7, -1.75), (-4.2, -1.8), (-3.9, -2.15), (-5.5, -4.3), (-6.7, -4.3)]
    body, pad = carbine_body(HS, HF, HW, ledge, 0.30, recess(PANEL, HF, 0.05))
    qdcup(body, -5.77, -2.28, 0.33, 0.15, HF, 0.15, 0.26)
    bodyobjs += storage_tubes(-6.1, -0.5, -0.93, 0.48, 0.72)
    for s_ in (1, -1):
        padobjs.append(box('plug', -7.05, -6.0, -1.5, -0.2, min(s_ * 0.3, s_ * 1.2), max(s_ * 0.3, s_ * 1.2)))
        bodyobjs.append(lever((-3.45, -1.8), (-2.55, -2.05), 0.1, 0.1, s_ * (HF - 0.05), s_ * (HF + 0.1), nrib=5, tab=0.6))
    t = teeth(outer, -4.2, 0.4, 0.16, 0.05, HW - 0.06)
    if t: padobjs.append(t)
elif VAR == 'prs':
    CONT = 3.5; FRONTX = CONT; FRONT = -0.66; GAP_SHIFT = -0.2                  # front extrapolated (photo cropped); pad at mid travel (photo gap 0.5 -> 0.7 in)
    po = simp(D['outer'], 0.03); ext = [(CONT, po[0][1])] + po + [(CONT, -1.0)]
    mk = lambda nm, z0, z1: tp(nm, ext, z0, z1)
    body = mk('body', -0.85, 0.85); boolean(body, box('bk', -5.56, 9, -9, 0.85, -3, 3), 'INTERSECT')
    riser = mk('riser', -0.70, 0.70); boolean(riser, box('rk', -5.56, 9, 0.8, 5, -3, 3), 'INTERSECT'); boolean(body, riser, 'UNION')
    cuts = [box('m%d' % i, x0, x0 + 0.95, -4.5, -4.12, -0.13, 0.13) for i, x0 in enumerate((-4.9, -3.7, -2.5, -1.3))]       # bottom M-LOK slots (approx)
    cuts += recess([(-3.55, -1.98), (-1.15, -1.98), (-1.15, -2.82), (-3.55, -2.82)], 0.85, 0.05) + recess([(-4.95, -0.85), (-4.5, -0.85), (-4.5, -2.15), (-4.95, -2.15)], 0.85, 0.05)
    boolean(body, cuts, 'DIFFERENCE'); boolean(body, bore(-9.8) if False else cyl('bore', (-3.0, 0, 0), 'x', 0.62, 7.0, 40), 'DIFFERENCE')
    pb = mk('pad', -0.88, 0.88); boolean(pb, box('pk', -9, -6.09, -9, 9, -3, 3), 'INTERSECT')
    for v in pb.data.vertices: v.co.x += GAP_SHIFT
    pad = pb
    for s_ in (1, -1):
        for yr in (-1.55, -3.0): steel.append(cyl('rod', (-5.9 + GAP_SHIFT * 0.5, yr, s_ * 0.45), 'x', 0.12, 2.4 + 0.0, 20))
        knobs.append(cyl('kn1', (-4.75, -1.45, s_ * 0.93), 'z', 0.42, 0.16, 32)); knobs.append(cyl('kn2', (-2.6, -2.4, s_ * 0.93), 'z', 0.47, 0.16, 32))
        steel.append(qdring(-5.4, -0.75, 0.07, 0.15, 0.85, 0.98, s_)); steel.append(qdring(-5.4, -3.0, 0.07, 0.15, 0.85, 0.98, s_))
    t = teeth([(x + GAP_SHIFT, y) for x, y in po], -4.0, 0.7, 0.2, 0.05, 0.8)
    if t: padobjs.append(t)
elif VAR == 'a2':
    FRONT = -0.66; FRONTX = 0.0
    HS = 0.95
    body = tp('body', outer, -HS, HS); boolean(body, box('hk', -14, 2, -4.3, 4, -3, 3), 'INTERSECT')
    boolean(body, xprism('sec', sec_round(HS, -4.8, cr=0.3), -14, 2), 'INTERSECT')
    boolean(body, cyl('bore', (-4.5, 0, 0), 'x', 0.62, 9.0, 40), 'DIFFERENCE')
    pad = tp('pad', outer, -HS - 0.01, HS + 0.01); boolean(pad, box('pk', xmin + 0.5, 5, -9, 9, -3, 3), 'DIFFERENCE'); boolean(pad, box('hk2', -14, 2, -4.3, 4, -3, 3), 'INTERSECT')
    boolean(body, box('pk2', -14, xmin + 0.48, -9, 9, -3, 3), 'DIFFERENCE')
    steel.append(cyl('stud', (-9.1, -4.35, 0), 'y', 0.07, 0.3, 14)); steel.append(cyl('loop', (-9.1, -4.55, 0), 'x', 0.12, 0.05, 20))
    t = teeth(outer, -4.1, 0.5, 0.17, 0.045, HS - 0.08)
    if t: padobjs.append(t)
if body is None: raise SystemExit('variant not built: ' + VAR)
# =============================== finish + export + preview ===============================
def build_all():
    out = []
    body.name = 'stock_body'; finish(body, 'polymer', 0.08 if VAR == 'mod0' else 0.03); out.append(body)
    if pad: finish(pad, 'rubber', 0.03); out.append(pad)
    if bodyobjs:
        b2 = join(bodyobjs); finish(b2, 'polymer', 0); out.append(b2)
    if padobjs:
        p2 = join(padobjs); finish(p2, 'rubber', 0); out.append(p2)
    if steel:
        st = join(steel); st.name = 'steel'; st.data.materials.append(mat('steel')); out.append(st)
    if knobs:
        kn = join(knobs); finish(kn, 'knob', 0.012); out.append(kn)
    return out
parts = build_all()
for o in parts:
    for ob in [o]: ob.location.x += 0   # (baked below)
SHIFT = FRONT - FRONTX
for o in parts:
    for v in o.data.vertices: v.co.x += SHIFT
print('TRIS', sum(tris(o) for o in parts), ' '.join('%s %d' % (o.name, tris(o)) for o in parts))
export_glb(OUTF, parts); print('WROTE', OUTF)
if RDIR:
    import math as _m
    from mathutils import Vector
    COLS = {'polymer': (0.2, 0.2, 0.21), 'rubber': (0.06, 0.06, 0.06), 'steel': (0.7, 0.7, 0.72), 'knob': (0.12, 0.12, 0.13)}
    for o in parts:
        o.color = (*COLS[o.data.materials[0].name], 1)
    # preview tube (r .574, rear -7.1)
    TL = 9.8 if VAR in ('prs', 'a2') else 7.1; t = lathe_x('tube', [(-TL, 0.0), (-TL, 0.585), (-0.35, 0.585), (-0.35, 0.0)], 40); t.color = (0.1, 0.1, 0.11, 1)
    n = lathe_x('nut', [(-0.62, 0.0), (-0.62, 0.78), (-0.22, 0.78), (-0.22, 0.0)], 40); n.color = (0.4, 0.4, 0.42, 1)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sc.view_settings.view_transform = 'Standard'
    sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.8
    sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1); sh.show_shadows = False; sc.display.render_aa = '8'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    def shot(nm, az, el, W, H, ppi, tx, ty):
        a_, e_ = _m.radians(az), _m.radians(el); dd = Vector((_m.cos(e_) * _m.cos(a_), _m.sin(e_), _m.cos(e_) * _m.sin(a_)))
        T = Vector((tx, ty, 0)); cam.location = V(*(T + dd * 30)); cam.rotation_euler = (V(*T) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = W / ppi; cam.data.clip_end = 100; sc.render.resolution_x = W; sc.render.resolution_y = H
        sc.render.filepath = '%s/%s_%s.png' % (RDIR, VAR, nm); bpy.ops.render.render(write_still=True)
    cx = (-2.55 - 4.5) if VAR not in ('prs', 'a2') else -6.8
    shot('side', 90, 0, 1500, 700, 115, cx, -1.95); shot('q', 128, 20, 1200, 800, 100, cx, -1.9); shot('qf', 55, 18, 1200, 800, 100, cx, -1.9)
