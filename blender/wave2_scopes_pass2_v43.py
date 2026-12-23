"""Wave 2 (v43) STAGE 1 — SECOND SHAPE PASS on 5 optics:
  optics_slx1x, optics_slx3x (prisms incl. mount, rail top y=0)
  optics_credo16, optics_nx8 (CAPPED C654), optics_atacr18 (bare LPVOs, axis y=0, x=0 midpoint)

Frame: BMG inch frame (+x muzzle, +y up, +z right). Same materials/export as wave2_optics_rough_v43.py.
Silhouettes traced from real photos (see /workspace/bmg-scratch/wave2-scopes-notes.md). No logos/text.
Usage: blender -b --python blender/wave2_scopes_pass2_v43.py -- <out_dir> [part_names...]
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
    'anoBlack':   ((0.048, 0.050, 0.055), 0.72, 0.38),
    'anoBlack2':  ((0.078, 0.081, 0.088), 0.65, 0.44),
    'knurlBlack': ((0.038, 0.040, 0.045), 0.75, 0.50),
    'serrBlack':  ((0.042, 0.044, 0.049), 0.72, 0.46),
    'rubber':     ((0.030, 0.031, 0.035), 0.04, 0.84),
    'glass':      ((0.10,  0.18,  0.22 ), 0.15, 0.06),
    'lensCoat':   ((0.08,  0.26,  0.22 ), 0.25, 0.08),
    'steel':      ((0.36,  0.37,  0.40 ), 0.88, 0.28),
    'hole':       ((0.010, 0.010, 0.012), 0.10, 0.92),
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
    print(f'Built {filename} ({sum(tris(o) for o in parts)} tris)')

# ==============================================================================
# LPVO shared pieces
# ==============================================================================
def lpvo_body(parts, ms, name, prof, lens_f, lens_r, rf, rr):
    parts.append(fin(lathe_x_at(name + '_body', prof, 0, 0, 36), ms['anoBlack']))
    parts.append(fin(cyl(name + '_obj_lens', (lens_f, 0, 0), 'x', rf, 0.02, 28), ms['lensCoat']))
    parts.append(fin(cyl(name + '_ocu_lens', (lens_r, 0, 0), 'x', rr, 0.02, 28), ms['glass']))

def saddle_nf(parts, ms, name, xc, half_len, rT, hw, hh, yb):
    """Nightforce saddle: rounded block around the tube, chamfered ends."""
    st = [(xc + half_len, rrect_sec(rT + 0.02, 0.0, rT + 0.02, rT * 0.6)),
          (xc + half_len - 0.16, rrect_sec(hw, (hh + yb) / 2, (hh - yb) / 2, 0.22)),
          (xc - half_len + 0.16, rrect_sec(hw, (hh + yb) / 2, (hh - yb) / 2, 0.22)),
          (xc - half_len, rrect_sec(rT + 0.02, 0.0, rT + 0.02, rT * 0.6))]
    parts.append(fin(loft_x(name + '_saddle', st), ms['anoBlack'], 0.02, 1))

def nf_capped_turret(parts, ms, name, xc, yb, r_lo, r_hi, h, n=18):
    """Capped NF turret: smooth lower collar, diamond-grip ring, slightly domed cap."""
    parts.append(fin(cyl(name + '_col', (xc, yb + 0.07, 0), 'y', r_lo, 0.14, 32), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched(name + '_grip', (xc, 0, 0), 'y', yb + 0.13, yb + h - 0.07, r_hi, n, 0.045, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(lathe_axis(name + '_cap', [(yb + h - 0.08, r_hi - 0.02), (yb + h - 0.02, r_hi - 0.05), (yb + h + 0.02, r_hi - 0.16), (yb + h + 0.035, 0.0)], (xc, 0, 0), 'y', 32), ms['anoBlack2']))

def nf_lever(parts, ms, name, x, r_ring, ang_deg):
    """Nightforce short repositionable PTL: small socket + short cylinder with hex socket end."""
    a = math.radians(ang_deg); dy, dz = math.cos(a), math.sin(a)
    ax = (0.0, dy, dz)
    parts.append(fin(cyl(name + '_sock', (x, dy * (r_ring + 0.02), dz * (r_ring + 0.02)), ax, 0.105, 0.10, 14), ms['anoBlack2'], 0.01, 1))
    parts.append(fin(cyl(name + '_body', (x, dy * (r_ring + 0.17), dz * (r_ring + 0.17)), ax, 0.082, 0.24, 14), ms['anoBlack'], 0.01, 1))
    parts.append(fin(cyl(name + '_tip', (x, dy * (r_ring + 0.30), dz * (r_ring + 0.30)), ax, 0.092, 0.05, 14), ms['anoBlack2'], 0.008, 1))

# ==============================================================================
# Nightforce NX8 1-8x24 F1 CAPPED (C654) — 8.7" L, 30mm tube
# ==============================================================================
def build_nx8():
    reset(); ms = make_mats(); parts = []
    L = 8.7; xf = L / 2; xr = -L / 2
    rT = 30 / 25.4 / 2
    prof = [
        (xf - 0.30, 0.0), (xf - 0.30, 0.50), (xf, 0.50), (xf, rT - 0.01), (xf - 0.04, rT),
        (-1.55, rT),
        (-1.62, 0.66), (-1.98, 0.665),
        (-1.98, 0.70), (-2.46, 0.71),
        (-2.46, 0.675), (-2.60, 0.69),
        (-2.66, 0.735), (-3.02, 0.745),
        (-3.08, 0.765), (-3.95, 0.79), (xr + 0.06, 0.79), (xr, 0.75),
        (xr, 0.62), (xr + 0.25, 0.62), (xr + 0.25, 0.0)
    ]
    lpvo_body(parts, ms, 'nx8', prof, xf - 0.28, xr + 0.23, 0.49, 0.61)
    parts.append(fin(notched('nx8_mag', (0, 0, 0), 'x', -2.50, -2.00, 0.755, 22, 0.05, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(lathe_x_at('nx8_magfront', [(-1.66, 0.64), (-1.70, 0.70), (-1.98, 0.70), (-2.00, 0.66)], 0, 0, 36), ms['anoBlack']))
    parts.append(fin(notched('nx8_diop', (0, 0, 0), 'x', -3.04, -2.66, 0.79, 22, 0.045, 'vee', 0.02), ms['knurlBlack']))
    nf_lever(parts, ms, 'nx8_ptl', -2.14, 0.75, 62.0)

    xc = 0.86
    saddle_nf(parts, ms, 'nx8', xc, 0.74, rT, 0.84, 0.64, -0.70)
    yb = 0.56
    parts.append(fin(cyl('nx8_el_col', (xc, yb + 0.06, 0), 'y', 0.62, 0.12, 32), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched('nx8_el_dial', (xc, 0, 0), 'y', yb + 0.11, yb + 0.86, 0.64, 16, 0.07, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(lathe_axis('nx8_el_top', [(yb + 0.85, 0.60), (yb + 0.90, 0.60), (yb + 0.91, 0.54), (yb + 0.91, 0.0)], (xc, 0, 0), 'y', 32), ms['anoBlack2']))
    parts.append(fin(cyl('nx8_wd_col', (xc, 0, 0.80), 'z', 0.60, 0.10, 32), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched('nx8_wd', (xc, 0, 0), 'z', 0.84, 1.24, 0.65, 18, 0.05, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(lathe_axis('nx8_wd_cap', [(1.23, 0.63), (1.29, 0.59), (1.33, 0.44), (1.345, 0.0)], (xc, 0, 0), 'z', 32), ms['anoBlack2']))
    parts.append(fin(notched('nx8_il', (xc, 0, 0), '-z', 0.80, 1.22, 0.70, 20, 0.055, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(cyl('nx8_il_face', (xc, 0, -1.225), (0, 0, -1), 0.62, 0.02, 32), ms['anoBlack2']))
    save_part('optics_nx8.glb', parts)

# ==============================================================================
# Nightforce ATACR 1-8x24 F1 (C653) — 10.1" L, 34mm tube
# ==============================================================================
def build_atacr18():
    reset(); ms = make_mats(); parts = []
    L = 10.1; xf = L / 2; xr = -L / 2
    rT = 34 / 25.4 / 2
    prof = [
        (xf - 0.34, 0.0), (xf - 0.34, 0.56), (xf, 0.56), (xf, rT - 0.01), (xf - 0.04, rT),
        (-1.30, rT),
        (-1.75, 0.72),
        (-1.82, 0.79), (-2.30, 0.80),
        (-2.36, 0.80), (-2.52, 0.83),
        (-2.58, 0.86), (-2.98, 0.875),
        (-3.05, 0.885), (-4.30, 0.905), (xr + 0.06, 0.905), (xr, 0.87),
        (xr, 0.70), (xr + 0.28, 0.70), (xr + 0.28, 0.0)
    ]
    lpvo_body(parts, ms, 'atacr', prof, xf - 0.32, xr + 0.26, 0.55, 0.69)
    parts.append(fin(notched('atacr_mag', (0, 0, 0), 'x', -2.32, -1.84, 0.865, 24, 0.055, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(notched('atacr_diop', (0, 0, 0), 'x', -3.00, -2.58, 0.915, 24, 0.05, 'vee', 0.02), ms['knurlBlack']))
    nf_lever(parts, ms, 'atacr_ptl', -1.98, 0.86, 62.0)

    xc = 0.95
    saddle_nf(parts, ms, 'atacr', xc, 0.84, rT, 0.90, 0.74, -0.80)
    yb = 0.66
    parts.append(fin(cyl('atacr_el_col', (xc, yb + 0.05, 0), 'y', 0.76, 0.10, 32), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched('atacr_el_ring', (xc, 0, 0), 'y', yb + 0.09, yb + 0.50, 0.84, 20, 0.06, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(lathe_axis('atacr_el_cap', [(yb + 0.49, 0.80), (yb + 0.54, 0.87), (yb + 0.62, 0.87), (yb + 0.66, 0.80), (yb + 0.68, 0.50), (yb + 0.68, 0.0)], (xc, 0, 0), 'y', 32), ms['anoBlack2']))
    parts.append(fin(cyl('atacr_wd_col', (xc, 0, 0.86), 'z', 0.68, 0.10, 32), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched('atacr_wd', (xc, 0, 0), 'z', 0.90, 1.30, 0.73, 22, 0.055, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(lathe_axis('atacr_wd_cap', [(1.29, 0.71), (1.35, 0.66), (1.39, 0.50), (1.405, 0.0)], (xc, 0, 0), 'z', 32), ms['anoBlack2']))
    parts.append(fin(notched('atacr_il', (xc, 0, 0), '-z', 0.86, 1.32, 0.80, 22, 0.06, 'vee', 0.02), ms['knurlBlack']))
    parts.append(fin(cyl('atacr_il_face', (xc, 0, -1.325), (0, 0, -1), 0.71, 0.02, 32), ms['anoBlack2']))
    save_part('optics_atacr18.glb', parts)



# ==============================================================================
# Trijicon Credo 1-6x24 SFP (CR624-C-2900015) — 10.9" L, 30mm tube
# Traced from trijicon.com CR624-C-2900015_90 / _270 / _TOP / _0 views.
# Side: tube 136 px; length 1305 px = 10.9" -> 119.7 px/in.
# ==============================================================================
def credo_turret(parts, ms, name, xc, axis, s0, r_neck, r_top, h, n=20):
    """Low capped Credo adjuster: smooth neck, straight-knurled (square slot) ring, low domed cap."""
    ax = axis if s0 > 0 else '-z'
    parts.append(fin(cyl(name + '_neck', (xc, (0.0 if axis == 'z' else s0 + 0.06), (s0 + 0.06 if axis == 'z' else 0.0)), axis, r_neck, 0.14, 28), ms['anoBlack'], 0.01, 1))
    a0 = abs(s0)
    parts.append(fin(notched(name + '_kn', (xc, 0, 0), ax, a0 + 0.11, a0 + h - 0.10, r_top, n, 0.035, 'rect', 0.015), ms['knurlBlack']))
    prof = [(a0 + h - 0.11, r_top + 0.015), (a0 + h - 0.02, r_top + 0.015), (a0 + h + 0.05, r_top - 0.10), (a0 + h + 0.075, 0.0)]
    parts.append(fin(lathe_axis(name + '_cap', prof, (xc, 0, 0), ax, 32), ms['anoBlack2']))

def build_credo16():
    reset(); ms = make_mats(); parts = []
    L = 10.9; xf = L / 2; xr = -L / 2
    rT = 30 / 25.4 / 2
    rO = 0.585          # objective OD ~ same as tube (photo 133-136 px)
    prof = [
        (xf - 0.30, 0.0), (xf - 0.30, 0.47), (xf, 0.47), (xf, rO - 0.02), (xf - 0.05, rO),
        (-1.50, rT),
        (-1.62, 0.66),
        (-1.70, 0.80), (-4.86, 0.815),         # smooth eyepiece barrel
        (-4.90, 0.83), (xr + 0.05, 0.83), (xr, 0.80),   # rear diopter ring base
        (xr, 0.64), (xr + 0.26, 0.64), (xr + 0.26, 0.0)
    ]
    lpvo_body(parts, ms, 'credo', prof, xf - 0.28, xr + 0.24, 0.46, 0.63)
    # magnification ring: wide, square grip slots, at front of eyepiece
    parts.append(fin(notched('credo_mag', (0, 0, 0), 'x', -1.98, -1.66, 0.905, 24, 0.05, 'rect', 0.015), ms['knurlBlack']))
    parts.append(fin(lathe_x_at('credo_magbase', [(-1.66, 0.70), (-1.66, 0.86), (-1.98, 0.86), (-1.98, 0.80)], 0, 0, 36), ms['anoBlack']))
    # diopter ring (square slots) and rear grip ring
    parts.append(fin(notched('credo_rear', (0, 0, 0), 'x', xr + 0.02, -4.90, 0.865, 30, 0.035, 'rect', 0.012), ms['serrBlack']))
    # repositionable mag lever: short stubby post with knob, on the mag ring, left side angled up/back
    a = math.radians(62.0); dy, dz = math.cos(a), math.sin(a)
    xl = -1.82
    def lp(t, back):  # point at distance t from axis along lever dir, shifted back by 'back'
        return (xl - back, dy * t, dz * t)
    parts.append(fin(cyl('credo_lev_base', lp(0.90, 0.0), (0, dy, dz), 0.11, 0.10, 12), ms['anoBlack2'], 0.01, 1))
    lev = hull('credo_lev', [lp(t, b) + (0,) if False else (lp(t, b)[0] + dx, lp(t, b)[1], lp(t, b)[2])
                            for t, b in ((0.90, 0.0), (1.20, 0.12)) for dx in (-0.08, 0.08)]
                           + [(lp(t, b)[0] + dx, lp(t, b)[1] + oy, lp(t, b)[2] + oz)
                              for t, b in ((0.90, 0.0), (1.20, 0.12)) for dx in (-0.08, 0.08)
                              for oy, oz in ((-0.05 * dz, 0.05 * dy), (0.05 * dz, -0.05 * dy))])
    parts.append(fin(lev, ms['anoBlack'], 0.015, 1))

    # saddle: rounded body, slightly wider than tube
    xc = 1.30
    st = [(xc + 0.66, rrect_sec(rT + 0.02, 0, rT + 0.02, 0.3)),
          (xc + 0.52, rrect_sec(0.72, 0.0, 0.66, 0.26)),
          (xc - 0.52, rrect_sec(0.72, 0.0, 0.66, 0.26)),
          (xc - 0.66, rrect_sec(rT + 0.02, 0, rT + 0.02, 0.3))]
    parts.append(fin(loft_x('credo_saddle', st), ms['anoBlack'], 0.02, 1))
    # low capped elevation: top ~1.35" above axis (photo)
    credo_turret(parts, ms, 'credo_el', xc, 'y', 0.56, 0.46, 0.52, 0.72, 20)
    # windage (right) capped, illumination (left) large dial
    parts.append(fin(cyl('credo_wd_neck', (xc, 0, 0.66), 'z', 0.46, 0.14, 28), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched('credo_wd', (xc, 0, 0), 'z', 0.72, 1.10, 0.52, 20, 0.035, 'rect', 0.015), ms['knurlBlack']))
    parts.append(fin(lathe_axis('credo_wd_cap', [(1.09, 0.535), (1.18, 0.535), (1.25, 0.42), (1.275, 0.0)], (xc, 0, 0), 'z', 32), ms['anoBlack2']))
    parts.append(fin(cyl('credo_il_neck', (xc, 0, -0.66), 'z', 0.50, 0.14, 28), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched('credo_il', (xc, 0, 0), '-z', 0.72, 1.16, 0.58, 20, 0.045, 'rect', 0.015), ms['knurlBlack']))
    parts.append(fin(cyl('credo_il_face', (xc, 0, -1.165), (0, 0, -1), 0.50, 0.02, 28), ms['anoBlack2']))
    save_part('optics_credo16.glb', parts)




# ==============================================================================
# MicroPrism shared pieces (rail top y = 0)
# ==============================================================================
def xprism_z(name, poly_xy, z0, z1):
    """Extrude a polygon of (x, y) points along z from z0 to z1 (model frame)."""
    bm = bmesh.new()
    a = [bm.verts.new(V(x, y, z0)) for x, y in poly_xy]
    b = [bm.verts.new(V(x, y, z1)) for x, y in poly_xy]
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    n = len(poly_xy)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def pa_clamp(parts, ms, name, x0, x1, bolts, z_half=0.50, style='round'):
    base = [(-z_half, 0.0), (z_half, 0.0), (z_half, 0.20), (z_half - 0.10, 0.30), (-(z_half - 0.10), 0.30), (-z_half, 0.20)]
    parts.append(fin(xprism(name + '_base', base, x0, x1), ms['anoBlack'], 0.015, 1))
    parts.append(fin(box(name + '_plate', x0 + 0.02, x1 - 0.02, 0.00, 0.30, -(z_half + 0.08), -z_half + 0.02), ms['anoBlack2'], 0.025, 1))
    for i, bx in enumerate(bolts):
        if style == 'round':
            parts.append(fin(cyl(f'{name}_boss{i}', (bx, 0.13, -(z_half + 0.09)), 'z', 0.20, 0.10, 20), ms['anoBlack'], 0.015, 1))
            parts.append(fin(cyl(f'{name}_head{i}', (bx, 0.13, -(z_half + 0.16)), 'z', 0.145, 0.05, 24), ms['anoBlack2'], 0.012, 1))
            parts.append(fin(cyl(f'{name}_in{i}', (bx, 0.13, -(z_half + 0.187)), (0, 0, -1), 0.095, 0.006, 20), ms['anoBlack']))
        else:
            parts.append(fin(cyl(f'{name}_nut{i}', (bx, 0.13, -(z_half + 0.11)), 'z', 0.19, 0.09, 6), ms['anoBlack2'], 0.012, 1))
            parts.append(fin(cyl(f'{name}_torx{i}', (bx, 0.13, -(z_half + 0.157)), (0, 0, -1), 0.07, 0.006, 12), ms['hole']))

def pa_illum_dial(parts, ms, name, x, yc, z0, r, ln, n=18, style='rect'):
    """Big deeply notched illumination dial on the left (-z)."""
    parts.append(fin(cyl(name + '_neck', (x, yc, -(z0 - 0.02)), 'z', r * 0.80, 0.08, 28), ms['anoBlack'], 0.01, 1))
    parts.append(fin(notched(name, (x, yc, 0), '-z', z0, z0 + ln, r, n, 0.075, style, 0.02), ms['knurlBlack']))
    parts.append(fin(cyl(name + '_face', (x, yc, -(z0 + ln + 0.004)), (0, 0, -1), r - 0.11, 0.012, 28), ms['anoBlack2']))
    parts.append(fin(box(name + '_slot', x - 0.035, x + 0.035, yc - r * 0.55, yc + r * 0.55, -(z0 + ln + 0.03), -(z0 + ln + 0.004)), ms['hole']))

def pa_top_hump(parts, ms, name, xc, yc, r_body_top, hw, hl_f, hl_r, rise, r_cap):
    """Raised rounded turret housing on top of the prism body, with flat capped adjuster."""
    top = yc + r_body_top + rise
    st = [(xc + hl_f, rrect_sec(hw * 0.55, yc + r_body_top * 0.6, 0.10, 0.08)),
          (xc + hl_f * 0.55, rrect_sec(hw, (yc + r_body_top * 0.5 + top - 0.06) / 2, (top - 0.06 - yc - r_body_top * 0.5) / 2, 0.14)),
          (xc - hl_r * 0.55, rrect_sec(hw, (yc + r_body_top * 0.5 + top - 0.06) / 2, (top - 0.06 - yc - r_body_top * 0.5) / 2, 0.14)),
          (xc - hl_r, rrect_sec(hw * 0.55, yc + r_body_top * 0.6, 0.10, 0.08))]
    parts.append(fin(loft_x(name + '_hump', st), ms['anoBlack'], 0.02, 1))
    parts.append(fin(lathe_axis(name + '_cap', [(top - 0.10, r_cap), (top + 0.02, r_cap), (top + 0.05, r_cap - 0.03), (top + 0.05, 0.0)], (xc, 0, 0), 'y', 28), ms['anoBlack2']))
    return top

# ==============================================================================
# Primary Arms SLx 1x MicroPrism — L 2.48", tall straight riser (traced slx1x_k1/k2)
# ==============================================================================
def build_slx1x():
    reset(); ms = make_mats(); parts = []
    yc = 1.64
    # cylindrical housing, flared front objective rim
    prof = [
        (0.84, 0.0), (0.84, 0.42), (1.08, 0.44), (1.14, 0.56), (1.20, 0.65), (1.24, 0.68),
        (1.24, 0.62), (1.12, 0.66), (0.96, 0.645), (0.30, 0.64), (-0.60, 0.64), (-0.98, 0.625),
        (-1.14, 0.61), (-1.24, 0.58), (-1.24, 0.45), (-1.06, 0.43), (-1.06, 0.0)
    ]
    parts.append(fin(lathe_x_at('slx1x_body', prof, yc, 0, 40), ms['anoBlack']))
    parts.append(fin(cyl('slx1x_obj_lens', (0.90, yc, 0), 'x', 0.39, 0.02, 28), ms['lensCoat']))
    parts.append(fin(cyl('slx1x_ocu_lens', (-1.08, yc, 0), 'x', 0.41, 0.02, 28), ms['glass']))
    # rear eyepiece ring lip
    parts.append(fin(lathe_x_at('slx1x_eye', [(-1.22, 0.44), (-1.22, 0.565), (-1.26, 0.55), (-1.26, 0.43)], yc, 0, 32), ms['anoBlack2']))
    # top rounded turret hump
    pa_top_hump(parts, ms, 'slx1x', 0.02, yc, 0.60, 0.46, 0.52, 0.50, 0.17, 0.30)
    # right windage cap
    parts.append(fin(cyl('slx1x_wd', (-0.05, yc + 0.02, 0.58), 'z', 0.24, 0.07, 24), ms['anoBlack2'], 0.015, 1))
    # big deeply scalloped illumination dial, left, rear of centre
    pa_illum_dial(parts, ms, 'slx1x_il', -0.30, yc + 0.02, 0.58, 0.46, 0.26, 16, 'vee')

    # tall sculpted riser: front/rear legs curve, side window
    mnt_poly = [
        (-0.82, -0.16), (0.82, -0.16), (0.82, 0.12), (0.72, 0.26),
        (0.58, 0.36), (0.54, 0.70), (0.58, 0.96), (0.70, 1.06), (-0.70, 1.06),
        (-0.58, 0.96), (-0.54, 0.70), (-0.58, 0.36), (-0.72, 0.26), (-0.82, 0.12)
    ]
    mnt = prism('slx1x_mount', mnt_poly, -0.44, 0.44)
    win = [(-0.26, 0.38), (0.24, 0.38), (0.27, 0.48), (0.25, 0.88), (0.17, 0.95),
           (-0.19, 0.95), (-0.27, 0.88), (-0.29, 0.48)]
    boolean(mnt, prism('slx1x_win', win, -0.60, 0.60), 'DIFFERENCE')
    # shallow sculpted side pockets front and rear of the window
    for nm, z0, z1 in (('l', -0.46, -0.37), ('r', 0.37, 0.46)):
        pass
    parts.append(fin(mnt, ms['anoBlack'], 0.02, 1))
    # top saddle plate under body, wider than riser
    parts.append(fin(box('slx1x_saddle', -0.74, 0.76, 1.02, yc - 0.58, -0.50, 0.50), ms['anoBlack'], 0.025, 1))
    # sculpted side pockets on the riser faces (front and rear of the window)
    for nm, xa, xb in (('f', 0.33, 0.50), ('r', -0.50, -0.33)):
        for sn, z0, z1 in (('l', -0.47, -0.40), ('r', 0.40, 0.47)):
            pk = [(xa, 0.44), (xb, 0.44), (xb - 0.02, 0.90), (xa + 0.02, 0.90)]
            # shallow pocket cut into the outer face
    
    pa_clamp(parts, ms, 'slx1x', -0.82, 0.82, (-0.50, 0.50), 0.50, 'round')
    save_part('optics_slx1x.glb', parts)

# ==============================================================================
# Primary Arms SLx 3x MicroPrism — L 2.95", cantilever riser (traced slx3x_k3 side)
# slx3x_k3: objective left, eyepiece right; ~118 px/in (body length 2.95")
# ==============================================================================
def build_slx3x():
    reset(); ms = make_mats(); parts = []
    yc = 1.535
    # blocky rounded housing: front objective +0.85 .. rear shoulder -1.25
    st = [
        (0.85, 0.62, yc - 0.60, yc + 0.60, 0.55),
        (0.72, 0.66, yc - 0.62, yc + 0.62, 0.56),
        (0.20, 0.67, yc - 0.62, yc + 0.63, 0.50),
        (-0.50, 0.67, yc - 0.60, yc + 0.62, 0.48),
        (-0.95, 0.62, yc - 0.56, yc + 0.58, 0.46),
        (-1.25, 0.58, yc - 0.54, yc + 0.55, 0.44),
    ]
    parts.append(fin(loft_x('slx3x_body', [(x, rrect_sec(hw, (yb + yt) / 2, (yt - yb) / 2, min(cr, hw * 0.9))) for x, hw, yb, yt, cr in st]), ms['anoBlack'], 0.02, 1))
    parts.append(fin(lathe_x_at('slx3x_bezel', [(0.52, 0.45), (0.52, 0.62), (0.82, 0.635), (0.86, 0.60), (0.86, 0.45)], yc, 0, 36), ms['anoBlack']))
    parts.append(fin(cyl('slx3x_obj_lens', (0.56, yc, 0), 'x', 0.44, 0.02, 28), ms['lensCoat']))
    # stepped eyepiece: shoulder ring, smaller ribbed diopter ring
    parts.append(fin(lathe_x_at('slx3x_eye1', [(-1.22, 0.0), (-1.22, 0.575), (-1.70, 0.57), (-1.74, 0.54), (-1.74, 0.0)], yc, 0, 32), ms['anoBlack']))
    parts.append(fin(notched('slx3x_diop', (0, yc, 0), 'x', -2.10, -1.74, 0.52, 20, 0.035, 'rect', 0.015), ms['serrBlack']))
    parts.append(fin(cyl('slx3x_ocu_lens', (-2.04, yc, 0), 'x', 0.40, 0.02, 28), ms['glass']))
    # raised turret hump
    pa_top_hump(parts, ms, 'slx3x', -0.14, yc, 0.60, 0.42, 0.50, 0.52, 0.24, 0.27)
    parts.append(fin(cyl('slx3x_wd', (-0.20, yc, 0.63), 'z', 0.25, 0.07, 24), ms['anoBlack2'], 0.015, 1))
    pa_illum_dial(parts, ms, 'slx3x_il', 0.20, yc - 0.02, 0.64, 0.40, 0.22, 18, 'vee')

    # cantilever: thick solid arm, traced from slx3x_k3 side photo (objective left = +x).
    # clamp front ~1.6" ahead of the objective face; arm top slopes up and back to a flat shelf under the body.
    mnt_poly = [
        (2.46, -0.16), (2.46, 0.28), (2.26, 0.38),     # clamp front
        (1.30, 0.60), (0.30, 0.82),                    # arm top rising backward
        (-0.95, 0.86), (-0.95, 1.00),                  # up to shelf under body
        (-1.10, 1.00), (-1.10, 0.84),                  # shelf rear
        (-0.30, 0.72), (0.20, 0.58), (0.62, 0.30),     # thick underside sloping down to clamp
        (0.62, -0.16)
    ]
    mnt = prism('slx3x_mount', mnt_poly, -0.48, 0.48)
    # shallow sculpted recess on both sides of the arm
    rec = [(2.00, 0.38), (1.30, 0.52), (0.40, 0.70), (0.20, 0.68), (0.20, 0.60), (1.25, 0.44), (1.90, 0.30)]
    boolean(mnt, prism('slx3x_rec_l', rec, -0.52, -0.43), 'DIFFERENCE')
    boolean(mnt, prism('slx3x_rec_r', rec, 0.43, 0.52), 'DIFFERENCE')
    parts.append(fin(mnt, ms['anoBlack'], 0.02, 1))
    pa_clamp(parts, ms, 'slx3x', 0.20, 2.48, (0.62, 1.98), 0.52, 'hex')
    save_part('optics_slx3x.glb', parts)

BUILDERS = {
    'optics_slx1x': build_slx1x,
    'optics_slx3x': build_slx3x,
    'optics_credo16': build_credo16,
    'optics_nx8': build_nx8,
    'optics_atacr18': build_atacr18,
}

if __name__ == '__main__':
    for name, fn in BUILDERS.items():
        if TARGETS is None or name in TARGETS:
            fn()
