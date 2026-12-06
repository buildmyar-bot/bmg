"""Magpul MOE SL Carbine Stock (Mil-Spec), real-world inch frame of the app's stock group: +x forward, x -2.55 = stock front, tube axis
y 0 (tube r 0.574 stays procedural in models.js), stock top y +0.714, bottom -4.59, back x -9.85 (7.3 x 5.3 x 1.7 in from magpul.com).
Silhouette, pocket, slots and QD socket traced from the official side photo (blender/magpul_stock_trace.py -> magpul_sl_profile.json).
Parts: 'polymer' body (shroud + open-web frame + lock lever), 'rubber' butt pad (ribbed back), 'steel' QD socket rings.
No logos or marks. Usage: blender -b --python blender/magpul_sl_stock.py -- out.glb"""
import sys, json, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *

def triangulate(ob, split=True):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    if not split:
        bm.to_mesh(ob.data); bm.free(); return
    # no sliver tris longer than ~0.9 in: cut the long edges so the flat faces tessellate evenly
    long_e = [e for e in bm.edges if e.calc_length() > 0.9]
    bmesh.ops.subdivide_edges(bm, edges=long_e, cuts=2, use_grid_fill=True, use_single_edge=False)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.to_mesh(ob.data); bm.free()

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = args[0] if args else '/tmp/magpul_sl_stock.glb'
D = json.load(open(__file__.rsplit('/', 1)[0] + '/magpul_sl_profile.json'))
reset()

TOP, LEDGE = 0.714, D['ledge_y']
HW_SHROUD, HW_FRAME, HW_WEB, HW_PAD = 0.81, 0.52, 0.27, 0.78
def tprism(name, poly, z0, z1):
    o = prism(name, poly, z0, z1); triangulate(o, split=False); return o
P = lambda poly: [tuple(p) for p in poly]
PK = lambda poly: [(x, y + 0.04 if abs(y - LEDGE) < 0.03 else y) for x, y in poly]      # pocket top reaches 0.04 into the shroud underside (no coplanar faces)

# ---- polymer body: shroud (wide, hollow) over an open-web frame (rim + recessed web) ----
body_poly = P(D['body'])
shroud = tprism('shroud', body_poly, -HW_SHROUD, HW_SHROUD)
boolean(shroud, box('s_lo', -12, 1, -5, LEDGE, -3, 3), 'DIFFERENCE')
# rounded rear-view section of the shroud: round top corners, chamfered underside corners
SEC = [(-HW_SHROUD + 0.3, TOP + 0.1), (HW_SHROUD - 0.3, TOP + 0.1), (HW_SHROUD, TOP - 0.2), (HW_SHROUD, LEDGE + 0.28), (HW_SHROUD - 0.26, LEDGE - 0.02),
       (-HW_SHROUD + 0.26, LEDGE - 0.02), (-HW_SHROUD, LEDGE + 0.28), (-HW_SHROUD, TOP - 0.2)]
boolean(shroud, xprism('s_sec', [(z, y) for z, y in SEC], -12, 1), 'INTERSECT')
frame = tprism('frame', body_poly, -HW_FRAME, HW_FRAME)
boolean(frame, box('f_hi', -12, 1, LEDGE + 0.08, 3, -3, 3), 'DIFFERENCE')
boolean(frame, box('f_x', -9.27, -2.60, -5, 3, -3, 3), 'INTERSECT')      # frame ends sit 0.03 inside the shroud ends (no coplanar end faces)
# QD socket bosses around the traced hole (unioned to the frame first)
qd_h = [h for h in D['holes'] if max(p[1] for p in h) < -1.3 and min(p[1] for p in h) > -2.0][0]
qx = sum(p[0] for p in qd_h) / len(qd_h); qy = sum(p[1] for p in qd_h) / len(qd_h); qr = (max(p[0] for p in qd_h) - min(p[0] for p in qd_h)) / 2
boolean(frame, cyl('boss', (qx, qy, 0), 'z', 0.40, 2 * HW_WEB + 0.30, 32), 'UNION')
body = shroud
boolean(body, frame, 'UNION')
cuts = []
# open-web pockets on both sides (traced inner outline of the frame)
for pi_, pk in enumerate(D['pocket']):
    cuts += [tprism('c_pkR%d' % pi_, PK(pk), HW_WEB, 2), tprism('c_pkL%d' % pi_, PK(pk), -2, -HW_WEB)]
# tube cavity (hollow shroud; the procedural tube sits inside)
cuts.append(cyl('c_tube', (-6.2, 0, 0), 'x', 0.60, 7.3, 48))
# sling slots (through) and the QD socket bore
for h in D['holes']:
    if h is qd_h: continue
    cuts.append(tprism('c_slot', P(h), -3, 3))
