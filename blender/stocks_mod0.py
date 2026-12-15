"""v35 BCM Mod 0 (clean rebuild, mockup). Hand-built smooth silhouette (key points read off the traced grid of the Gun Place studio side photo, no traced
texture teeth), convex upper side (intersection with a bulge section, widest mid-height), deep sharp-walled pockets (QD pocket, triangle behind the strut),
even-width strut, rear pad as a separate rubber piece. No logos, ribs, herringbone or text.  L 6.75 / H 4.9 in approx (retailer copy).
Usage: blender -b --python blender/stocks_mod0.py -- out.glb
Frame = app stock group (+x forward, tube axis y 0), baked at the app's fixed carbine position (front x -2.55)."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
from bmg import _obj
OUTF = sys.argv[sys.argv.index('--') + 1]
reset()
def tri(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP'); bm.to_mesh(ob.data); bm.free()
def drop_slivers(ob, amin=1e-7):
    bm = bmesh.new(); bm.from_mesh(ob.data); bad = [f for f in bm.faces if f.calc_area() < amin]
    bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(ob.data); bm.free()
MATS = {}
def mat(n):
    if n not in MATS:
        MATS[n] = material(n, {'polymer': (0.075, 0.076, 0.08), 'rubber': (0.035, 0.035, 0.037), 'steel': (0.5, 0.5, 0.52)}[n], {'polymer': 0.0, 'rubber': 0.0, 'steel': 0.9}[n], {'polymer': 0.62, 'rubber': 0.85, 'steel': 0.35}[n])
    return MATS[n]
def norms(ob, sharp=38):
    for p in ob.data.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp): e.smooth = False
    bm.to_mesh(ob.data); bm.free()
    m = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 30; m.mode = 'CORNER_ANGLE'; apply_all(ob)
def finish(ob, m, bev=0.0, segs=3):
    clean(ob)
    if bev: bevel(ob, bev, segs, 35)
    tri(ob); norms(ob); drop_slivers(ob); ob.data.materials.append(mat(m)); return ob
def interp(xs, ys, x):
    for i in range(len(xs) - 1):
        if (xs[i] - x) * (xs[i + 1] - x) <= 0:
            t = (x - xs[i]) / ((xs[i + 1] - xs[i]) or 1e-9); return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[0] if x < xs[0] else ys[-1]
def catmull(P, per=5):
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(per):
            t = k / per; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(P[-1])); return out
# ---------------- silhouette (side plane, x back from the front, y from the tube axis; read off the photo grid, approx) ----------------
RS = [(1.05, -6.62), (0.85, -6.74), (0.4, -6.75), (-0.2, -6.69), (-0.8, -6.61), (-1.4, -6.55), (-2.0, -6.50), (-2.6, -6.45), (-3.2, -6.38), (-3.6, -6.30), (-3.84, -6.20)]   # rear edge of the pad (y, x)
RSY = [p[0] for p in RS][::-1]; RSX = [p[1] for p in RS][::-1]
TY = [-3.84, -0.5, 0.0, 1.05]; TH = [0.36, 0.40, 0.46, 0.75]                                                       # pad strip thickness vs y
Fx = lambda y: interp(RSY, RSX, y) + interp(TY, TH, y)                                                              # pad front edge
TOPSP = catmull([(-0.06, 0.78), (-1.5, 0.85), (-3.0, 0.915), (-4.5, 0.96), (-6.0, 0.99)], 3)
BRY = [0.99, 0.4, -0.5, -1.5, -2.5, -3.3, -3.84]
body_pts = [(-0.01, 0.30, 0.20), (-0.02, 0.76, 0.20)] + [(x, y, 0) for x, y in TOPSP[2:-1]] + [(-6.0, 0.99, 0.0)]
body_pts += [(Fx(y) - 0.15, y, 0.0) for y in BRY[1:-1]] + [(Fx(-3.84) - 0.15, -3.84, 0.04), (-5.75, -3.84, 0.10), (-4.55, -2.05, 0.0), (-4.28, -1.92, 0.08),
             (-3.9, -1.80, 0.0), (-2.1, -1.625, 0.0), (-1.1, -1.535, 0.0), (-0.40, -1.22, 0.14), (-0.17, -0.85, 0.12)]
outline = rounded_poly([(p[0], p[1]) for p in body_pts], [p[2] for p in body_pts], 4)
# ---------------- convex upper side (hw(y)): hb at the ledge, widest hs at ya, easing back above (to ~hb at the top) ----------------
LEDGE, YA, HS, HB = -0.98, -0.2, 0.835, 0.69
def hw(y):
    if y <= LEDGE: return HB
    if y <= YA: return HB + (HS - HB) * math.sin(math.pi / 2 * (y - LEDGE) / (YA - LEDGE))
    return HB + (HS - HB) * math.cos(math.pi / 2 * min(1.0, (y - YA) / 1.3))
ys = [-4.2 + i * 0.11 for i in range(int((1.4 + 4.2) / 0.11) + 1)]
sec = [(hw(y), y) for y in ys] + [(-hw(y), y) for y in reversed(ys)]
body = prism('body', outline, -1.0, 1.0); boolean(body, xprism('sec', sec, -9, 1), 'INTERSECT')
bevel(body, 0.14, 3, 35)                                                                                     # molded outer edge round
# ---------------- pockets (deep, sharp walls) ----------------
FL = 0.28                                                                                                    # pocket floor half-width (about 0.42 in below the surface, approx)
def pocket(poly): return [prism('pk1', poly, FL, 3), prism('pk2', poly, -3, -FL)]
P1 = rounded_poly([(-6.02, -0.995), (-4.24, -0.995), (-4.24, -1.52), (-6.02, -1.52)], [0.03, 0.07, 0.14, 0.10], 8)
YB, XB = -1.95, -4.81
def solve_c():
    y = -3.2
    for _ in range(40): y = -3.54 + (Fx(y) + 0.03 + 5.98) * 0 ; break
    return y
CY = -3.45
P2 = rounded_poly([(Fx(-1.95) + 0.03, YB), (XB, YB), (Fx(CY) + 0.03, CY)], [0.05, 0.05, 0.05], 8)
SLIT = [(x, y) for x, y in rounded_poly([(-5.92, -1.64), (-4.62, -1.58), (-4.62, -1.70), (-5.92, -1.76)], [0.05, 0.05, 0.05, 0.05], 6)]
boolean(body, pocket(P1) + pocket(P2) + [prism('slit', SLIT, -3, 3), cyl('pin', (-2.82, -1.28, 0), 'z', 0.06, 3, 14)], 'DIFFERENCE')
boolean(body, cyl('bore', (-1.9, 0, 0), 'x', 0.60, 4.6, 48), 'DIFFERENCE')
# QD boss rising from each pocket floor
steel = []
def qdring(x, y, rin, rout, zin, zout, s):
    prof = [(s * zin, rin), (s * zin, rout), (s * zout, rout), (s * zout, rin)]
    bm = bmesh.new(); rings = []; segs = 28
    for k in range(segs):
        t = 2 * math.pi * k / segs; rings.append([bm.verts.new(V(x + r * math.cos(t), y + r * math.sin(t), z)) for z, r in prof])
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(len(prof)): m_ = (j + 1) % len(prof); bm.faces.new([a_[j], a_[m_], b_[m_], b_[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = _obj('qd', bm)
    for p_ in o.data.polygons: p_.use_smooth = True
    return o
QX, QY = -5.17, -1.255
for s_ in (1, -1):
    bs = cyl('boss', (QX, QY, s_ * (FL + 0.17)), 'z', 0.27, 0.34, 36); boolean(bs, cyl('bb', (QX, QY, s_ * 0.5), 'z', 0.125, 0.3, 24), 'DIFFERENCE'); boolean(body, bs, 'UNION')
    steel.append(qdring(QX, QY, 0.125, 0.185, 0.40, 0.46, s_))
    steel.append(prism('latch', rounded_poly([(-4.50, -1.90), (-4.30, -1.88), (-4.20, -2.04), (-4.30, -2.15), (-4.48, -2.09)], [0.03] * 5, 5), min(s_ * 0.66, s_ * 0.76), max(s_ * 0.66, s_ * 0.76)))
# ---------------- rear pad (rubber, a little wider than the shell) ----------------
pad_pts = [(Fx(1.05), 1.05, 0.05), (-6.62, 1.05, 0.24)] + [(x, y, 0.0) for y, x in RS[1:-1]] + [(-6.20, -3.84, 0.10), (Fx(-3.84), -3.84, 0.06)] + [(Fx(y), y, 0.0) for y in (-3.0, -2.0, -1.0, 0.0, 0.6)]
pad = prism('pad', rounded_poly([(p[0], p[1]) for p in pad_pts], [p[2] for p in pad_pts], 6), -0.88, 0.88)
bevel(pad, 0.09, 3, 35)
# ---------------- finish ----------------
body.name = 'stock_body'; finish(body, 'polymer', 0.02, 2)
pad.name = 'pad'; finish(pad, 'rubber')
st = join([tri_ for tri_ in steel]); st.name = 'steel'; st.data.materials.append(mat('steel'))
parts = [body, pad, st]
for o in parts:
    for v in o.data.vertices: v.co.x += -2.55
print('TRIS', sum(tris(o) for o in parts), ' '.join('%s %d' % (o.name, tris(o)) for o in parts))
export_glb(OUTF, parts); print('WROTE', OUTF)
