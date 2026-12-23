"""Wave 2 (v43) STAGE 2 - DETAIL PASS (from pass3, SUB=2 = assets build) on 3 LPVOs. Original header: on 3 LPVOs:
  optics_credo16 (Trijicon Credo 1-6x24, CR624-C-2900015)
  optics_nx8     (Nightforce NX8 1-8x24 F1, CAPPED C654)
  optics_atacr18 (Nightforce ATACR 1-8x24 F1, C653)
Frame: BMG inch frame (+x muzzle, +y up, +z right); bare LPVOs, axis y=0, z=0, x=0 at length midpoint.
Body profiles traced from true side photos (radius vs length), scaled to published length and tube.
Feature sizes traced from photos are approx. No logos/text.
Usage: blender -b --python blender/wave2_scopes_pass3_v43.py -- <out_dir> [part_names...]
"""
import sys, os, math, bpy, bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *
from bmg import _obj

argv = sys.argv[sys.argv.index('--') + 1:]
OUT_DIR = argv[0]
TARGETS = set(argv[1:]) if len(argv) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)

OPT_RGB = {
    'anoBlack':   ((0.040, 0.041, 0.045), 0.35, 0.52),
    'anoBlack2':  ((0.058, 0.060, 0.065), 0.30, 0.52),
    'knurlBlack': ((0.038, 0.040, 0.045), 0.75, 0.50),
    'serrBlack':  ((0.042, 0.044, 0.049), 0.72, 0.46),
    'rubber':     ((0.030, 0.031, 0.035), 0.04, 0.84),
    'glass':      ((0.030, 0.050, 0.060), 0.10, 0.05),
    'lensCoat':   ((0.030, 0.075, 0.070), 0.10, 0.05),
    'steel':      ((0.36,  0.37,  0.40 ), 0.88, 0.28),
    'hole':       ((0.010, 0.010, 0.012), 0.10, 0.92),
    'bore':       ((0.006, 0.006, 0.007), 0.05, 0.95),
}

def make_mats():
    ms = {}
    for name, (rgb, met, rough) in OPT_RGB.items():
        cc = 0.8 if name in ('glass', 'lensCoat') else 0.0
        ms[name] = material(name, rgb, met, rough, clearcoat=cc)
    return ms

def set_mat(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(m); return ob

def triangulate(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.to_mesh(ob.data); bm.free(); return ob

def drop_slivers(ob, amin=1e-7):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bad = [f for f in bm.faces if f.calc_area() < amin]
    if bad: bmesh.ops.delete(bm, geom=bad, context='FACES')
    bm.to_mesh(ob.data); bm.free(); return ob

def fin(ob, mat, bev=0.0, segs=1, ang=35):
    clean(ob)
    if bev > 0: bevel(ob, bev, segs, ang)
    drop_slivers(ob); triangulate(ob); finish_normals(ob); set_mat(ob, mat)
    return ob

def fin_flat(ob, mat):
    """Facet bands: flat-shaded faces so shallow diamond facets read by shading, not by outline."""
    clean(ob); drop_slivers(ob); triangulate(ob)
    for p in ob.data.polygons: p.use_smooth = False
    set_mat(ob, mat); return ob

AX = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1), '-z': (0, 0, -1), '-y': (0, -1, 0)}

def orient(bm, axis):
    d = AX.get(axis, axis) if isinstance(axis, str) else axis
    dv = V(*d).normalized(); q = Vector((0, 0, 1)).rotation_difference(dv)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=q.to_matrix())

def lathe_axis(name, prof, c, axis, segs=40):
    """Closed profile [(t, r), ...] revolved about 'axis' (t measured along axis), centred at model point c."""
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), t)) for t, r in prof])
    n = len(prof)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    orient(bm, axis)
    bmesh.ops.translate(bm, verts=bm.verts, vec=V(*c))
    return _obj(name, bm)

def lathe_x_at(name, prof, y0=0.0, z0=0.0, segs=40):
    return lathe_axis(name, prof, (0.0, y0, z0), 'x', segs)

def notch_prof(t0, t1, r, n, depth, ch=0.0, style='vee', crown=0.0):
    """Side profile of a dial: returns list of (t, r) from t0 to t1 (used by notched())."""
    return None