cuts.append(cyl('c_qd', (qx, qy, 0), 'z', qr, 3, 32))
boolean(body, cuts, 'DIFFERENCE')
# the boss tops must stay proud of the web: re-add them minus the bore
bossR = [cyl('boss%d' % i, (qx, qy, s * (HW_WEB + 0.04)), 'z', 0.40, 0.22, 32) for i, s in enumerate((1, -1))]
for b in bossR:
    boolean(b, cyl('bb', (qx, qy, 0), 'z', qr, 3, 32), 'DIFFERENCE'); boolean(body, b, 'UNION')
clean(body); triangulate(body, split=False)
bevel(body, 0.03, 2, 35)
finish_normals(body)
body.data.materials.append(material('polymer', (0.075, 0.076, 0.08), 0.0, 0.62))

# ---- lock lever on the left web: pivot disc + arm + serrated thumb tab ----
pv, tip = (-5.476, -1.065), (-7.43, -1.39)
ang = math.atan2(tip[1] - pv[1], tip[0] - pv[0]); L = math.hypot(tip[0] - pv[0], tip[1] - pv[1]); ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
def arm(t0, t1, w0, w1): return [(pv[0] + ux * t0 + nx * w0, pv[1] + uy * t0 + ny * w0), (pv[0] + ux * t1 + nx * w1, pv[1] + uy * t1 + ny * w1),
                                 (pv[0] + ux * t1 - nx * w1, pv[1] + uy * t1 - ny * w1), (pv[0] + ux * t0 - nx * w0, pv[1] + uy * t0 - ny * w0)]
z0, z1 = -(HW_WEB + 0.02), -(HW_WEB + 0.20)
lever = prism('lever', arm(0.0, L - 0.9, 0.12, 0.13), z1, z0)
for part in (cyl('piv', (pv[0], pv[1], (z0 + z1) / 2), 'z', 0.24, abs(z1 - z0), 28), prism('tab', arm(L - 0.95, L, 0.16, 0.17), z1 - 0.03, z0)):
    boolean(lever, part, 'UNION')
for i in range(8):                                       # serrations on the thumb tab
    t = L - 0.82 + i * 0.1
    boolean(lever, prism('rib%d' % i, arm(t, t + 0.045, 0.19, 0.19), z1 - 0.055, z1 - 0.02), 'UNION')
boolean(lever, cyl('screw', (pv[0], pv[1], z1), 'z', 0.075, 0.06, 12), 'UNION')
clean(lever)
bevel(lever, 0.012, 1, 35)
finish_normals(lever)
lever.data.materials.append(material('polymer', (0.075, 0.076, 0.08), 0.0, 0.62))

# ---- ribbed rubber butt pad ----
pad = prism('pad', P(D['pad']), -HW_PAD, HW_PAD)
cuts = []
ys = [D['pad'][0][1]]
for fy in (0.32, 0.76):                                   # two recessed screws in the back face
    y = TOP - fy * 5.3
    cuts.append(cyl('c_scr%.2f' % fy, (-9.85, y, 0), 'x', 0.11, 0.24, 16))
boolean(pad, cuts, 'DIFFERENCE')
clean(pad)
bevel(pad, 0.035, 2, 35)
finish_normals(pad)
pad.data.materials.append(material('rubber', (0.035, 0.035, 0.037), 0.0, 0.85))

# ---- steel QD sling socket rings (both sides) ----
sock = []
for i, s in enumerate((1, -1)):
    prof = [(s * (HW_WEB + 0.02), qr + 0.0), (s * (HW_WEB + 0.02), 0.30), (s * (HW_WEB + 0.17), 0.30), (s * (HW_WEB + 0.17), qr + 0.0)]
    bm = bmesh.new(); segs = 28; rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; rings.append([bm.verts.new(V(qx + r * math.cos(a), qy + r * math.sin(a), z)) for z, r in prof])
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(len(prof)):
            m_ = (j + 1) % len(prof); bm.faces.new([a_[j], a_[m_], b_[m_], b_[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    from bmg import _obj
    o = _obj('qd%d' % i, bm)
    for p_ in o.data.polygons: p_.use_smooth = True
    sock.append(o)
qd = join(sock); qd.name = 'qd'
qd.data.materials.append(material('steel', (0.5, 0.5, 0.52), 0.9, 0.35))

def drop_slivers(ob, amin=1e-7):
    bm = bmesh.new(); bm.from_mesh(ob.data); bad = [f for f in bm.faces if f.calc_area() < amin]
    print('SLIVERS', len(bad), 'of', len(bm.faces)); bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(ob.data); bm.free()
body.name, lever.name = 'stock_body', 'lever'
import os
for o_ in (body, lever, pad): drop_slivers(o_)
body = join([body, lever]) if not os.environ.get('NOLEVER') else body
parts = [body, pad, qd]
print('TRIS', sum(tris(o) for o in parts), ' '.join('%s %d' % (o.name, tris(o)) for o in parts), 'VERTS', sum(len(o.data.vertices) for o in parts))
export_glb(out, parts)
print('WROTE', out)