def notched(name, c, axis, t0, t1, r, n=16, depth=0.05, style='vee', ch=0.02, segs_mult=1):
    """Cylinder along axis from t0..t1 (relative to c) with n axial notches around the rim.
    style 'vee': diamond/zigzag grip (Nightforce turrets, mag rings) -> triangular teeth.
    style 'rect': square grip slots (Trijicon, PA illumination dials).
    ch: chamfer at both ends."""
    if style == 'vee':
        ring = []
        for i in range(2 * n):
            ring.append(r if i % 2 == 0 else r - depth)
        per = 2
    else:
        ring = []
        for i in range(n):
            ring += [r, r, r - depth, r - depth]
        per = 4
    m = len(ring)
    bm = bmesh.new()
    ts = [(t0, r - ch), (t0 + ch, r), (t1 - ch, r), (t1, r - ch)]
    rings = []
    for t, rr in ts:
        sc = rr / r
        rings.append([bm.verts.new((ring[j] * sc * math.cos(2 * math.pi * (j + (0.0 if per == 2 else 0.5)) / m),
                                    ring[j] * sc * math.sin(2 * math.pi * (j + (0.0 if per == 2 else 0.5)) / m), t)) for j in range(m)])
    cb = bm.verts.new((0, 0, t0)); ct = bm.verts.new((0, 0, t1))
    for s in range(len(rings) - 1):
        a, b = rings[s], rings[s + 1]
        for j in range(m):
            k = (j + 1) % m
            bm.faces.new([a[j], a[k], b[k], b[j]])
    for j in range(m):
        k = (j + 1) % m
        bm.faces.new([cb, rings[0][k], rings[0][j]])
        bm.faces.new([ct, rings[-1][j], rings[-1][k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    orient(bm, axis)
    bmesh.ops.translate(bm, verts=bm.verts, vec=V(*c))
    return _obj(name, bm)

def loft_x(name, stations):
    bm = bmesh.new(); rings = []
    for x, sec in stations:
        rings.append([bm.verts.new(V(x, y, z)) for z, y in sec])
    m = len(rings[0])
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def sq_sec(hw, yb, yt, ch, zc=0.0):
    """Chamfered rectangle in (z, y), counter-clockwise."""
    return [(zc + hw - ch, yt), (zc + hw, yt - ch), (zc + hw, yb + ch), (zc + hw - ch, yb),
            (zc - hw + ch, yb), (zc - hw, yb + ch), (zc - hw, yt - ch), (zc - hw + ch, yt)]

def rrect_sec(hw, yc, hh, rad, zc=0.0, n=3):
    """Rounded rectangle cross-section (z, y)."""
    pts = []
    for cz, cy, a0 in [(hw - rad, yc + hh - rad, 0), (-(hw - rad), yc + hh - rad, 90),
                       (-(hw - rad), yc - hh + rad, 180), (hw - rad, yc - hh + rad, 270)]:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((zc + cz + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts

def save_part(filename, parts):
    p = os.path.join(OUT_DIR, filename)
    export_glb(p, parts)


# ==============================================================================
# pass 3 helpers
# ==============================================================================
def _mk(name, verts, faces):
    bm = bmesh.new(); vs = [bm.verts.new(V(*p)) for p in verts]
    for f in faces:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def _frame(axis):
    """Return function (t, u, v) -> model point for axis 'x','y','z','-z', or an arbitrary model direction
    tuple (u, v are perpendicular axes; t along the direction)."""
    if not isinstance(axis, str):
        dv = Vector(axis).normalized()
        ref = Vector((1, 0, 0)) if abs(dv.x) < 0.9 else Vector((0, 1, 0))
        uu = dv.cross(ref).normalized(); vv = dv.cross(uu).normalized()
        return lambda t, u, v: tuple(dv * t + uu * u + vv * v)
    if axis == 'x': return lambda t, u, v: (t, u, v)
    if axis == 'y': return lambda t, u, v: (u, t, v)
    if axis == 'z': return lambda t, u, v: (u, v, t)
    if axis == '-z': return lambda t, u, v: (u, v, -t)
    raise ValueError(axis)

def facet_band(name, axis, t0, t1, r, n=20, depth=0.016, phase=0, rows=2, cap=True, c=(0.0, 0.0), lip=0.0):
    """Shallow Nightforce-style diamond/triangle grip band along 'axis' from t0..t1.
    rows=2 -> diamond band (zigzag top & bottom edges), rows=1 -> single row of triangles.
    depth is radial (shallow). c = (a, b) centre offsets in the two transverse axes."""
    F = _frame(axis); m = 2 * n
    ts = np.linspace(t0, t1, rows + 1)
    verts = []; faces = []
    for j, t in enumerate(ts):
        for k in range(m):
            a = 2 * math.pi * (k + phase) / m
            hi = ((k + j) % 2 == 0)
            rr = r if hi else r - depth
            u = rr * math.cos(a); v = rr * math.sin(a)
            verts.append(F(t, u + c[0], v + c[1]))
    for j in range(rows):
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([j * m + k, j * m + k2, (j + 1) * m + k2, (j + 1) * m + k])
    if cap:
        c0 = len(verts); verts.append(F(t0, c[0], c[1]))
        c1 = len(verts); verts.append(F(t1, c[0], c[1]))
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([c0, k2, k])
            faces.append([c1, rows * m + k, rows * m + k2])
    return _mk(name, verts, faces)

SUB = 2
def scallop_band(name, axis, t0, t1, r, n=20, depth=0.016, phase=0.0, rows=2, cap=True, c=(0.0, 0.0)):
    """Nightforce-style shallow scalloped diamond band: like facet_band but peaks/valleys are
    rounded (cosine across each scallop) so the grip reads as soft scallops, not gear teeth."""
    F = _frame(axis); M = rows + 1
    ts = np.linspace(t0, t1, M)
    m = 2 * n * SUB
    verts = []; faces = []
    for j, t in enumerate(ts):
        for k in range(m):
            a = 2 * math.pi * k / m
            ph = (k / SUB - phase) / 2.0
            v = math.cos(2 * math.pi * ph) * (1 if j % 2 == 0 else -1)
            rr = r - depth * 0.5 * (1 - v)
            verts.append(F(t, rr * math.cos(a) + c[0], rr * math.sin(a) + c[1]))
    for j in range(rows):
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([j * m + k, j * m + k2, (j + 1) * m + k2, (j + 1) * m + k])
    if cap:
        c0 = len(verts); verts.append(F(t0, c[0], c[1]))
        c1 = len(verts); verts.append(F(t1, c[0], c[1]))
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([c0, k2, k])
            faces.append([c1, rows * m + k, rows * m + k2])
    return _mk(name, verts, faces)

def slot_band(name, axis, t0, t1, r, n=24, depth=0.018, duty=0.5, c=(0.0, 0.0), phase=0.0):
    """Straight (axial) shallow grip slots: square-ish grooves around the rim."""
    F = _frame(axis); verts = []; faces = []
    ring = []
    for k in range(n):
        a0 = 2 * math.pi * (k + phase) / n
        w = 2 * math.pi / n
        ring += [(a0, r), (a0 + w * duty * 0.92, r), (a0 + w * duty, r - depth), (a0 + w * 0.98, r - depth)]
    m = len(ring)
    for t in (t0, t1):
        for a, rr in ring:
            verts.append(F(t, rr * math.cos(a) + c[0], rr * math.sin(a) + c[1]))
    for k in range(m):
        k2 = (k + 1) % m
        faces.append([k, k2, m + k2, m + k])
    c0 = len(verts); verts.append(F(t0, c[0], c[1]))
    c1 = len(verts); verts.append(F(t1, c[0], c[1]))
    for k in range(m):
        k2 = (k + 1) % m
        faces.append([c0, k2, k]); faces.append([c1, m + k, m + k2])
    return _mk(name, verts, faces)

def scallop_disc_edge(name, axis, t0, t1, r, n=16, depth=0.03, c=(0.0, 0.0)):
    """Coin-edge scallops (rounded bumps) - used for Trijicon side dial rims."""
    F = _frame(axis); verts = []; faces = []; m = n * 3
    ring = []
    for k in range(m):
        a = 2 * math.pi * k / m
        rr = r - depth * 0.5 * (1 - math.cos(3 * a * n / 3 * 1.0)) if False else r - depth * (0.5 - 0.5 * math.cos(2 * math.pi * (k % 3) / 3))
        ring.append((a, rr))
    for t in (t0, t1):
        for a, rr in ring:
            verts.append(F(t, rr * math.cos(a) + c[0], rr * math.sin(a) + c[1]))
    for k in range(m):
        k2 = (k + 1) % m
        faces.append([k, k2, m + k2, m + k])
    c0 = len(verts); verts.append(F(t0, c[0], c[1]))
    c1 = len(verts); verts.append(F(t1, c[0], c[1]))
    for k in range(m):
        k2 = (k + 1) % m
        faces.append([c0, k2, k]); faces.append([c1, m + k, m + k2])
    return _mk(name, verts, faces)

import numpy as np

def body_profile_closed(prof, xf_inner, xr_inner, rf, rr):
    """prof: [(x, r)] from objective end (front) to eyepiece end (rear), outer silhouette.
    Returns closed lathe profile including the lens recesses."""
    P = [(xf_inner, 0.0), (xf_inner, rf)]
    x_front = prof[0][0]; x_rear = prof[-1][0]
    P += [(x_front, rf)]
    P += list(prof)
    P += [(x_rear, rr), (xr_inner, rr), (xr_inner, 0.0)]
    return P

def saddle_block(name, xc, half_len, hw, ytop, ybot, ch_end=0.16, corner=0.20, shoulder_r=0.60, bev=0.02, n=3):
    """Compact Nightforce-style saddle: rounded block around the tube. Cross-section is a rounded
    rectangle, ends chamfered down toward the tube."""
    yc = (ytop + ybot) / 2; hh = (ytop - ybot) / 2
    sec_mid = rrect_sec(hw, yc, hh, corner, n=n)
    sec_end = rrect_sec(shoulder_r + 0.02, 0.0, shoulder_r + 0.02, shoulder_r * 0.7, n=3)
    st = [(xc + half_len, sec_end), (xc + half_len - ch_end, sec_mid), (xc - half_len + ch_end, sec_mid), (xc - half_len, sec_end)]
    return loft_x(name, st)

def _tube_x(name, x0, x1, r_in, r_out, segs=32):
    prof = [(x0, r_in), (x0, r_out), (x1, r_out), (x1, r_in)]
    return lathe_x_at(name, prof, 0, 0, segs)

def lens(parts, ms, name, xf, xr, rf, rr, depth_f=0.30, depth_r=0.22):
    # objective: dark inner bore wall from just behind the rim to behind the lens
    lf = xf - depth_f - 0.10
    parts.append(fin(_tube_x(name + '_obj_bore', lf - 0.10, xf - 0.012, rf - 0.012, rf - 0.002, 24), ms['bore']))
    parts.append(fin(cyl(name + '_obj_lens', (lf, 0, 0), 'x', rf - 0.014, 0.02, 32), ms['bore']))
    # ocular
    lr = xr + depth_r + 0.06
    parts.append(fin(_tube_x(name + '_ocu_bore', xr + 0.012, lr + 0.08, rr - 0.012, rr - 0.002, 24), ms['bore']))
    parts.append(fin(cyl(name + '_ocu_lens', (lr, 0, 0), 'x', rr - 0.014, 0.02, 32), ms['bore']))

def ptl_nf_old(parts, ms, name, x, r0):
    """Small power throw lever: short tapered knurled knob sticking out sideways from the mag ring toward the camera side (-z)."""
    a = math.radians(80.0); dy, dz = math.cos(a), -math.sin(a)
    d = (0, dy, dz)
    parts.append(fin(cyl(name + '_ptl_base', (x, dy * r0, dz * r0), d, 0.095, 0.08, 12), ms['anoBlack2'], 0.01, 1))
    # tapered knob, narrower at the outer end, with two ring grooves
    L0, L1 = r0 + 0.02, r0 + 0.34
    prof = [(L0, 0.0), (L0, 0.078), (L0 + 0.05, 0.080), (L0 + 0.075, 0.066), (L0 + 0.095, 0.078),
            (L0 + 0.13, 0.064), (L0 + 0.15, 0.076), (L1 - 0.02, 0.070), (L1, 0.060), (L1, 0.0)]
    parts.append(fin(lathe_axis(name + '_ptl', prof, (x, 0, 0), d, 12), ms['anoBlack'], 0.008, 1))


# ==============================================================================
# detail round 2 helpers
# ==============================================================================
def facet_dia(name, axis, t0, t1, r, n=26, depth=0.03, rows=2, c=(0.0, 0.0), phase=0.0, cap=True, flat_top=0.16):
    """Bold Nightforce diamond/hourglass facets: `rows` bands of n facets around. Alternate bands are
    offset by half a facet so crests line up into diamonds. Flat crests, straight flanks, flat valleys."""
    F = _frame(axis); spp = 5
    period = [(0.00, 1.0), (flat_top, 1.0), (0.5 - flat_top, 0.0), (0.5 + flat_top, 0.0), (1.0 - flat_top, 1.0)]
    m = n * spp
    ts = list(np.linspace(t0, t1, rows + 1))
    verts = []; faces = []
    for j, t in enumerate(ts):
        ph = phase + (0.0 if j % 2 == 0 else 0.5)
        for k in range(m):
            u = (k / spp) % 1.0
            v = 0.0
            for q in range(len(period)):
                a0, v0 = period[q]
                a1, v1 = period[q + 1] if q + 1 < len(period) else (1.0, 1.0)
                if a0 <= u <= a1 + 1e-9:
                    v = v0 + (v1 - v0) * ((u - a0) / max(a1 - a0, 1e-9)); break
            rr = r - depth * (1.0 - v)
            a = 2 * math.pi * (k / spp + ph) / n
            verts.append(F(t, rr * math.cos(a) + c[0], rr * math.sin(a) + c[1]))
    for j in range(rows):
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([j * m + k, j * m + k2, (j + 1) * m + k2, (j + 1) * m + k])
    if cap:
        c0 = len(verts); verts.append(F(t0, c[0], c[1]))
        c1 = len(verts); verts.append(F(t1, c[0], c[1]))
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([c0, k2, k]); faces.append([c1, rows * m + k, rows * m + k2])
    return _mk(name, verts, faces)

def rib_band(name, axis, t0, t1, r, n=18, depth=0.045, duty=0.5, c=(0.0, 0.0), phase=0.0):
    """Chunky raised axial ribs (Trijicon Credo zoom / diopter rings): flat-topped ribs with sloped sides,
    flat valleys between. r = rib top radius."""
    F = _frame(axis); verts = []; faces = []
    ring = []
    for k in range(n):
        a0 = 2 * math.pi * (k + phase) / n
        w = 2 * math.pi / n
        ring += [(a0, r - depth), (a0 + w * 0.12, r), (a0 + w * duty, r), (a0 + w * (duty + 0.12), r - depth)]
    m = len(ring)
    for t in (t0, t1):
        for a, rr in ring:
            verts.append(F(t, rr * math.cos(a) + c[0], rr * math.sin(a) + c[1]))
    for k in range(m):
        k2 = (k + 1) % m
        faces.append([k, k2, m + k2, m + k])
    c0 = len(verts); verts.append(F(t0, c[0], c[1]))
    c1 = len(verts); verts.append(F(t1, c[0], c[1]))
    for k in range(m):
        k2 = (k + 1) % m
        faces.append([c0, k2, k]); faces.append([c1, m + k, m + k2])
    return _mk(name, verts, faces)

def saddle_round(name, xc, half_len, hw, ytop, ybot, ch_end=0.24, shoulder_r=0.60, m=24):
    """Smooth round-shouldered saddle: elliptical cross-sections rolling out of the tube, no box corners."""
    yc = (ytop + ybot) / 2; hh = (ytop - ybot) / 2
    def ell(a, b, cy):
        return [(a * math.cos(2 * math.pi * i / m), cy + b * math.sin(2 * math.pi * i / m)) for i in range(m)]
    L = half_len
    # smoothstep blend from tube to full saddle over ch_end
    steps = [(0.0, 0.0), (0.3, 0.22), (0.6, 0.62), (0.82, 0.88), (1.0, 1.0)]
    prof = [(L - ch_end * u, s) for u, s in steps]
    def sec(s):
        a = shoulder_r + 0.015 + (hw - shoulder_r - 0.015) * s
        b = shoulder_r + 0.015 + (hh - shoulder_r - 0.015) * s
        return ell(a, b, yc * s)
    st = [(xc + dx, sec(s)) for dx, s in prof] + [(xc - dx, sec(s)) for dx, s in reversed(prof)]
    return loft_x(name, st)

def ptl_nf(parts, ms, name, x, r0, sign=1.0, dia=0.44, neck=0.27, out=0.30):
    """Nightforce power throw lever: short fat scalloped cylinder on a narrower neck, pointing straight
    sideways (model z * sign) at mid-height, flat end with a small recessed socket screw."""
    d = (0, 0, sign)
    ax = 'z' if sign > 0 else '-z'
    def tt(t):
        return t if sign > 0 else -t
    # neck: from inside ring surface to the head
    parts.append(fin(cyl(name + '_ptl_neck', (x, 0.0, sign * (r0 - 0.02)), d, neck / 2, 0.20, 20), ms['anoBlack2']))
    h0 = r0 + 0.05; h1 = h0 + out
    t0, t1 = sorted([sign * h0, sign * h1])
    parts.append(fin_flat(facet_dia(name + '_ptl', 'z', t0, t1, dia / 2, 14, 0.020, rows=1, flat_top=0.14, c=(x, 0.0)), ms['knurlBlack']))
    parts.append(fin(cyl(name + '_ptl_end', (x, 0.0, sign * (h1 - 0.006)), d, dia / 2 - 0.028, 0.014, 28), ms['anoBlack2']))
    parts.append(fin(cyl(name + '_ptl_screw', (x, 0.0, sign * (h1 - 0.004)), d, 0.046, 0.008, 6), ms['hole']))


def pyramid_band(name, axis, t0, t1, r, n=26, depth=0.03, c=(0.0, 0.0), phase=0.0, cap=True, rows=2):
    """Nightforce diamond tread: `rows` rings of shallow flat-sided pyramids around the band.
    Each pyramid is a diamond whose 4 corners are low and whose centre is high; the low corners form
    zigzags along both edges and the middle, mirrored about the band middle."""
    F = _frame(axis)
    # axial stations: edge, row0 centre, middle, row1 centre, edge
    fr = [0.0, 0.25, 0.5, 0.75, 1.0]
    ts = [t0 + (t1 - t0) * f for f in fr]
    # angular samples per diamond: 0 = diamond centre angle, 0.5 = boundary between diamonds
    spp = 4
    m = n * spp
    verts = []; faces = []
    def rad(j, k):
        u = (k / spp) % 1.0   # position within diamond
        # distance from diamond centre angle, 0..0.5
        du = min(u, 1.0 - u)
        if j in (1, 3):      # row centre station: centre high, boundary low
            v = 1.0 - du / 0.5
        else:                # edge / middle station: centre angle low (diamond tip), boundary high
            v = du / 0.5
        return r - depth * (1.0 - v)
    for j, t in enumerate(ts):
        # row1 is offset by half a diamond relative to row0 so diamonds interlock? keep aligned rows
        for k in range(m):
            a = 2 * math.pi * (k / spp + phase) / n
            rr = rad(j, k)
            verts.append(F(t, rr * math.cos(a) + c[0], rr * math.sin(a) + c[1]))
    for j in range(4):
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([j * m + k, j * m + k2, (j + 1) * m + k2, (j + 1) * m + k])
    if cap:
        c0 = len(verts); verts.append(F(t0, c[0], c[1]))
        c1 = len(verts); verts.append(F(t1, c[0], c[1]))
        for k in range(m):
            k2 = (k + 1) % m
            faces.append([c0, k2, k]); faces.append([c1, 4 * m + k, 4 * m + k2])
    return _mk(name, verts, faces)

def side_dial_nf(parts, ms, name, xc, z0, z1, r, n, depth, face_r, sign=1):
    """Side turret / dial along z. sign=+1 right (windage cap), -1 left (illumination/parallax dial)."""
    ax = 'z' if sign > 0 else '-z'
    a0, a1 = abs(z0), abs(z1)
    parts.append(fin_flat(scallop_band(name, ax, a0, a1, r, n, depth, rows=2), ms['knurlBlack']))
    parts.append(fin(cyl(name + '_face', (xc, 0, sign * (a1 + 0.006)), (0, 0, sign), face_r, 0.012, 40), ms['anoBlack2']))

# ==============================================================================
# Nightforce NX8 1-8x24 F1 CAPPED (C654) - 8.7" L, 30mm tube
# Traced from extra/nx8_c654_3_w.png (eyepiece left) / _4_w.png (objective left).
# ==============================================================================
NX8 = dict(
    prof=[  # (x, r) objective -> eyepiece, outer silhouette, traced, approx
        (4.35, 0.470), (4.35, 0.565), (4.31, 0.578),
        (3.60, 0.580), (3.52, 0.574), (3.48, 0.574), (3.44, 0.580),   # objective seam ring (thin groove)
        (2.30, 0.585),
        (2.26, 0.600), (2.20, 0.650), (2.15, 0.690),                 # saddle rear shoulder is separate
        (-1.58, 0.590),
        (-1.66, 0.610), (-1.74, 0.650), (-1.82, 0.685),
        (-1.86, 0.800), (-2.20, 0.810),                              # magnification ring base
        (-2.26, 0.725), (-2.42, 0.700), (-2.50, 0.680),
        (-2.56, 0.700), (-2.62, 0.725),
        (-2.66, 0.745), (-2.96, 0.735),                              # eyepiece ring base
        (-3.02, 0.725), (-3.12, 0.735), (-3.30, 0.765), (-3.50, 0.785),
        (-4.22, 0.790), (-4.30, 0.775), (-4.35, 0.660),
    ],
)

def lathe_body(name, prof_fr, xf, xr, rf, rr, xin_f, xin_r, segs=48):
    """prof_fr: outer silhouette [(x, r)] from front (objective, +x) to rear (eyepiece, -x).
    Closed profile with recessed lenses: front recess depth to xin_f, rear to xin_r."""
    P = [(xin_f, 0.0), (xin_f, rf), (xf, rf)]
    P += list(prof_fr)
    P += [(xr, rr), (xin_r, rr), (xin_r, 0.0)]
    # drop consecutive duplicates
    Q = [P[0]]
    for p in P[1:]:
        if abs(p[0] - Q[-1][0]) > 1e-6 or abs(p[1] - Q[-1][1]) > 1e-6: Q.append(p)
    return lathe_x_at(name, Q, 0, 0, segs)

# ==============================================================================
# Nightforce NX8 1-8x24 F1 CAPPED (C654) - 8.7" L, 30mm tube
# Traced from extra/nx8_c654_3_w.png (eyepiece left) / _4_w.png (objective left).
# ==============================================================================
def build_nx8():
    reset(); ms = make_mats(); parts = []
    L = 8.7; xf = L / 2; xr = -L / 2
    rT = 30 / 25.4 / 2
    prof = [
        (xf, 0.565), (4.31, 0.578),
        (3.62, rT), (3.53, rT - 0.007), (3.47, rT - 0.007), (3.43, rT),   # thin objective seam ring
        (2.30, rT),
        (-1.60, rT),
        (-1.66, 0.610), (-1.73, 0.645), (-1.80, 0.670),
        (-1.84, 0.700), (-2.22, 0.705),                                   # mag ring base
        (-2.27, 0.690), (-2.44, 0.685), (-2.50, 0.675),                   # power index ring
        (-2.56, 0.690),
        (-2.62, 0.705), (-2.98, 0.715),                                   # eyepiece ring base
        (-3.04, 0.725), (-3.14, 0.740), (-3.32, 0.765), (-3.50, 0.785),   # flare toward rear
        (-4.22, 0.792), (-4.30, 0.775), (xr, 0.665),
    ]
    parts.append(fin(lathe_body('nx8_body', prof, xf, xr, 0.50, 0.64, xf - 0.30, xr + 0.24, 26), ms['anoBlack']))
    lens(parts, ms, 'nx8', xf, xr, 0.50, 0.64, depth_f=0.62, depth_r=0.40)
    # magnification ring: shallow diamond band, plus low throw-lever boss on top
    parts.append(fin_flat(pyramid_band('nx8_mag', 'x', -2.25, -1.85, 0.812, 16, 0.024, rows=2), ms['knurlBlack']))
    # eyepiece ring: shallow diamond band
    parts.append(fin_flat(pyramid_band('nx8_eye', 'x', -2.98, -2.58, 0.756, 16, 0.022, rows=2), ms['knurlBlack']))
    # small flat screw boss on top of the mag ring (NX8)
    parts.append(fin(cyl('nx8_mag_boss', (-2.035, 0.80, 0.0), 'y', 0.075, 0.05, 20), ms['anoBlack2'], 0.008, 1))
    parts.append(fin(cyl('nx8_mag_boss_screw', (-2.035, 0.826, 0.0), 'y', 0.030, 0.008, 6), ms['hole']))
    # throw lever: fat scalloped cylinder pointing straight out the +z side at mid height
    ptl_nf(parts, ms, 'nx8', -2.035, 0.80, sign=-1.0, dia=0.44, neck=0.27, out=0.30)

    # saddle: compact block, slightly taller than the tube; flat bottom; x 0.76..2.26
    xc = 1.51
    parts.append(fin(saddle_round('nx8_saddle', xc, 0.75, 0.80, 0.66, -0.73, ch_end=0.24, shoulder_r=rT), ms['anoBlack']))
    # elevation: smooth lower collar, two shallow diamond rows near the top, flat top with small edge round
    parts.append(fin(lathe_axis('nx8_el', [
        (0.60, 0.0), (0.60, 0.636), (1.010, 0.640), (1.022, 0.652),
        (1.040, 0.656),
        (1.372, 0.664), (1.392, 0.676), (1.406, 0.666), (1.414, 0.600), (1.414, 0.0)], (xc, 0, 0), 'y', 36), ms['anoBlack']))
    parts.append(fin_flat(pyramid_band('nx8_el_f1', 'y', 1.040, 1.380, 0.692, 16, 0.024, rows=2, c=(xc, 0)), ms['knurlBlack']))
    # windage cap (right, +z): same capped style, shorter
    parts.append(fin(lathe_axis('nx8_wd', [
        (0.70, 0.0), (0.70, 0.60), (0.86, 0.615), (0.86, 0.640),
        (1.10, 0.645), (1.16, 0.620), (1.17, 0.560), (1.17, 0.0)], (xc, 0, 0), 'z', 36), ms['anoBlack']))
    parts.append(fin_flat(pyramid_band('nx8_wd_f', 'z', 0.900, 1.100, 0.664, 16, 0.022, rows=2, c=(xc, 0)), ms['knurlBlack']))
    # left dial (illumination/parallax): large round smooth dial face with scalloped rim
    # left illumination knob: large flat-faced disc; faceted tread on the outer edge, smooth band behind it
    parts.append(fin(lathe_axis('nx8_il', [
        (0.66, 0.0), (0.66, 0.70), (0.80, 0.745), (0.93, 0.750), (0.95, 0.715), (1.20, 0.715), (1.22, 0.690), (1.22, 0.0)], (xc, 0, 0), '-z', 36), ms['anoBlack']))
    parts.append(fin_flat(pyramid_band('nx8_il_f', 'z', -1.215, -0.945, 0.764, 16, 0.024, rows=2, c=(xc, 0)), ms['knurlBlack']))
    parts.append(fin(cyl('nx8_il_face', (xc, 0, -1.222), (0, 0, -1), 0.690, 0.012, 48), ms['anoBlack2']))
    save_part('optics_nx8.glb', parts)


# ==============================================================================
# Nightforce ATACR 1-8x24 F1 (C653) - 10.1" L, 34mm tube
# Traced from extra/atacr_c653_3_w.png (eyepiece left) / _4_w.png (objective left).
# ==============================================================================
def build_atacr18():
    reset(); ms = make_mats(); parts = []
    L = 10.1; xf = L / 2; xr = -L / 2
    rT = 34 / 25.4 / 2
    prof = [
        (xf, 0.585), (5.00, 0.640), (4.94, 0.650),
        (4.30, rT), (3.66, rT), (3.60, rT - 0.007), (3.54, rT - 0.007), (3.50, rT),   # thin objective seam
        (2.90, rT),
        (-0.95, rT),
        (-1.02, 0.675), (-1.10, 0.730), (-1.16, 0.760),
        (-1.22, 0.800),
        (-1.30, 0.840), (-1.68, 0.850),                                  # mag ring base
        (-1.74, 0.800), (-1.80, 0.790),
        (-1.90, 0.790), (-1.98, 0.790),
        (-2.06, 0.800), (-2.12, 0.820),
        (-2.20, 0.835), (-2.40, 0.845),                                  # eyepiece ring base
        (-2.46, 0.860), (-2.56, 0.890), (-2.66, 0.895),
        (-2.76, 0.885), (-2.86, 0.890), (-2.92, 0.875),
        (-3.02, 0.880), (-3.30, 0.895), (-3.60, 0.905),
        (-4.88, 0.915), (-4.97, 0.895), (xr, 0.740),
    ]
    parts.append(fin(lathe_body('atacr_body', prof, xf, xr, 0.55, 0.71, xf - 0.34, xr + 0.28, 26), ms['anoBlack']))
    lens(parts, ms, 'atacr', xf, xr, 0.55, 0.71, depth_f=0.66, depth_r=0.44)
    parts.append(fin_flat(pyramid_band('atacr_mag', 'x', -1.72, -1.28, 0.916, 16, 0.025, rows=2), ms['knurlBlack']))
    parts.append(fin_flat(pyramid_band('atacr_eye', 'x', -2.56, -2.16, 0.916, 16, 0.024, rows=2), ms['knurlBlack']))
    # small round screw recess on top of the mag ring (ATACR)
    parts.append(fin(cyl('atacr_mag_screw', (-1.49, 0.905, 0.0), 'y', 0.040, 0.03, 16), ms['hole']))
    ptl_nf(parts, ms, 'atacr', -1.49, 0.90, sign=-1.0, dia=0.48, neck=0.29, out=0.32)

    xc = 2.05
    parts.append(fin(saddle_round('atacr_saddle', xc, 0.80, 0.88, 0.76, -0.83, ch_end=0.26, shoulder_r=rT), ms['anoBlack']))
    # elevation: smooth collar, diamond bands, cap with modest lip, slightly domed/flat top
    parts.append(fin(lathe_axis('atacr_el', [
        (0.66, 0.0), (0.66, 0.735), (1.005, 0.740), (1.020, 0.752),
        (1.120, 0.752),
        (1.320, 0.762), (1.350, 0.800), (1.382, 0.806), (1.404, 0.782),
        (1.418, 0.700), (1.424, 0.560), (1.424, 0.0)], (xc, 0, 0), 'y', 36), ms['anoBlack']))
    parts.append(fin_flat(pyramid_band('atacr_el_f1', 'y', 1.020, 1.372, 0.792, 16, 0.025, rows=2, c=(xc, 0)), ms['knurlBlack']))
    # windage cap right
    parts.append(fin(lathe_axis('atacr_wd', [
        (0.76, 0.0), (0.76, 0.66), (0.92, 0.70), (0.92, 0.725),
        (1.20, 0.730), (1.27, 0.700), (1.29, 0.620), (1.29, 0.0)], (xc, 0, 0), 'z', 36), ms['anoBlack']))
    parts.append(fin_flat(pyramid_band('atacr_wd_f', 'z', 0.960, 1.195, 0.750, 16, 0.023, rows=2, c=(xc, 0)), ms['knurlBlack']))
    # left dial
    parts.append(fin(lathe_axis('atacr_il', [
        (0.72, 0.0), (0.72, 0.78), (0.88, 0.835), (1.02, 0.840), (1.04, 0.800), (1.32, 0.800), (1.34, 0.775), (1.34, 0.0)], (xc, 0, 0), '-z', 36), ms['anoBlack']))
    parts.append(fin_flat(pyramid_band('atacr_il_f', 'z', -1.335, -1.035, 0.854, 16, 0.025, rows=2, c=(xc, 0)), ms['knurlBlack']))
    parts.append(fin(cyl('atacr_il_face', (xc, 0, -1.342), (0, 0, -1), 0.775, 0.012, 48), ms['anoBlack2']))
    save_part('optics_atacr18.glb', parts)

# ==============================================================================
# Trijicon Credo 1-6x24 (CR624-C-2900015) - 10.9" L, 30mm tube
# Traced from extra/credo15_tj_270.jpg (objective left) and credo16_1.jpg (3/4).
# ==============================================================================
def build_credo16():
    reset(); ms = make_mats(); parts = []
    L = 10.9; xf = L / 2; xr = -L / 2
    rT = 30 / 25.4 / 2
    prof = [
        (xf, 0.540), (5.38, 0.575), (5.30, 0.586),
        (4.40, 0.588), (4.36, 0.582), (4.31, 0.582), (4.27, 0.588),      # seam ring
        (2.30, rT),
        (-1.66, rT),
        (-1.72, 0.640), (-1.80, 0.720), (-1.86, 0.800),
        (-1.90, 0.860), (-2.16, 0.870),                                  # mag ring base
        (-2.22, 0.830), (-2.52, 0.835),
        (-2.58, 0.850), (-2.98, 0.855),                                  # eyepiece barrel
        (-4.55, 0.855),
        (-4.62, 0.800), (-4.68, 0.780),
        (-4.74, 0.800), (-4.80, 0.850), (-4.86, 0.865),                  # rear diopter ring
        (-5.20, 0.868), (-5.30, 0.840), (-5.38, 0.700), (xr, 0.560),
    ]
    parts.append(fin(lathe_body('credo_body', prof, xf, xr, 0.50, 0.66, xf - 0.30, xr + 0.26, 40), ms['anoBlack']))
    lens(parts, ms, 'credo', xf, xr, 0.50, 0.66, depth_f=0.62, depth_r=0.40)
    # magnification ring: wide, plain sloped front shoulder, two rows of long chunky axial ribs with a groove between
    parts.append(fin(lathe_x_at('credo_magbase', [
        (-2.60, 0.80), (-2.60, 0.880), (-2.56, 0.905),
        (-1.86, 0.905),
        (-1.76, 0.860), (-1.66, 0.760), (-1.60, 0.66), (-1.58, rT)], segs=48), ms['anoBlack']))
    for nm, a0, a1 in (('credo_mag1', -2.55, -2.225), ('credo_mag2', -2.185, -1.875)):
        rb = rib_band(nm, 'x', a0, a1, 0.945, 18, 0.036, duty=0.52)
        parts.append(fin_flat(rb, ms['knurlBlack']))
    # rear diopter ring: same chunky ribs
    rb = rib_band('credo_rear', 'x', -5.24, -4.80, 0.905, 20, 0.042, duty=0.52)
    parts.append(fin_flat(rb, ms['knurlBlack']))
    # longer throw lever on the front collar of the mag ring, angled up and to the left (credo16_1.jpg)
    a = math.radians(62.0); dy, dz = math.cos(a), -math.sin(a)
    xl = -1.84
    dd = (0, dy, dz)
    parts.append(fin(cyl('credo_lev_base', (xl, dy * 0.88, dz * 0.88), dd, 0.085, 0.12, 16), ms['anoBlack2'], 0.01, 1))
    # narrower neck, then thicker wider ribbed head
    parts.append(fin(cyl('credo_lev_neck', (xl, dy * 0.97, dz * 0.97), dd, 0.080, 0.12, 16), ms['anoBlack2']))
    lev = rib_band('credo_lev', dd, 1.02, 1.36, 0.135, 12, 0.022, duty=0.5)
    lev.location = V(xl, 0, 0)
    parts.append(fin_flat(lev, ms['knurlBlack']))
    parts.append(fin(cyl('credo_lev_tip', (xl, dy * 1.365, dz * 1.365), dd, 0.112, 0.018, 20), ms['anoBlack2'], 0.006, 1))

    xc = 1.66
    parts.append(fin(saddle_round('credo_saddle', xc, 0.62, 0.74, 0.64, -0.68, ch_end=0.20, shoulder_r=rT), ms['anoBlack']))
    # elevation cap: smooth lower collar, straight-slot band, groove, lipped cap with scalloped rim, domed top (approx, traced)
    parts.append(fin(lathe_axis('credo_el', [
        (0.58, 0.0), (0.58, 0.560), (0.80, 0.565), (0.82, 0.575),
        (0.93, 0.578), (0.945, 0.555),
        (1.17, 0.555), (1.185, 0.585),
        (1.275, 0.590), (1.285, 0.565),
        (1.335, 0.560), (1.350, 0.545), (1.356, 0.500), (1.356, 0.0)], (xc, 0, 0), 'y', 36), ms['anoBlack']))
    parts.append(fin_flat(slot_band('credo_el_kn', 'y', 0.950, 1.168, 0.612, 24, 0.042, duty=0.5, c=(xc, 0)), ms['knurlBlack']))
    parts.append(fin_flat(scallop_disc_edge('credo_el_lip', 'y', 1.190, 1.272, 0.626, 24, 0.046, c=(xc, 0)), ms['knurlBlack']))
    parts.append(fin_flat(scallop_disc_edge('credo_el_top', 'y', 1.290, 1.348, 0.612, 24, 0.050, c=(xc, 0)), ms['knurlBlack']))
    # windage right
    parts.append(fin(lathe_axis('credo_wd', [
        (0.64, 0.0), (0.64, 0.56), (0.74, 0.575), (0.76, 0.640),
        (1.20, 0.640), (1.22, 0.600), (1.22, 0.0)], (xc, 0, 0), 'z', 36), ms['anoBlack']))
    parts.append(fin_flat(scallop_disc_edge('credo_wd_sc', 'z', 0.77, 1.19, 0.672, 20, 0.052, c=(xc, 0)), ms['knurlBlack']))
    parts.append(fin(cyl('credo_wd_face', (xc, 0, 1.224), (0, 0, 1), 0.590, 0.010, 48), ms['anoBlack2']))
    # left illumination dial: scalloped coin edge, round face
    parts.append(fin(lathe_axis('credo_il', [
        (0.64, 0.0), (0.64, 0.62), (0.78, 0.72), (1.12, 0.725), (1.17, 0.690), (1.17, 0.0)], (xc, 0, 0), '-z', 36), ms['anoBlack']))
    parts.append(fin_flat(scallop_disc_edge('credo_il_sc', 'z', -1.165, -0.80, 0.760, 20, 0.060, c=(xc, 0)), ms['knurlBlack']))
    parts.append(fin(cyl('credo_il_face', (xc, 0, -1.174), (0, 0, -1), 0.640, 0.010, 48), ms['anoBlack2']))
    parts.append(fin(cyl('credo_il_face2', (xc, 0, -1.181), (0, 0, -1), 0.520, 0.006, 48), ms['anoBlack']))
    save_part('optics_credo16.glb', parts)

BUILDERS = {'optics_nx8': build_nx8, 'optics_atacr18': build_atacr18, 'optics_credo16': build_credo16}

if __name__ == '__main__':
    for name, fn in BUILDERS.items():
        if TARGETS is None or name in TARGETS:
            fn()
