"""Wave 2 (v43) STAGE 2 DETAIL PASS (from the approved Stage 1 rebuild) — 4 Optics (Sheet 1):
  1. optics_g33.glb     (EOTech G33 3x Magnifier on STS mount — 4.00" L, y=1.69")
  2. optics_g45.glb     (EOTech G45 5x Magnifier on STS mount — 3.90" L, y=1.69")
  3. optics_aems.glb    (Holosun AEMS on lower-1/3 skeletonized mount — 2.20" L, y=1.63")
  4. optics_romeo4t.glb (Sig Sauer ROMEO4T-Pro on 1/2" hex mount — 2.66" L, y=1.41" absolute co-witness)

Frame: BMG inch frame (+x muzzle, +y up, +z right).
Origin (0,0,0) = Picatinny rail top under mount center.
No brand logos or trademark text on any mesh.
Usage: blender -b --python blender/wave2_optics_rebuild4_v43.py -- <out_dir> [part_names...]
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
    'anoBlack':   ((0.013, 0.0135, 0.015), 0.25, 0.55),
    'anoBlack2':  ((0.020, 0.021, 0.023), 0.22, 0.55),
    'knurlBlack': ((0.012, 0.0125, 0.014), 0.20, 0.58),
    'serrBlack':  ((0.013, 0.0135, 0.015), 0.22, 0.55),
    'rubber':     ((0.030, 0.031, 0.035), 0.04, 0.84),
    'glass':      ((0.10,  0.18,  0.22 ), 0.15, 0.06),
    'lensCoat':   ((0.08,  0.26,  0.22 ), 0.25, 0.08),
    'amberLens':  ((0.46,  0.14,  0.07 ), 0.20, 0.10),
    'purpleCoat': ((0.16, 0.05, 0.20), 0.30, 0.08),
    'r4tLens':    ((0.030, 0.020, 0.028), 0.10, 0.08),
    'r4tBody':    ((0.040, 0.040, 0.042), 0.15, 0.56),
    'r4tBody2':   ((0.048, 0.048, 0.050), 0.15, 0.56),   # ROMEO4T lens: dark, faint purple-brown tint
    'ember':      ((0.55,  0.14,  0.05 ), 0.20, 0.10),
    'solar':      ((0.04,  0.07,  0.16 ), 0.30, 0.15),
    'solarDark':  ((0.012, 0.015, 0.028), 0.05, 0.60),
    'redCoat':    ((0.40,  0.07,  0.10 ), 0.20, 0.08),
    'screwBlack': ((0.030, 0.031, 0.034), 0.45, 0.45),
    'steel':      ((0.44,  0.46,  0.50 ), 0.90, 0.24),
    'hole':       ((0.010, 0.010, 0.012), 0.10, 0.92),
    'aemsBody':   ((0.096, 0.097, 0.101), 0.08, 0.60),  # AEMS housing, near-black satin, a little lighter than prisms
    'aemsBody2':  ((0.110, 0.111, 0.115), 0.08, 0.60),
    'roseLens':   ((0.075, 0.030, 0.036), 0.10, 0.08),   # dark rose front glass
    'roseLensR':  ((0.055, 0.028, 0.034), 0.10, 0.08),
    'polymer':    ((0.045, 0.047, 0.052), 0.03, 0.68),
}

def make_mats():
    ms = {}
    for name, (rgb, met, rough) in OPT_RGB.items():
        cc = 0.8 if name in ('glass', 'lensCoat', 'amberLens', 'ember', 'solar', 'redCoat', 'roseLens', 'roseLensR', 'purpleCoat', 'r4tLens') else 0.0
        ms[name] = material(name, rgb, met, rough, clearcoat=cc)
    return ms

def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob

def triangulate(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.to_mesh(ob.data); bm.free()
    return ob

def drop_slivers(ob, amin=1e-7):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bad = [f for f in bm.faces if f.calc_area() < amin]
    if bad: bmesh.ops.delete(bm, geom=bad, context='FACES')
    bm.to_mesh(ob.data); bm.free()
    return ob

def fin(ob, mat, bev=0.0, segs=2, ang=35):
    clean(ob)
    if bev > 0:
        bevel(ob, bev, segs, ang)
    drop_slivers(ob)
    triangulate(ob)
    finish_normals(ob)
    set_mat(ob, mat)
    return ob

def lathe_x_at(name, prof, y0=0.0, z0=0.0, segs=36):
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(V(x, y0 + r * ca, z0 + r * sa)) for x, r in prof])
    n = len(prof)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def loft_x(name, stations, cap_start=True, cap_end=True):
    bm = bmesh.new(); rings = []
    for x, sec in stations:
        rings.append([bm.verts.new(V(x, y, z)) for z, y in sec])
    m = len(rings[0])
    if cap_start:
        bm.faces.new(rings[0])
    if cap_end:
        bm.faces.new(list(reversed(rings[-1])))
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def extrude_x(name, poly_zy, x0, x1):
    """Extrude a 2D polygon in (z, y) plane along X from x0 to x1."""
    return loft_x(name, [(x0, poly_zy), (x1, poly_zy)])

def extrude_y(name, poly_xz, y0, y1):
    """Extrude a 2D polygon in (x, z) plane along Y from y0 to y1."""
    bm = bmesh.new()
    lo = [bm.verts.new(V(x, y0, z)) for x, z in poly_xz]
    hi = [bm.verts.new(V(x, y1, z)) for x, z in poly_xz]
    n = len(poly_xz)
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def fluted_ring_x(name, x0, x1, yc, zc, r_in, r_val, r_out, n_flutes=16, bevel_x=0.03):
    """Hollow coarsely fluted/lobed ring along X (e.g., G33/G45 eyepiece diopter ring)."""
    pts_per = 4  # valley, rise, crest, fall
    N = n_flutes * pts_per
    def ring_pts(r_v, r_o):
        sec = []
        for i in range(n_flutes):
            for k, frac, rr in [(0, 0.0, r_v), (1, 0.22, r_o), (2, 0.58, r_o), (3, 0.80, r_v)]:
                ang = 2.0 * math.pi * (i + frac) / n_flutes
                sec.append((zc + rr * math.sin(ang), yc + rr * math.cos(ang)))
        return sec
    def circle_pts(r):
        sec = []
        for i in range(n_flutes):
            for frac in (0.0, 0.22, 0.58, 0.80):
                ang = 2.0 * math.pi * (i + frac) / n_flutes
                sec.append((zc + r * math.sin(ang), yc + r * math.cos(ang)))
        return sec

    r_cham = 0.5 * (r_val + r_out) - 0.02
    st = [
        (x0, circle_pts(r_in)),
        (x0, circle_pts(r_cham)),
        (x0 + bevel_x, ring_pts(r_val, r_out)),
        (x1 - bevel_x, ring_pts(r_val, r_out)),
        (x1, circle_pts(r_cham)),
        (x1, circle_pts(r_in)),
    ]
    bm = bmesh.new(); rings = []
    for x, sec in st:
        rings.append([bm.verts.new(V(x, y, z)) for z, y in sec])
    M = len(rings[0])
    # Connect consecutive rings and wrap last to first to close hollow bore
    for s in range(len(rings)):
        r0 = rings[s]
        r1 = rings[(s + 1) % len(rings)]
        for i in range(M):
            j = (i + 1) % M
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def lobed_turret(name, center, axis, r_out=0.25, h=0.21, n_lobes=8):
    """Coarsely lobed EOTech-style windage/elevation turret with equatorial groove & domed top."""
    # Build in local Y-up space (y=0..h), then rotate to target axis and translate
    bm = bmesh.new()
    def lobed_sec(r_val, r_pk):
        pts = []
        for i in range(n_lobes):
            for frac, rr in [(0.0, r_val), (0.20, r_pk), (0.60, r_pk), (0.80, r_val)]:
                a = 2.0 * math.pi * (i + frac) / n_lobes
                pts.append((rr * math.cos(a), rr * math.sin(a)))
        return pts
    def circ_sec(r):
        pts = []
        for i in range(n_lobes):
            for frac in (0.0, 0.20, 0.60, 0.80):
                a = 2.0 * math.pi * (i + frac) / n_lobes
                pts.append((r * math.cos(a), r * math.sin(a)))
        return pts

    r_v = r_out * 0.84
    r_g = r_out * 0.78
    stations = [
        (0.00, circ_sec(r_g)),
        (0.02, lobed_sec(r_v, r_out)),
        (h * 0.36, lobed_sec(r_v, r_out)),
        (h * 0.43, circ_sec(r_g)),
        (h * 0.56, circ_sec(r_g)),
        (h * 0.63, lobed_sec(r_v, r_out)),
        (h * 0.86, lobed_sec(r_v, r_out)),
        (h * 0.94, circ_sec(r_out * 0.74)),
        (h * 1.00, circ_sec(r_out * 0.46)),
    ]
    rings = []
    for yy, sec in stations:
        rings.append([bm.verts.new(Vector((x, z, yy))) for x, z in sec])
    M = len(rings[0])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(M):
            j = (i + 1) % M
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Rotate Blender +Z (local axis) to model axis
    d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    dv = V(*d).normalized()
    q = Vector((0, 0, 1)).rotation_difference(dv)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=q.to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=V(*center))
    return _obj(name, bm)

def rounded_oct_sec(hw, hh, ch, yc=0.0, zc=0.0, r_bulge=0.0):
    """16-point chamfered octagonal cross-section with optional subtle barrel bulge."""
    b = r_bulge
    return [
        (zc + hw - ch, yc + hh + b),
        (zc + hw - ch * 0.45, yc + hh - ch * 0.25),
        (zc + hw - ch * 0.25, yc + hh - ch * 0.45),
        (zc + hw + b, yc + hh - ch),
        (zc + hw + b, yc - hh + ch),
        (zc + hw - ch * 0.25, yc - hh + ch * 0.45),
        (zc + hw - ch * 0.45, yc - hh + ch * 0.25),
        (zc + hw - ch, yc - hh - b),
        (zc - hw + ch, yc - hh - b),
        (zc - hw + ch * 0.45, yc - hh + ch * 0.25),
        (zc - hw + ch * 0.25, yc - hh + ch * 0.45),
        (zc - hw - b, yc - hh + ch),
        (zc - hw - b, yc + hh - ch),
        (zc - hw + ch * 0.25, yc + hh - ch * 0.45),
        (zc - hw + ch * 0.45, yc + hh - ch * 0.25),
        (zc - hw + ch, yc + hh + b),
    ]

def circle16_sec(r, yc=0.0, zc=0.0):
    """16-point circle matching the winding/phase of rounded_oct_sec."""
    # Start near top-right and go clockwise in (z, y)
    pts = []
    for i in range(16):
        ang = math.radians(78.75 - i * 22.5)
        pts.append((zc + r * math.cos(ang), yc + r * math.sin(ang)))
    return pts

# ==============================================================================
# STAGE 2 DETAIL HELPERS (v43)
# ==============================================================================
def _axis_vec(axis):
    return {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]

def _perp(axis):
    return {'x': ('y', 'z'), 'y': ('x', 'z'), 'z': ('x', 'y')}[axis]

def _pt(axis, c, a, b):
    p = {'x': [c, a, b], 'y': [a, c, b], 'z': [a, b, c]}[axis]
    return tuple(p)

def cyl_ab(name, axis, c, a_pos, b_pos, s0, s1, r, segs=20):
    """Cylinder along axis from coordinate s0 to s1, centred at (a_pos, b_pos) in the perpendicular axes."""
    return cyl(name, _pt(axis, 0.5 * (s0 + s1), a_pos, b_pos), axis, r, abs(s1 - s0), segs)

def screw(name, axis, c, a_pos, b_pos, s_surface, s_head, r, drive='phillips', head_segs=16):
    """Screw head: cylinder from s_surface to s_head along axis, with a drive recess cut into the head.
    Returns (head, recess_cutter_result already applied). Drive: 'phillips', 'slot', 'torx'."""
    hd = cyl_ab(name, axis, c, a_pos, b_pos, s_surface, s_head, r, head_segs)
    sgn = 1 if s_head > s_surface else -1
    depth = min(abs(s_head - s_surface) * 0.55, r * 0.45)
    a0 = s_head - sgn * depth
    a1 = s_head + sgn * 0.05
    lo, hi = min(a0, a1), max(a0, a1)
    pa, pb = _perp(axis)
    cutters = []
    if drive == 'slot':
        cutters.append(box_axis(axis, lo, hi, a_pos - r * 0.85, a_pos + r * 0.85, b_pos - r * 0.16, b_pos + r * 0.16))
    elif drive == 'torx':
        cutters.append(cyl_ab(name + '_t', axis, c, a_pos, b_pos, lo, hi, r * 0.42, 6))
    else:
        cutters.append(box_axis(axis, lo, hi, a_pos - r * 0.8, a_pos + r * 0.8, b_pos - r * 0.15, b_pos + r * 0.15))
        cutters.append(box_axis(axis, lo, hi, a_pos - r * 0.15, a_pos + r * 0.15, b_pos - r * 0.8, b_pos + r * 0.8))
    boolean(hd, cutters, 'DIFFERENCE')
    return hd

def box_axis(axis, s0, s1, a0, a1, b0, b1):
    if axis == 'x': return box('cut', s0, s1, a0, a1, b0, b1)
    if axis == 'y': return box('cut', a0, a1, s0, s1, b0, b1)
    return box('cut', a0, a1, b0, b1, s0, s1)

def ring_axis(name, axis, a_pos, b_pos, s0, s1, r_in, r_out, segs=28):
    """Annular ring (tube) along axis."""
    ob = cyl_ab(name, axis, None, a_pos, b_pos, s0, s1, r_out, segs)
    boolean(ob, cyl_ab(name + '_h', axis, None, a_pos, b_pos, min(s0, s1) - 0.05, max(s0, s1) + 0.05, r_in, segs), 'DIFFERENCE')
    return ob

def knurl_band(name, axis, a_pos, b_pos, s0, s1, r, depth, n, segs_unused=None):
    """Cylinder along axis with n axial grooves of given depth cut into it (straight knurl)."""
    ob = cyl_ab(name, axis, None, a_pos, b_pos, s0, s1, r, max(24, n * 2))
    cutters = []
    for i in range(n):
        ang = 2 * math.pi * (i + 0.5) / n
        ca, sa = math.cos(ang), math.sin(ang)
        # small box oriented radially: approximate groove by a thin box rotated -> use cylinder cutters instead
        rr = r + depth * 0.9
        cutters.append(cyl_ab(f'{name}_g{i}', axis, None, a_pos + rr * ca, b_pos + rr * sa,
                              min(s0, s1) - 0.02, max(s0, s1) + 0.02, depth * 1.25, 6))
    boolean(ob, cutters, 'DIFFERENCE')
    return ob

def save_part(filename, parts):
    p = os.path.join(OUT_DIR, filename)
    export_glb(p, parts)
    print(f'Built {filename} ({sum(tris(o) for o in parts)} tris)')


# ==============================================================================
# SHARED EOTECH STS FLIP-TO-SIDE QD MOUNT (used by G33 & G45)
# Traced directly from g33_1, g33_k1, g33_k2, g45_1, g45_2, g45_3, g45_k1.
# Rail top y=0.0; optical centerline y=1.69" (with 7mm spacer for EXPS height).
# ==============================================================================
def build_sts_mount(ms, x0=-0.16, x1=1.16, y_cradle_top=1.08):
    out = []
    xc = 0.5 * (x0 + x1)
    L = x1 - x0

    # 1. Lower Picatinny QD base with real rail dovetail channel cut out
    # Profile in (z, y) extruded along X from x0+0.06 to x1-0.06
    base_zy = [
        (-0.50, -0.17), (-0.36, -0.17), (-0.36, -0.10), (-0.43, -0.02),
        (-0.41,  0.00), ( 0.41,  0.00), ( 0.43, -0.02), ( 0.36, -0.10),
        ( 0.36, -0.17), ( 0.56, -0.17), ( 0.62, -0.06), ( 0.62,  0.34),
        ( 0.54,  0.40), (-0.44,  0.40), (-0.50,  0.34),
    ]
    base = extrude_x('sts_base', base_zy, x0 + 0.04, x1 - 0.04)
    out.append(fin(base, ms['anoBlack'], 0.015, 1))

    # Right-side (+z) STS flip-to-side hinge tower & cylindrical knuckle (g33_k2, g45_2, g45_3)
    hinge_tower = box('sts_hinge_tower', x0 + 0.06, x1 - 0.06, 0.28, 0.58, 0.26, 0.64)
    out.append(fin(hinge_tower, ms['anoBlack'], 0.02, 1))
    out.append(fin(cyl('sts_hinge_knuckle', (xc, 0.58, 0.45), 'x', 0.19, L - 0.10, 24), ms['anoBlack'], 0.015, 1))
    # Bright stainless pivot pin visible on front & rear of hinge knuckle
    out.append(fin(cyl('sts_hinge_pin', (xc, 0.58, 0.45), 'x', 0.075, L - 0.06, 16), ms['steel'], 0.005, 1))
    # Right-side lower tension screw boss (g33_k2)
    out.append(fin(cyl('sts_tension_nut', (xc, 0.14, 0.62), 'z', 0.13, 0.10, 18), ms['anoBlack2'], 0.01, 1))

    # 2. Left-side (-z) EOTech QD Throw Lever Assembly (traced from g33_1, g45_1, g45_2, g45_3)
    # Front serrated safety release block (x1-0.28 .. x1-0.04)
    safety = box('sts_qd_safety', x1 - 0.30, x1 - 0.04, -0.10, 0.28, -0.59, -0.46)
    out.append(fin(safety, ms['serrBlack'], 0.015, 1))
    # 3 vertical grip ribs on front safety block
    for i in range(3):
        rx = x1 - 0.25 + i * 0.075
        out.append(fin(box(f'sts_qd_srib_{i}', rx, rx + 0.03, -0.07, 0.25, -0.615, -0.58), ms['anoBlack2'], 0.005, 1))

    # Main shaped QD throw lever (pivots near front, sweeps rearward past x0, flares outward at rear tip)
    # Build in top-down (x, z) profile extruded vertically y=-0.07..+0.27 so the S-curve flare is authentic!
    lev_xz = [
        (x1 - 0.26, -0.46),
        (x1 - 0.26, -0.60),
        (x0 + 0.24, -0.60),
        (x0 - 0.10, -0.58),
        (x0 - 0.56, -0.64),
        (x0 - 0.72, -0.68),
        (x0 - 0.84, -0.72),
        (x0 - 0.90, -0.66),
        (x0 - 0.86, -0.58),
        (x0 - 0.80, -0.56),
        (x0 - 0.84, -0.52),
        (x0 - 0.44, -0.50),
        (x0 + 0.10, -0.48),
    ]
    lever = extrude_y('sts_qd_lever', lev_xz, -0.07, 0.27)
    # Cut central rectangular window near the front of the lever for the locking latch button (g33_1, g45_1)
    boolean(lever, box('sts_qd_win', x0 + 0.42, x0 + 0.88, 0.01, 0.19, -0.70, -0.50), 'DIFFERENCE')
    out.append(fin(lever, ms['anoBlack2'], 0.015, 1))
    # Locking latch tab sitting inside the lever window
    latch = box('sts_qd_latch', x0 + 0.48, x0 + 0.82, 0.03, 0.17, -0.64, -0.47)
    boolean(latch, box('sts_qd_latch_notch', x0 + 0.60, x0 + 0.70, 0.03, 0.17, -0.66, -0.60), 'DIFFERENCE')
    out.append(fin(latch, ms['anoBlack'], 0.012, 1))
    # Top pivot pins on QD lever knuckle (g45_2)
    out.append(fin(cyl('sts_qd_pin1', (x1 - 0.20, 0.10, -0.54), 'y', 0.04, 0.38, 12), ms['steel']))
    out.append(fin(cyl('sts_qd_pin2', (x1 - 0.44, 0.10, -0.54), 'y', 0.04, 0.38, 12), ms['steel']))

    # 3. Articulated Flip Bridge (connects right hinge knuckle up to 7mm spacer, leaving realistic open gap on left!)
    bridge_zy = [
        (-0.34, 0.68), ( 0.36, 0.68), ( 0.50, 0.56),
        ( 0.50, 0.42), ( 0.26, 0.42), (-0.18, 0.48), (-0.34, 0.56),
    ]
    out.append(fin(extrude_x('sts_bridge', bridge_zy, x0 + 0.16, x1 - 0.16), ms['anoBlack'], 0.018, 1))
    # Central recessed slot/pocket on left face of bridge (visible in g33_1, g45_1)
    out.append(fin(box('sts_bridge_lug', x0 + 0.08, x1 - 0.08, 0.40, 0.68, -0.44, -0.32), ms['anoBlack2'], 0.012, 1))

    # 4. 7mm Riser Spacer Plate (lower flange y=0.68..0.85, wider lip) + Upper Cradle Block (y=0.85..y_cradle_top)
    out.append(fin(box('sts_spacer_plate', x0 - 0.03, x1 + 0.04, 0.67, 0.85, -0.50, 0.50), ms['anoBlack'], 0.015, 1))
    # Subtle horizontal seam groove & upper cradle block (slightly narrower front/rear, g33_1 & g45_3)
    out.append(fin(box('sts_cradle_blk', x0 + 0.02, x1 + 0.02, 0.85, y_cradle_top, -0.47, 0.47), ms['anoBlack2'], 0.015, 1))
    # Front dovetail interlock rib visible on front face of spacer/cradle (g33_k1, g45_3)
    out.append(fin(box('sts_front_key', x1 + 0.01, x1 + 0.055, 0.72, 1.00, -0.18, 0.18), ms['anoBlack'], 0.008, 1))

    return out


# ==============================================================================
# 1. EOTECH G33 3x Magnifier on STS Mount (optics_g33.glb)
# Published: 4.0" L x 2.2" W x 3.3" H; centerline y = 1.69"
# Traced directly from g33_1.webp, g33_k1.webp, g33_k2.webp:
#   Front objective face x = +1.18, rear eyepiece face x = -2.82 (total 4.00")
# ==============================================================================
def build_g33():
    reset(); ms = make_mats(); parts = []
    yc = 1.69

    # STS Mount under front objective housing
    parts += build_sts_mount(ms, x0=-0.16, x1=1.14, y_cradle_top=1.08)

    # 1. Front smooth rounded anodized objective housing + integral vertical mounting foot (x=+0.02..+1.18)
    # Cross-section in (z, y): semicircular top arc (r=0.59" around yc) seamlessly tangent to flat vertical sides down to y=1.06!
    r_obj = 0.59
    obj_zy = []
    # Top semicircle from -z to +z (16 segments for smooth curve)
    for i in range(17):
        ang = math.pi - i * (math.pi / 16.0)  # pi -> 0
        obj_zy.append((r_obj * math.cos(ang), yc + r_obj * math.sin(ang)))
    # Right side straight down to foot, bottom flat, left side straight up
    obj_zy += [(0.59, yc - 0.16), (0.48, 1.06), (-0.48, 1.06), (-0.59, yc - 0.16)]
    front_hsg = extrude_x('g33_front_hsg', obj_zy, 0.00, 1.18)
    # Hollow front objective bore (deep clean tube)
    boolean(front_hsg, cyl('g33_front_bore', (1.02, yc, 0.0), 'x', 0.47, 0.60, 32), 'DIFFERENCE')
    parts.append(fin(front_hsg, ms['anoBlack'], 0.015, 1))

    # Front objective lens + inner glare step ring
    parts.append(fin(cyl('g33_obj_lens', (0.86, yc, 0.0), 'x', 0.46, 0.03, 28), ms['purpleCoat']))

    # 2. Rubber-armored mid-body & rear body (traced silhouette from g33_1.webp!)
    # Section A: Front angular turret housing (x = +0.06 down to -0.94)
    #   Broad chamfered-octagonal body with flat cheeks and 45-deg shoulders,
    #   tapering sharply at x = -0.84..-0.96 into the narrower ribbed rear section!
    # Section B: Ribbed rear housing (x = -0.96 down to -2.26)
    armor_st = [
        ( 0.06, circle16_sec(0.62, yc)),
        ( 0.00, rounded_oct_sec(0.75, 0.74, 0.22, yc, r_bulge=0.02)),
        (-0.08, rounded_oct_sec(0.78, 0.77, 0.23, yc, r_bulge=0.02)),
        (-0.78, rounded_oct_sec(0.78, 0.77, 0.23, yc, r_bulge=0.02)),
        # Iconic G33 angular shoulder taper into narrower ribbed rear section!
        (-0.94, rounded_oct_sec(0.72, 0.71, 0.22, yc, r_bulge=0.02)),
        (-1.02, rounded_oct_sec(0.71, 0.70, 0.22, yc, r_bulge=0.02)),
        (-2.14, rounded_oct_sec(0.71, 0.70, 0.22, yc, r_bulge=0.02)),
        (-2.24, rounded_oct_sec(0.65, 0.64, 0.22, yc, r_bulge=0.01)),
        (-2.30, circle16_sec(0.55, yc)),
    ]
    armor = loft_x('g33_armor', armor_st)
    # Recessed lower-left port pocket (visible in g33_1.webp at x=-0.52..-0.18, y=1.12)
    boolean(armor, cyl('g33_port_cut', (-0.36, yc - 0.56, -0.70), 'z', 0.12, 0.22, 16), 'DIFFERENCE')
    parts.append(fin(armor, ms['rubber'], 0.0, 1))
    # Small plug/screw inside left lower pocket
    parts.append(fin(cyl('g33_port_plug', (-0.42, yc - 0.56, -0.66), 'z', 0.09, 0.08, 16), ms['anoBlack2'], 0.01, 1))

    # 3. Signature G33 raised/recessed ribbed panels on rear armor (x = -2.14 .. -1.04)
    # Look at g33_1.webp & g33_k2.webp:
    #   On each side (-z, +z):
    #     - Top raised oblong pill rib (y = yc + 0.41) with shallow recessed center
    #     - Bottom raised oblong pill rib (y = yc - 0.41) with shallow recessed center
    #     - Middle framed flat panel (y = yc)
    #   Plus top center rib (z=0, y = yc + 0.71)
    for sgn in (-1, 1):
        # Upper and lower raised rounded-rectangle ribs sitting proud on the chamfered shoulders
        for dy in (0.44, -0.44):
            rib_outer = box(f'g33_rib_o_{sgn}_{dy}', -2.10, -1.04, yc + dy - 0.14, yc + dy + 0.14,
                            sgn * 0.50, sgn * 0.745)
            boolean(rib_outer, box(f'g33_rib_c_{sgn}_{dy}', -2.01, -1.13, yc + dy - 0.065, yc + dy + 0.065,
                                   sgn * 0.70, sgn * 0.79), 'DIFFERENCE')
            parts.append(fin(rib_outer, ms['rubber'], 0.025, 1))

        # Middle wide raised border panel (no text/logo)
        mid_p = box(f'g33_mid_p_{sgn}', -2.12, -1.04, yc - 0.23, yc + 0.23,
                    sgn * 0.69, sgn * 0.775)
        boolean(mid_p, box(f'g33_mid_pc_{sgn}', -2.04, -1.12, yc - 0.15, yc + 0.15,
                           sgn * 0.74, sgn * 0.80), 'DIFFERENCE')
        parts.append(fin(mid_p, ms['rubber'], 0.02, 1))

    # Top longitudinal rib behind elevation turret
    top_rib = box('g33_top_rib', -2.10, -1.06, yc + 0.68, yc + 0.745, -0.22, 0.22)
    boolean(top_rib, box('g33_top_rib_c', -2.02, -1.14, yc + 0.715, yc + 0.77, -0.14, 0.14), 'DIFFERENCE')
    parts.append(fin(top_rib, ms['rubber'], 0.02, 1))

    # 4. Lobed Top Elevation Turret & Right-Side Windage Turret (x = -0.32)
    # Recessed collar seat + coarsely lobed knob (matches g33_1 & g33_k2!)
    parts.append(fin(cyl('g33_el_seat', (-0.32, yc + 0.75, 0.0), 'y', 0.28, 0.06, 20), ms['rubber'], 0.01, 1))
    parts.append(fin(lobed_turret('g33_el_knob', (-0.34, yc + 0.75, 0.0), 'y', r_out=0.275, h=0.28, n_lobes=8), ms['anoBlack'], 0.0, 1))
    parts.append(fin(cyl('g33_wd_seat', (-0.34, yc, 0.75), 'z', 0.29, 0.06, 18), ms['rubber'], 0.01, 1))
    parts.append(fin(lobed_turret('g33_wd_knob', (-0.34, yc, 0.75), 'z', r_out=0.275, h=0.28, n_lobes=8), ms['anoBlack'], 0.0, 1))

    # 5. Rear Ocular Neck & Coarsely Fluted Eyepiece Diopter Ring (x = -2.26 .. -2.82)
    neck_prof = [
        (-2.24, 0.56), (-2.38, 0.56), (-2.38, 0.45), (-2.24, 0.45),
    ]
    parts.append(fin(lathe_x_at('g33_ocu_neck', neck_prof, yc, 0.0, 28), ms['anoBlack2']))

    # Coarsely lobed/fluted eyepiece ring (18 bold axial flutes, x = -2.82 .. -2.38)
    parts.append(fin(fluted_ring_x('g33_eyepiece', -2.82, -2.38, yc, 0.0,
                                   r_in=0.45, r_val=0.585, r_out=0.650, n_flutes=16, bevel_x=0.03),
                     ms['anoBlack'], 0.0, 1))
    # Rear ocular lens recessed inside bore
    parts.append(fin(cyl('g33_ocu_lens', (-2.60, yc, 0.0), 'x', 0.445, 0.03, 28), ms['glass']))

    detail_g33(ms, parts)
    save_part('optics_g33.glb', parts)


# ==============================================================================
# 2. EOTECH G45 5x Magnifier on STS Mount (optics_g45.glb)
# Published: 3.9" L x 2.2" W x 3.3" H; centerline y = 1.69"
# Traced directly from g45_1.webp, g45_2.webp, g45_3.webp, g45_k1.webp:
#   Distinct body from G33:
#   - Shorter front anodized objective tube (x = +0.26 .. +1.15)
#   - Ribbed panel collar DIRECTLY behind front tube (x = -0.80 .. +0.28)
#   - Long sharp hex/octagonal faceted rear housing (x = -2.30 .. -0.80) with
#     turrets set further back (x = -1.32)
#   - Bold coarsely fluted eyepiece ring (x = -2.75 .. -2.38)
# ==============================================================================
def build_g45():
    reset(); ms = make_mats(); parts = []
    yc = 1.69

    # Shared EOTech STS mount under front objective + forward collar
    parts += build_sts_mount(ms, x0=-0.16, x1=1.14, y_cradle_top=1.08)

    # 1. Shorter front rounded anodized objective housing + integral mounting foot (x = +0.20 .. +1.15)
    r_obj = 0.59
    obj_zy = []
    for i in range(17):
        ang = math.pi - i * (math.pi / 16.0)
        obj_zy.append((r_obj * math.cos(ang), yc + r_obj * math.sin(ang)))
    obj_zy += [(0.59, yc - 0.16), (0.48, 1.06), (-0.48, 1.06), (-0.59, yc - 0.16)]
    front_hsg = extrude_x('g45_front_hsg', obj_zy, 0.20, 1.15)
    boolean(front_hsg, cyl('g45_front_bore', (1.00, yc, 0.0), 'x', 0.47, 0.56, 30), 'DIFFERENCE')
    parts.append(fin(front_hsg, ms['anoBlack'], 0.015, 1))
    parts.append(fin(cyl('g45_obj_lens', (0.85, yc, 0.0), 'x', 0.46, 0.03, 24), ms['lensCoat']))

    # 2. G45 Main Rubber-Armored Body:
    #    Front ribbed collar (x = +0.26 .. -0.78, slightly narrower cylindrical-octagonal)
    #    transitions sharply outward at x = -0.78 .. -0.98 into the
    #    LONG SHARP HEX/OCTAGONAL FACETED REAR HOUSING (x = -0.98 .. -2.26)!
    def g45_facet_sec(hw, hh, ch, yc=0.0):
        # Crisp 8-facet octagonal profile (16 verts paired so loft_x keeps razor-sharp longitudinal facets!)
        pts = [
            ( hw - ch, yc + hh), ( hw - ch, yc + hh),
            ( hw, yc + hh - ch), ( hw, yc + hh - ch),
            ( hw, yc - hh + ch), ( hw, yc - hh + ch),
            ( hw - ch, yc - hh), ( hw - ch, yc - hh),
            (-hw + ch, yc - hh), (-hw + ch, yc - hh),
            (-hw, yc - hh + ch), (-hw, yc - hh + ch),
            (-hw, yc + hh - ch), (-hw, yc + hh - ch),
            (-hw + ch, yc + hh), (-hw + ch, yc + hh),
        ]
        # Slightly offset duplicates by 1e-3 so clean() keeps crisp bevels without degenerate faces
        out = []
        for i in range(0, 16, 2):
            p = pts[i]
            n = pts[(i + 2) % 16]
            pr = pts[(i - 2) % 16]
            out.append((p[0] + 0.025 * (pr[0] - p[0]), p[1] + 0.025 * (pr[1] - p[1])))
            out.append((p[0] + 0.025 * (n[0] - p[0]),  p[1] + 0.025 * (n[1] - p[1])))
        return out

    g45_st = [
        ( 0.28, circle16_sec(0.61, yc)),
        ( 0.22, rounded_oct_sec(0.73, 0.72, 0.24, yc, r_bulge=0.01)),
        (-0.74, rounded_oct_sec(0.73, 0.72, 0.24, yc, r_bulge=0.01)),
        # Crisp transition shoulder into the longer faceted rear section (signature G45 silhouette!)
        (-0.96, g45_facet_sec(0.79, 0.78, 0.30, yc)),
        (-2.22, g45_facet_sec(0.79, 0.78, 0.30, yc)),
        (-2.32, g45_facet_sec(0.71, 0.70, 0.28, yc)),
        (-2.38, circle16_sec(0.58, yc)),
    ]
    parts.append(fin(loft_x('g45_armor', g45_st), ms['rubber'], 0.0, 1))

    # 3. Signature G45 FORWARD Ribbed Panels (directly behind front tube: x = -0.70 .. +0.18!)
    #    3 bold raised pill-shaped horizontal ribs on each side + 1 on top (matches g45_1, g45_2, g45_3!)
    for sgn in (-1, 1):
        for dy, h_half, z_out in [(0.47, 0.125, 0.79), (0.0, 0.25, 0.835), (-0.47, 0.125, 0.79)]:
            rib = box(f'g45_frib_{sgn}_{dy}', -0.70, 0.18, yc + dy - h_half, yc + dy + h_half,
                      sgn * 0.50, sgn * z_out)
            # Subtle recessed center on top/bottom ribs
            if abs(dy) > 0.1:
                boolean(rib, box(f'g45_fribc_{sgn}_{dy}', -0.62, 0.10, yc + dy - 0.06, yc + dy + 0.06,
                                 sgn * (z_out - 0.04), sgn * (z_out + 0.04)), 'DIFFERENCE')
            parts.append(fin(rib, ms['rubber'], 0.025, 1))
    # Top forward rib
    trib = box('g45_top_frib', -0.70, 0.18, yc + 0.68, yc + 0.765, -0.22, 0.22)
    parts.append(fin(trib, ms['rubber'], 0.025, 1))

    # 4. Lobed Top Elevation & Right-Side Windage Turrets — set FURTHER BACK at x = -1.36!
    parts.append(fin(cyl('g45_el_seat', (-1.36, yc + 0.76, 0.0), 'y', 0.29, 0.06, 18), ms['rubber'], 0.01, 1))
    parts.append(fin(lobed_turret('g45_el_knob', (-1.36, yc + 0.77, 0.0), 'y', r_out=0.275, h=0.25, n_lobes=8), ms['anoBlack'], 0.0, 1))
    parts.append(fin(cyl('g45_wd_seat', (-1.36, yc, 0.77), 'z', 0.29, 0.06, 18), ms['rubber'], 0.01, 1))
    parts.append(fin(lobed_turret('g45_wd_knob', (-1.36, yc, 0.78), 'z', r_out=0.275, h=0.25, n_lobes=8), ms['anoBlack'], 0.0, 1))

    # 5. Short Rear Ocular Neck & Bold Coarsely Fluted Eyepiece Ring (x = -2.75 .. -2.38)
    parts.append(fin(lathe_x_at('g45_ocu_neck', [(-2.30, 0.59), (-2.41, 0.59), (-2.41, 0.48), (-2.30, 0.48)], yc, 0.0, 26), ms['anoBlack2']))
    parts.append(fin(fluted_ring_x('g45_eyepiece', -2.75, -2.38, yc, 0.0,
                                   r_in=0.48, r_val=0.615, r_out=0.680, n_flutes=16, bevel_x=0.03),
                     ms['anoBlack'], 0.0, 1))
    parts.append(fin(cyl('g45_ocu_lens', (-2.58, yc, 0.0), 'x', 0.475, 0.03, 24), ms['glass']))

    detail_g45(ms, parts)
    save_part('optics_g45.glb', parts)



# ==============================================================================
# 3. HOLOSUN AEMS on Lower-1/3 Skeletonized Mount (optics_aems.glb)
# Published: 2.20" L x 1.54" W x 1.70" H (body); optical centerline y = 1.63"
# Traced directly from aems_d1..d5.jpg (front-right, rear-left, side, front, rear-right):
#   - Stepped chamfered side armor with recessed mid-panel & 3 front/rear corner ribs
#   - Left (-z): raised contoured +/- button pod low on side + round windage dial
#   - Right (+z): 2-screw battery tray cover + round elevation dial
#   - Top: recessed solar panel, front/rear finger wells, flip-cover release latches
#   - Front/rear: flip-down lens cover frames with bottom hinge knuckle & recessed lenses
#   - Mount: tapered lower-1/3 skeletonized A-frame with 3 side cutouts & cross-bolt
# ==============================================================================
def build_aems():
    reset(); ms = make_mats(); parts = []
    yc = 1.63

    # 1. Main AEMS Housing Body (x = -1.08 .. +1.08, y = 0.84 .. 2.44, z = -0.77 .. +0.77)
    # Build by lofting chamfered-octagonal cross-sections along X so front/rear armor pillars
    # and the recessed side-panel contour are clean & sharp.
    def aems_sec(hw, ylo, yhi, ch_top, ch_bot):
        return [
            ( hw - ch_top, yhi),
            ( hw,          yhi - ch_top),
            ( hw,          ylo + ch_bot),
            ( hw - ch_bot, ylo),
            (-hw + ch_bot, ylo),
            (-hw,          ylo + ch_bot),
            (-hw,          yhi - ch_top),
            (-hw + ch_top, yhi),
        ]

    # Slightly canted front/rear faces on lower chin (matches aems_d3 side profile!)
    body_st = [
        ( 1.08, aems_sec(0.71, 0.90, 2.38, 0.19, 0.18)),
        ( 1.00, aems_sec(0.77, 0.84, 2.44, 0.21, 0.18)),
        (-1.00, aems_sec(0.77, 0.84, 2.44, 0.21, 0.18)),
        (-1.08, aems_sec(0.71, 0.90, 2.38, 0.19, 0.18)),
    ]
    body = loft_x('aems_body', body_st)

    # Cut rectangular viewing window tunnel through X (centered at yc = 1.63, W=1.08", H=0.90")
    boolean(body, box('aems_win_cut', -1.25, 1.25, yc - 0.44, yc + 0.46, -0.54, 0.54), 'DIFFERENCE')

    # Cut recessed side armor pockets on BOTH left (-z) and right (+z) upper sides (x=-0.64..+0.64, y=1.46..2.28)
    # Using a tapered prism cut so the side walls slope smoothly into the recessed armor pocket!
    for sgn in (-1, 1):
        rec_poly = [(-0.66, 1.46), (0.66, 1.46), (0.58, 2.28), (-0.58, 2.28)]
        rec_cut = prism(f'aems_rec_cut_{sgn}', rec_poly, sgn * 0.67, sgn * 0.86)
        boolean(body, rec_cut, 'DIFFERENCE')
        # Cut 3 crisp horizontal armor grip grooves on front & rear corner pillars (aems_d1..d5!)
        for x_lo, x_hi in [(0.74, 1.12), (-1.12, -0.74)]:
            for gy in (1.58, 1.78, 1.98):
                boolean(body, box(f'aems_grv_{sgn}_{x_lo}_{gy}', x_lo, x_hi, gy - 0.032, gy + 0.032,
                                  sgn * 0.725, sgn * 0.84), 'DIFFERENCE')

    # Cut top recessed solar-panel trough & front/rear finger wells (aems_d1, aems_d4)
    boolean(body, box('aems_solar_cut', -0.46, 0.46, 2.38, 2.52, -0.37, 0.37), 'DIFFERENCE')
    boolean(body, cyl('aems_well_f', ( 0.70, 2.45, 0.0), 'y', 0.23, 0.12, 18), 'DIFFERENCE')
    boolean(body, cyl('aems_well_r', (-0.70, 2.45, 0.0), 'y', 0.23, 0.12, 18), 'DIFFERENCE')

    parts.append(fin(body, ms['anoBlack'], 0.0, 1))

    # Clean blank raised side pill-pad inside each recessed side pocket (no logo/text!)
    for sgn in (-1, 1):
        parts.append(fin(box(f'aems_side_boss_{sgn}', -0.44, 0.44, 1.74, 2.02, sgn * 0.65, sgn * 0.71),
                         ms['anoBlack2'], 0.03, 1))

    # Top solar panel sitting cleanly in recessed trough
    parts.append(fin(box('aems_solar', -0.44, 0.44, 2.36, 2.41, -0.35, 0.35), ms['solarDark'], 0.008, 1))

    # 2. Front & Rear Flip-Down Clear Lens Cover Frames, Bottom Hinges, and Top Release Latches
    for x_end, sgn_x, nm in [(1.08, 1, 'f'), (-1.08, -1, 'r')]:
        # Chamfered outer bezel frame of the flip-down cover
        bez = box(f'aems_bez_{nm}', x_end - 0.045, x_end + 0.045, 1.09, 2.26, -0.66, 0.66)
        boolean(bez, box(f'aems_bez_c_{nm}', x_end - 0.09, x_end + 0.09, 1.20, 2.10, -0.53, 0.53), 'DIFFERENCE')
        parts.append(fin(bez, ms['anoBlack2'], 0.02, 1))
        # Bottom flip-cover hinge knuckle + twin Torx screw bosses (aems_d1, aems_d4, aems_d5)
        parts.append(fin(box(f'aems_bhinge_{nm}', x_end - 0.06, x_end + 0.06, 0.88, 1.12, -0.44, 0.44),
                         ms['anoBlack'], 0.015, 1))
        for zs in (-0.24, 0.24):
            parts.append(fin(cyl(f'aems_hscr_{nm}_{zs}', (x_end + sgn_x * 0.04, 0.96, zs), 'x', 0.065, 0.05, 12),
                             ms['steel'], 0.005, 1))
        # Top release latch tab overhanging the front/rear edge (aems_d1..d5)
        latch_poly = [
            (x_end - sgn_x * 0.14, 2.40), (x_end + sgn_x * 0.06, 2.40),
            (x_end + sgn_x * 0.06, 2.52), (x_end - sgn_x * 0.06, 2.55),
            (x_end - sgn_x * 0.18, 2.48),
        ]
        parts.append(fin(prism(f'aems_latch_{nm}', latch_poly, -0.22, 0.22), ms['rubber'], 0.012, 1))

    # Recessed front & rear lenses (red/amber front coating, clear/blue rear glass)
    parts.append(fin(box('aems_lens_f',  0.84,  0.88, 1.20, 2.08, -0.53, 0.53), ms['redCoat']))
    parts.append(fin(box('aems_lens_r', -0.88, -0.84, 1.20, 2.08, -0.53, 0.53), ms['glass']))

    # 3. Left Side (-z) Lower Controls: Raised Contoured +/- Button Pod + Round Windage Dial (aems_d2, aems_d3)
    # Outer contoured bezel frame (trapezoidal, matching aems_d3!)
    pod_poly = [(-0.14, 0.90), (0.82, 0.90), (0.88, 1.36), (-0.10, 1.36)]
    parts.append(fin(prism('aems_btn_pod', pod_poly, -0.835, -0.73), ms['anoBlack2'], 0.025, 1))
    # Two raised sculpted rubber buttons inside the pod (+ forward, - aft)
    parts.append(fin(box('aems_btn_plus',  0.39, 0.78, 0.97, 1.29, -0.86, -0.81), ms['rubber'], 0.02, 1))
    parts.append(fin(box('aems_btn_minus', -0.05, 0.33, 0.97, 1.29, -0.86, -0.81), ms['rubber'], 0.02, 1))
    # Round recessed windage turret dial on left-rear (x=-0.56, y=1.12, z=-0.77)
    parts.append(fin(cyl('aems_wd_bezel', (-0.56, 1.12, -0.76), 'z', 0.21, 0.06, 20), ms['anoBlack'], 0.01, 1))
    parts.append(fin(cyl('aems_wd_dial',  (-0.56, 1.12, -0.78), 'z', 0.15, 0.06, 18), ms['anoBlack2'], 0.008, 1))
    parts.append(fin(box('aems_wd_slot',  -0.66, -0.46, 1.10, 1.14, -0.82, -0.79), ms['hole']))

    # 4. Right Side (+z) Lower Controls: 2-Screw Battery Tray Cover + Round Elevation Dial (aems_d1, aems_d5)
    tray_poly = [(-0.26, 0.95), (0.64, 0.95), (0.72, 1.04), (0.72, 1.16), (0.64, 1.23), (-0.26, 1.23), (-0.34, 1.14), (-0.34, 1.03)]
    parts.append(fin(prism('aems_batt_tray', tray_poly, 0.73, 0.835), ms['anoBlack2'], 0.02, 1))
    for xs in (-0.20, 0.58):
        parts.append(fin(cyl(f'aems_tray_scr_{xs}', (xs, 1.09, 0.83), 'z', 0.085, 0.04, 14), ms['steel'], 0.005, 1))
    # Round recessed elevation turret dial on right-rear (x=-0.68, y=1.12, z=+0.77)
    parts.append(fin(cyl('aems_el_bezel', (-0.68, 1.12, 0.76), 'z', 0.21, 0.06, 20), ms['anoBlack'], 0.01, 1))
    parts.append(fin(cyl('aems_el_dial',  (-0.68, 1.12, 0.78), 'z', 0.15, 0.06, 18), ms['anoBlack2'], 0.008, 1))
    parts.append(fin(box('aems_el_slot',  -0.70, -0.66, 1.02, 1.22, 0.79, 0.82), ms['hole']))

    # 5. Sculpted Lower-1/3 Skeletonized Mount (y = -0.16 .. +0.86, traced from aems_d1..d5!)
    # Outer tapered profile: wider at top (x=-0.96..+0.96), narrower at rail (x=-0.74..+0.74)
    mnt_poly = [
        (-0.74, -0.16), ( 0.74, -0.16), ( 0.80, -0.04),
        ( 0.96,  0.86), (-0.96,  0.86), (-0.80, -0.04),
    ]
    mnt = prism('aems_mount', mnt_poly, -0.58, 0.58)
    # Cut Picatinny rail grabber channel along the bottom (y=-0.18..0.00)
    rail_zy = [(-0.42, -0.18), (-0.36, -0.10), (-0.43, -0.02), (-0.41, 0.00),
               ( 0.41,  0.00), ( 0.43, -0.02), ( 0.36, -0.10), ( 0.42, -0.18)]
    boolean(mnt, extrude_x('aems_rail_cut', rail_zy, -1.10, 1.10), 'DIFFERENCE')
    # Cut 3 separate angled lightening windows across Z (front, middle, rear — aems_d3!)
    win_polys = [
        [( 0.34, 0.38), ( 0.74, 0.38), ( 0.80, 0.68), ( 0.38, 0.68)],
        [(-0.22, 0.38), ( 0.22, 0.38), ( 0.24, 0.68), (-0.24, 0.68)],
        [(-0.74, 0.38), (-0.34, 0.38), (-0.38, 0.68), (-0.80, 0.68)],
    ]
    for i, wp in enumerate(win_polys):
        boolean(mnt, prism(f'aems_mwin_{i}', wp, -0.75, 0.75), 'DIFFERENCE')
    # Cut longitudinal front-to-rear lightening tunnel through the middle of the mount (aems_d4!)
    boolean(mnt, box('aems_mtunnel', -1.10, 1.10, 0.36, 0.68, -0.34, 0.34), 'DIFFERENCE')
    parts.append(fin(mnt, ms['anoBlack'], 0.018, 1))

    # Rail clamp bar on left (-z) & large round Torx cross-bolt on right (+z)
    parts.append(fin(box('aems_clamp_l', -0.44, 0.44, -0.14, 0.24, -0.62, -0.52), ms['anoBlack2'], 0.015, 1))
    parts.append(fin(cyl('aems_xbolt_l', (0.0, 0.10, -0.61), 'z', 0.11, 0.05, 16), ms['steel'], 0.008, 1))
    parts.append(fin(cyl('aems_xbolt_r', (0.0, 0.10,  0.58), 'z', 0.17, 0.10, 20), ms['anoBlack2'], 0.015, 1))
    parts.append(fin(cyl('aems_xbolt_r_ctr', (0.0, 0.10, 0.635), 'z', 0.055, 0.02, 12), ms['hole']))

    detail_aems(ms, parts)
    # Stage 2 proportion fix: body was 1.60" tall (y 0.84..2.44) vs published 1.70" body height.
    # Stretch the optic body (not the mount) vertically about the body bottom y=0.84 by 1.70/1.60.
    aems_stretch_body(parts)
    save_part('optics_aems.glb', parts)



# ==============================================================================
# 4. SIG SAUER ROMEO4T-PRO on 1/2" Hex Mount (optics_romeo4t.glb)
# Published: 2.66" L x 1.80" W; modeled at 1.41" absolute co-witness height
# (stock mount WITHOUT lower-1/3 spacer, matching product photos romeo4t_eo1.jpg & r4t_bp1.jpg).
# Traced directly from romeo4t_eo1.jpg & r4t_bp1.jpg:
#   - Faceted angular wedge-top shroud wrapping the optical tube (rising front->rear)
#   - Top 3-button rubber pad (+, NV, -) on sloped deck + recessed rear-top elevation turret
#   - Thick stepped front & rear lens cover bells with bottom flip-up hinges & top lugs
#   - Right-side (+z) chunky knurled CR2032 battery cap + windage turret
#   - Chunky angular skeletonized mount with side slot, front window, beveled clamp bar & 1/2" hex nut
# ==============================================================================
def build_romeo4t():
    reset(); ms = make_mats(); parts = []
    yc = 1.41

    # 1. Inner Cylindrical Optical Tube + Stepped Front & Rear Bells (x = -1.33 .. +1.33 = 2.66" L)
    # Hollow front objective bore (to x=+0.84) & hollow rear ocular bore (to x=-0.94)
    tube_prof = [
        ( 0.84, 0.00), ( 0.84, 0.48), ( 1.33, 0.48), ( 1.33, 0.62), ( 1.28, 0.66),
        ( 0.96, 0.66), ( 0.92, 0.62), ( 0.62, 0.62),
        # Central body core inside angular shroud
        ( 0.56, 0.58), (-0.86, 0.58),
        # Rear ocular bell & flip-cover ring
        (-0.92, 0.63), (-1.06, 0.63), (-1.08, 0.67), (-1.29, 0.67), (-1.33, 0.63),
        (-1.33, 0.49), (-0.94, 0.49), (-0.94, 0.00),
    ]
    parts.append(fin(lathe_x_at('r4t_tube', tube_prof, yc, 0.0, 32), ms['r4tBody'], 0.0, 1))
    # Front amber/red-coated objective lens & rear clear/tinted ocular lens
    parts.append(fin(cyl('r4t_obj_lens', ( 0.86, yc, 0.0), 'x', 0.475, 0.03, 24), ms['r4tLens']))
    parts.append(fin(cyl('r4t_ocu_lens', (-0.96, yc, 0.0), 'x', 0.485, 0.03, 24), ms['glass']))

    # Front & rear flip-cover rings: slim small rounded tabs; lower hinge is a small triangular ear
    def rtab(name, cx, cy, cz, sx, sy, sz):
        t = box(name, cx - sx, cx + sx, cy - sy, cy + sy, cz - sz, cz + sz)
        return fin(t, ms['r4tBody2'], min(sx, sy, sz) * 0.6, 2)
    # front lower hinge ear (small triangular ear under the front bell)
    ear_f = prism('r4t_f_hinge', [(0.94, 0.92), (1.26, 0.92), (1.22, 0.70), (1.02, 0.66)], -0.20, 0.20)
    parts.append(fin(ear_f, ms['r4tBody2'], 0.012, 1))
    # front ring: small rounded tab on the upper side
    parts.append(rtab('r4t_f_tab', 1.12, yc + 0.50, 0.40, 0.07, 0.10, 0.06))
    # rear lower hinge ear
    ear_r = prism('r4t_r_hinge', [(-1.24, 0.90), (-0.98, 0.90), (-1.02, 0.68), (-1.20, 0.66)], -0.16, 0.16)
    parts.append(fin(ear_r, ms['r4tBody2'], 0.012, 1))
    # rear ring: small rounded finger tab at the top
    parts.append(rtab('r4t_r_tab', -1.20, yc + 0.62, 0.0, 0.06, 0.07, 0.13))

    # 2. Tightly wrapped faceted shroud around the round tube.
    # Upper edge starts low behind the front bell and rises in long straight facets to the rear turret.
    def shroud_sec(hw, y_top, y_sh, y_mid, y_low, y_bot):
        return [
            ( 0.30 * hw / 0.66, y_top),
            ( hw * 0.86,       y_sh),
            ( hw,              y_mid),
            ( hw * 0.90,       y_low),
            ( 0.46 * hw / 0.66, y_bot),
            (-0.46 * hw / 0.66, y_bot),
            (-hw * 0.90,       y_low),
            (-hw,              y_mid),
            (-hw * 0.86,       y_sh),
            (-0.30 * hw / 0.66, y_top),
        ]
    # x, half-width, top, shoulder, mid, lower, bottom
    shroud_st = [
        ( 0.60, shroud_sec(0.62, 1.80, 1.70, 1.42, 1.08, 0.90)),
        ( 0.20, shroud_sec(0.66, 1.93, 1.80, 1.42, 1.04, 0.84)),
        (-0.30, shroud_sec(0.67, 2.08, 1.92, 1.42, 1.02, 0.82)),
        (-0.72, shroud_sec(0.66, 2.20, 2.00, 1.42, 1.02, 0.82)),
        (-0.98, shroud_sec(0.62, 2.12, 1.94, 1.42, 1.06, 0.86)),
    ]
    shroud = loft_x('r4t_shroud', shroud_st)
    # U-shaped guards around the rear-top elevation turret
    boolean(shroud, box('r4t_el_notch', -0.80, -0.44, 2.02, 2.40, -0.24, 0.24), 'DIFFERENCE')
    parts.append(fin(shroud, ms['r4tBody'], 0.0, 1))
    # side text area: flush shallow angled facet (slightly proud, same tone), pointed ends, no raised frame
    for sgn in (-1, 1):
        fp = [(0.46, 1.30), (0.30, 1.22), (-0.62, 1.22), (-0.76, 1.32), (-0.76, 1.58), (-0.60, 1.68), (0.30, 1.66), (0.46, 1.56)]
        z0, z1 = sorted([sgn * 0.655, sgn * 0.672])
        parts.append(fin(prism('r4t_side_facet', fp, z0, z1), ms['r4tBody'], 0.0, 1))

    # Top 3-Button Illumination Pad (+, NV, -) on the forward-sloping top deck (r4t_bp1.jpg!)
    # Slope goes from y=2.05 at x=+0.60 to y=2.25 at x=-0.56 -> dy/dx ≈ -0.172
    def top_y(x):
        return 1.93 + (0.20 - x) * 0.30
    pad_poly = [
        ( 0.54, top_y( 0.54) - 0.04), ( 0.54, top_y( 0.54) + 0.04),
        (-0.30, top_y(-0.30) + 0.04), (-0.30, top_y(-0.30) - 0.04),
    ]
    parts.append(fin(prism('r4t_btn_pad', pad_poly, -0.22, 0.22), ms['rubber'], 0.015, 1))
    for i, bx in enumerate([0.34, 0.10, -0.14]):
        by = top_y(bx)
        b_poly = [
            (bx + 0.09, by + 0.01), (bx + 0.09, by + 0.075),
            (bx - 0.09, by + 0.105), (bx - 0.09, by + 0.04),
        ]
        parts.append(fin(prism(f'r4t_btn_{i}', b_poly, -0.15, 0.15), ms['polymer'], 0.015, 1))

    # Recessed Rear-Top Knurled Elevation Turret inside the U-notch (x=-0.61)
    parts.append(fin(lobed_turret('r4t_el_turret', (-0.61, 1.98, 0.0), 'y', r_out=0.20, h=0.26, n_lobes=8),
                     ms['knurlBlack'], 0.0, 1))

    # 3. Right-Side (+z) Prominent Knurled CR2032 Battery Cap & Windage Turret (r4t_bp1.jpg!)
    # Battery housing boss + bold knurled cylindrical cap sticking out on right-front (+z)
    parts.append(fin(cyl('r4t_batt_boss', (0.24, 1.54, 0.64), 'z', 0.36, 0.26, 20), ms['r4tBody'], 0.015, 1))
    parts.append(fin(lobed_turret('r4t_batt_cap', (0.24, 1.54, 0.74), 'z', r_out=0.35, h=0.24, n_lobes=8),
                     ms['knurlBlack'], 0.0, 1))
    # Right-side windage turret at rear-right (x=-0.61)
    parts.append(fin(lobed_turret('r4t_wd_turret', (-0.61, 1.41, 0.64), 'z', r_out=0.19, h=0.20, n_lobes=10),
                     ms['knurlBlack'], 0.0, 1))

    # 4. Chunky Angular Skeletonized Mount with Big 1/2" Hex Clamp Nut (y = -0.16 .. +0.82)
    # Upper riser & rail base block (traced from romeo4t_eo1.jpg & r4t_bp1.jpg)
    mnt_poly = [
        (-0.84, -0.16), ( 0.84, -0.16), ( 0.84,  0.14), ( 0.74,  0.28),
        ( 0.78,  0.76), ( 0.84,  0.82), (-0.84,  0.82), (-0.78,  0.76),
        (-0.74,  0.28), (-0.84,  0.14),
    ]
    mnt = prism('r4t_mount', mnt_poly, -0.50, 0.50)
    # Cut real Picatinny rail dovetail channel along bottom (y=-0.18..0.00)
    rail_zy = [(-0.42, -0.18), (-0.36, -0.10), (-0.43, -0.02), (-0.41, 0.00),
               ( 0.41,  0.00), ( 0.43, -0.02), ( 0.36, -0.10), ( 0.42, -0.18)]
    boolean(mnt, extrude_x('r4t_rail_cut', rail_zy, -1.00, 1.00), 'DIFFERENCE')
    # Cut horizontal lightening slot through side (x=-0.46..+0.26, y=0.44..0.63)
    boolean(mnt, prism('r4t_side_slot', stadium_xy(-0.10, 0.54, 0.36, 0.09), -0.65, 0.65), 'DIFFERENCE')
    # Cut vertical front-to-rear lightening window (z=-0.24..+0.24, y=0.18..0.66)
    boolean(mnt, box('r4t_front_win', -1.00, 1.00, 0.18, 0.64, -0.24, 0.24), 'DIFFERENCE')
    parts.append(fin(mnt, ms['r4tBody'], 0.015, 1))

    # Left-side (-z) chunky beveled/chamfered clamp bar (trapezoidal angular faces on both ends!)
    clamp_poly = [
        (-0.78, -0.12), ( 0.62, -0.12), ( 0.68,  0.14), ( 0.48,  0.34),
        (-0.62,  0.34), (-0.82,  0.14),
    ]
    parts.append(fin(prism('r4t_clamp_bar', clamp_poly, -0.70, -0.45), ms['r4tBody2'], 0.025, 1))

    # Big 1/2" Hex Clamp Nut on left side (-z) with recessed circular end & cross-bolt (romeo4t_eo1 & r4t_bp1!)
    def hex_prism_z_local(name, cx, cy, z0, z1, r):
        pts = [(cx + r * math.cos(math.radians(60 * i + 30)), cy + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
        return prism(name, pts, z0, z1)
    nut = hex_prism_z_local('r4t_hex_nut', -0.32, 0.10, -0.94, -0.68, 0.27)
    boolean(nut, cyl('r4t_nut_rec', (-0.32, 0.10, -0.92), 'z', 0.13, 0.12, 16), 'DIFFERENCE')
    parts.append(fin(nut, ms['r4tBody'], 0.02, 1))
    # Cross-bolt steel center visible inside hex nut recess & flush on right side
    parts.append(fin(cyl('r4t_xbolt', (-0.32, 0.10, -0.89), 'z', 0.085, 0.06, 14), ms['steel'], 0.005, 1))
    parts.append(fin(cyl('r4t_xbolt_r', (-0.32, 0.10, 0.50), 'z', 0.11, 0.04, 14), ms['r4tBody2'], 0.005, 1))

    detail_romeo4t(ms, parts)
    save_part('optics_romeo4t.glb', parts)




# ==============================================================================
# STAGE 2 DETAIL ADDITIONS
# ==============================================================================
def sts_detail(ms, parts):
    """STS mount detail: hinge-pin ends, Phillips screws on the side bracket (g45_2, g45_3), clamp screw."""
    # hinge knuckle pin ends already steel; add small pin-end rings
    return parts


def turret_cross(parts, ms, name, axis, xc, top, r=0.15, w=0.034, d=0.012):
    """Crossed coin/screwdriver slot recessed into the flat top of an EOTech adjuster turret (g33_k2, g45_3).
    Modelled as two dark inlay strips sunk into the top face, showing d above it."""
    if axis == 'y':
        y0, y1 = top - 0.03, top + d
        parts.append(fin(box(name + '_a', xc - r, xc + r, y0, y1, -w / 2, w / 2), ms['hole']))
        parts.append(fin(box(name + '_b', xc - w / 2, xc + w / 2, y0, y1, -r, r), ms['hole']))
    else:
        z0, z1 = top - 0.03, top + d
        parts.append(fin(box(name + '_a', xc - r, xc + r, 1.69 - w / 2, 1.69 + w / 2, z0, z1), ms['hole']))
        parts.append(fin(box(name + '_b', xc - w / 2, xc + w / 2, 1.69 - r, 1.69 + r, z0, z1), ms['hole']))

def sts_screws(ms, parts):
    """Small Phillips screws on the right hinge bracket and the cross-bolt nut slot (g45_2, g45_3, g33_k2)."""
    # right-side (+z) hinge tower outer face z ~ 0.64
    for sx in (0.02, 0.98):
        parts.append(fin(screw(f'sts_hscr_{sx}', 'z', None, sx, 0.47, 0.635, 0.652, 0.052, 'phillips', 12), ms['steel']))
    return parts

def detail_g33(ms, parts):
    yc = 1.69
    # Objective: stepped glare-stop rings inside the front bore (visible in g45_2 / g45_3 front views)
    parts.append(fin(ring_axis('g33_obj_ret', 'x', yc, 0.0, 1.10, 1.155, 0.452, 0.474, 32), ms['anoBlack2'], 0.004, 1))
    parts.append(fin(ring_axis('g33_obj_step', 'x', yc, 0.0, 0.94, 1.10, 0.462, 0.473, 32), ms['hole']))
    # Ocular retaining ring just inside the eyepiece
    parts.append(fin(ring_axis('g33_ocu_ret', 'x', yc, 0.0, -2.775, -2.72, 0.432, 0.452, 28), ms['anoBlack2'], 0.004, 1))
    # Coin-slot adjuster screws in the middle of the elevation (top) and windage (right) turrets
    parts.append(fin(screw('g33_el_scr', 'y', None, -0.34, 0.0, yc + 0.985, yc + 1.004, 0.105, 'slot', 16), ms['anoBlack2']))
    # crossed slots on the flat turret tops (the coin-slot screws above sit inside the domed top)
    turret_cross(parts, ms, 'g33_el_x', 'y', -0.34, yc + 0.75 + 0.28)
    turret_cross(parts, ms, 'g33_wd_x', 'z', -0.34, 0.75 + 0.28)
    sts_screws(ms, parts)
    return parts

def detail_g45(ms, parts):
    yc = 1.69
    parts.append(fin(ring_axis('g45_obj_ret', 'x', yc, 0.0, 1.07, 1.125, 0.452, 0.474, 32), ms['anoBlack2'], 0.004, 1))
    parts.append(fin(ring_axis('g45_obj_step', 'x', yc, 0.0, 0.92, 1.07, 0.462, 0.473, 32), ms['hole']))
    parts.append(fin(ring_axis('g45_ocu_ret', 'x', yc, 0.0, -2.705, -2.65, 0.462, 0.48, 28), ms['anoBlack2'], 0.004, 1))
    parts.append(fin(screw('g45_el_scr', 'y', None, -1.36, 0.0, yc + 0.985, yc + 1.004, 0.105, 'slot', 16), ms['anoBlack2']))
    turret_cross(parts, ms, 'g45_el_x', 'y', -1.36, yc + 0.77 + 0.25, r=0.12)
    turret_cross(parts, ms, 'g45_wd_x', 'z', -1.36, 0.78 + 0.25, r=0.12)
    sts_screws(ms, parts)
    return parts

def plus_minus(parts, ms, kind, x, y, z_face, sgn, size=0.15, t=0.034, h=0.02):
    """Raised + or - symbol on a button face normal to z. z_face = outer face coordinate."""
    z0, z1 = z_face, z_face + sgn * h
    lo, hi = min(z0, z1), max(z0, z1)
    parts.append(fin(box(f'pm_h_{kind}_{x}', x - size / 2, x + size / 2, y - t / 2, y + t / 2, lo, hi), ms['anoBlack2']))
    if kind == 'plus':
        parts.append(fin(box(f'pm_v_{kind}_{x}', x - t / 2, x + t / 2, y - size / 2, y + size / 2, lo, hi), ms['anoBlack2']))

def detail_aems(ms, parts):
    # Left (-z) button pod: raised + (forward) and - (rear) symbols, as in aems_d2 / aems_d3
    plus_minus(parts, ms, 'plus', 0.585, 1.13, -0.86, -1)
    plus_minus(parts, ms, 'minus', 0.14, 1.13, -0.86, -1)
    # Phillips screws on the right battery tray (aems_d1, aems_d5): replace plain cylinders
    keep = [o for o in parts if not o.name.startswith('aems_tray_scr')]
    parts[:] = keep
    for xs in (-0.20, 0.58):
        parts.append(fin(screw(f'aems_tray_scr_{xs}', 'z', None, xs, 1.09, 0.83, 0.872, 0.085, 'phillips', 16), ms['screwBlack']))
    # Hinge screws under front & rear flip covers: Phillips
    keep = [o for o in parts if not o.name.startswith('aems_hscr')]
    parts[:] = keep
    for x_end, sgn_x, nm in [(1.08, 1, 'f'), (-1.08, -1, 'r')]:
        for zs in (-0.24, 0.24):
            s0 = x_end + sgn_x * 0.04
            parts.append(fin(screw(f'aems_hscr_{nm}_{zs}', 'x', None, 0.96, zs, s0 - sgn_x * 0.025, s0 + sgn_x * 0.028, 0.062, 'phillips', 12), ms['screwBlack']))
    return parts

def detail_romeo4t(ms, parts):
    def top_y(x):
        return 1.93 + (0.20 - x) * 0.30
    # + and - symbols on the outer two top buttons (r4t_bp1); middle NV button left plain
    for kind, bx in (('plus', 0.34), ('minus', -0.14)):
        by = top_y(bx) + 0.112
        # buttons are tilted with the deck; lay flat symbols slightly above button top
        z0 = 0.0
        s = 0.09; t = 0.022
        parts.append(fin(box(f'r4t_sym_h_{kind}', bx - s / 2, bx + s / 2, by - 0.012, by + 0.012, -t * 2, t * 2), ms['r4tBody2']))
        if kind == 'plus':
            parts.append(fin(box(f'r4t_sym_v_{kind}', bx - t / 2, bx + t / 2, by - 0.012, by + 0.012, -s / 2, s / 2), ms['r4tBody2']))
    # Replace coarse 8/10-lobe knobs with fine straight knurling (r4t_bp1: battery cap ~24 fine grooves,
    # windage & elevation turrets finely knurled). Same outer radius and height, so the silhouette is unchanged.
    drop = ('r4t_batt_cap', 'r4t_wd_turret', 'r4t_el_turret')
    for o in [o for o in parts if o.name.startswith(drop)]:
        parts.remove(o); bpy.data.objects.remove(o)
    # battery cap: z 0.74 .. 0.98, r 0.35
    parts.append(fin(knurl_band('r4t_batt_cap_k', 'z', 0.24, 1.54, 0.745, 0.955, 0.35, 0.022, 26), ms['knurlBlack'], 0.008, 1))
    parts.append(fin(cyl_ab('r4t_batt_cap_top', 'z', None, 0.24, 1.54, 0.95, 0.98, 0.325, 28), ms['knurlBlack'], 0.006, 1))
    parts.append(fin(box('r4t_batt_slot', 0.24 - 0.17, 0.24 + 0.17, 1.54 - 0.022, 1.54 + 0.022, 0.972, 0.982), ms['hole']))
    # windage turret right-rear: z 0.64 .. 0.84, r 0.19
    parts.append(fin(knurl_band('r4t_wd_turret_k', 'z', -0.61, 1.41, 0.645, 0.825, 0.19, 0.016, 18), ms['knurlBlack'], 0.006, 1))
    parts.append(fin(cyl_ab('r4t_wd_turret_top', 'z', None, -0.61, 1.41, 0.82, 0.84, 0.172, 20), ms['knurlBlack'], 0.004, 1))
    # elevation turret top rear: y 1.98 .. 2.24, r 0.20
    parts.append(fin(knurl_band('r4t_el_turret_k', 'y', -0.61, 0.0, 1.985, 2.215, 0.20, 0.016, 18), ms['knurlBlack'], 0.006, 1))
    parts.append(fin(cyl_ab('r4t_el_turret_top', 'y', None, -0.61, 0.0, 2.21, 2.24, 0.18, 20), ms['knurlBlack'], 0.004, 1))
    # Windage turret slot on the right side
    parts.append(fin(screw('r4t_wd_scr', 'z', None, -0.61, 1.41, 0.80, 0.815, 0.08, 'slot', 14), ms['r4tBody2']))
    return parts

# ==== PB33 AEMS helpers ====
def zprism(name, poly_xy, z0, z1):
    """Extrude a polygon drawn in the side (x, y) plane across z0..z1 (alias of prism)."""
    return prism(name, poly_xy, z0, z1)

def stadium_xy(cx, cy, half_len, r, n=8):
    """Oval-ended (stadium) outline in the side plane, long axis along x."""
    pts = []
    a = half_len - r
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi * i / n
        pts.append((cx + a + r * math.cos(t), cy + r * math.sin(t)))
    for i in range(n + 1):
        t = math.pi / 2 + math.pi * i / n
        pts.append((cx - a + r * math.cos(t), cy + r * math.sin(t)))
    return pts

def build_aems_pb33():
    reset(); ms = make_mats(); parts = []
    B = ms['aemsBody']; B2 = ms['aemsBody2']
    yb, yt = 0.84, 2.54          # body bottom / roof top: 1.70" body height (published)
    yc = 1.66
    hw = 0.77                    # body half width 1.54" (published)

    # ---- body: cross-section lofted along x. Lower body tapers in to the mount width (no overhang).
    def sec(hw_, top_ch, top, bot_hw, bot):
        return [
            ( hw_ - top_ch, top),
            ( hw_,          top - top_ch),
            ( hw_,          1.06),
            ( bot_hw,       bot),
            (-bot_hw,       bot),
            (-hw_,          1.06),
            (-hw_,          top - top_ch),
            (-hw_ + top_ch, top),
        ]
    body_st = [
        ( 1.06, sec(0.71, 0.20, yt - 0.05, 0.60, yb + 0.05)),
        ( 0.98, sec(hw,   0.22, yt,        0.63, yb)),
        (-0.98, sec(hw,   0.22, yt,        0.63, yb)),
        (-1.06, sec(0.71, 0.20, yt - 0.05, 0.60, yb + 0.05)),
    ]
    body = loft_x('aems_body', body_st)
    # viewing tunnel
    boolean(body, box('aems_win_cut', -1.25, 1.25, yc - 0.47, yc + 0.47, -0.55, 0.55), 'DIFFERENCE')

    # corner grip grooves: 3 short horizontal grooves on each front/rear corner, both sides
    for sgn in (-1, 1):
        for x_lo, x_hi in [(0.76, 1.12), (-1.12, -0.76)]:
            for gy in (1.80, 2.00, 2.20):
                boolean(body, box('aems_grv', x_lo, x_hi, gy - 0.028, gy + 0.028, sgn * 0.735, sgn * 0.86), 'DIFFERENCE')

    # top: slim recessed solar strip (across the middle), round finger dish at each end
    boolean(body, box('aems_solar_cut', -0.40, 0.40, yt - 0.045, yt + 0.05, -0.40, 0.40), 'DIFFERENCE')
    boolean(body, cyl('aems_well_f', ( 0.72, yt + 0.01, 0.0), 'y', 0.20, 0.09, 24), 'DIFFERENCE')
    boolean(body, cyl('aems_well_r', (-0.72, yt + 0.01, 0.0), 'y', 0.20, 0.09, 24), 'DIFFERENCE')
    parts.append(fin(body, B, 0.0, 1))
    parts.append(fin(box('aems_solar', -0.385, 0.385, yt - 0.045, yt - 0.018, -0.385, 0.385), ms['solarDark'], 0.004, 1))

    # cover latches at each end, sitting on the roof and overhanging the end, offset to opposite sides (aems_d1/d2)
    for x_end, sx, zo in [(1.00, 1, 0.30), (-1.00, -1, -0.30)]:
        lp = [
            (x_end - sx * 0.16, yt - 0.02), (x_end + sx * 0.10, yt - 0.02),
            (x_end + sx * 0.10, yt + 0.07), (x_end - sx * 0.02, yt + 0.10),
            (x_end - sx * 0.20, yt + 0.05),
        ]
        parts.append(fin(prism('aems_latch', lp, zo - 0.17, zo + 0.17), ms['rubber'], 0.012, 1))

    # ---- side armour panels: large raised panel, wide top, slanting in at the lower corners
    for sgn in (-1, 1):
        pp = [(-0.60, 2.36), (0.60, 2.36), (0.66, 2.28), (0.66, 1.80), (0.44, 1.52),
              (-0.44, 1.52), (-0.66, 1.80), (-0.66, 2.28)]
        z0, z1 = sorted([sgn * 0.755, sgn * 0.815])
        parts.append(fin(prism('aems_armour', pp, z0, z1), B, 0.012, 1))
        # blank oval-ended name plate in the middle of the panel
        z0, z1 = sorted([sgn * 0.805, sgn * 0.835])
        parts.append(fin(prism('aems_nameplate', stadium_xy(0.0, 2.00, 0.43, 0.125), z0, z1), B2, 0.012, 2))

    # ---- front & rear lens hoods: rounded-corner frames, recessed glass
    for x_end, sx, nm in [(1.06, 1, 'f'), (-1.06, -1, 'r')]:
        xa, xb = sorted([x_end - sx * 0.02, x_end + sx * 0.07])
        outer = rounded_poly([(-0.66, 1.08), (0.66, 1.08), (0.66, 2.36), (-0.66, 2.36)], 0.17, 5)
        inner = rounded_poly([(-0.545, 1.20), (0.545, 1.20), (0.545, 2.14), (-0.545, 2.14)], 0.11, 5)
        bez = extrude_x('aems_hood_' + nm, outer, xa, xb)
        boolean(bez, extrude_x('aems_hood_c_' + nm, inner, xa - 0.05, xb + 0.05), 'DIFFERENCE')
        parts.append(fin(bez, B2, 0.008, 1))
        # hinge below the hood, one screw each side
        hx0, hx1 = sorted([x_end - sx * 0.01, x_end + sx * 0.075])
        parts.append(fin(box('aems_hinge_' + nm, hx0, hx1, 0.90, 1.10, -0.40, 0.40), B, 0.012, 1))
        for zs in (-0.24, 0.24):
            s0 = x_end + sx * 0.07
            parts.append(fin(screw('aems_hscr_%s_%s' % (nm, zs), 'x', None, 0.99, zs, s0 - sx * 0.005, s0 + sx * 0.03, 0.058, 'phillips', 12), ms['screwBlack']))
    parts.append(fin(box('aems_lens_f', 0.99, 1.02, yc - 0.45, yc + 0.45, -0.535, 0.535), ms['roseLens']))
    parts.append(fin(box('aems_lens_r', -1.02, -0.99, yc - 0.45, yc + 0.45, -0.535, 0.535), ms['roseLensR']))

    # ---- left side (-z): raised surround with two big rounded-square + / - pads, large round slotted dial
    zs_in, zs_out = -0.765, -0.815
    sur = rounded_poly([(-0.08, 0.95), (0.86, 0.95), (0.86, 1.40), (-0.08, 1.40)], 0.06, 4)
    parts.append(fin(prism('aems_btn_surround', sur, zs_out, zs_in), B2, 0.012, 1))
    for nm, x0, x1 in [('plus', 0.44, 0.81), ('minus', -0.03, 0.34)]:
        pad = rounded_poly([(x0, 0.99), (x1, 0.99), (x1, 1.36), (x0, 1.36)], 0.06, 4)
        parts.append(fin(prism('aems_btn_' + nm, pad, zs_out - 0.025, zs_out + 0.005), ms['rubber'], 0.012, 2))
    plus_minus(parts, ms, 'plus', 0.625, 1.175, zs_out - 0.025, -1, size=0.17, t=0.036, h=0.012)
    plus_minus(parts, ms, 'minus', 0.155, 1.175, zs_out - 0.025, -1, size=0.17, t=0.036, h=0.012)
    parts.append(fin(cyl('aems_wd_rim', (-0.50, 1.17, -0.79), 'z', 0.215, 0.05, 28), ms['screwBlack'], 0.008, 1))
    parts.append(fin(cyl('aems_wd_dial', (-0.50, 1.17, -0.815), 'z', 0.165, 0.05, 28), B2, 0.006, 1))
    parts.append(fin(box('aems_wd_slot', -0.64, -0.36, 1.15, 1.19, -0.85, -0.83), ms['hole']))

    # ---- right side (+z): battery tray (2 screws) + round slotted dial
    tray = stadium_xy(0.24, 1.12, 0.50, 0.12)
    parts.append(fin(prism('aems_batt_tray', tray, 0.765, 0.81), B2, 0.01, 1))
    for xs in (-0.14, 0.62):
        parts.append(fin(screw('aems_tray_scr_%s' % xs, 'z', None, xs, 1.12, 0.805, 0.835, 0.075, 'phillips', 14), ms['screwBlack']))
    parts.append(fin(cyl('aems_el_rim', (-0.56, 1.14, 0.79), 'z', 0.20, 0.05, 28), ms['screwBlack'], 0.008, 1))
    parts.append(fin(cyl('aems_el_dial', (-0.56, 1.14, 0.815), 'z', 0.15, 0.05, 28), B2, 0.006, 1))
    parts.append(fin(box('aems_el_slot', -0.58, -0.54, 1.03, 1.25, 0.83, 0.85), ms['hole']))

    # ---- mount: tapered, top matches the tapered body bottom; three small rounded windows, outer ones slanted
    mnt_poly = [
        (-0.72, -0.16), (0.72, -0.16), (0.78, -0.04),
        ( 1.02, 0.86), (-1.02, 0.86), (-0.78, -0.04),
    ]
    mnt = prism('aems_mount', mnt_poly, -0.60, 0.60)
    rail_zy = [(-0.42, -0.18), (-0.36, -0.10), (-0.43, -0.02), (-0.41, 0.00),
               (0.41, 0.00), (0.43, -0.02), (0.36, -0.10), (0.42, -0.18)]
    boolean(mnt, extrude_x('aems_rail_cut', rail_zy, -1.10, 1.10), 'DIFFERENCE')
    wins = [
        rounded_poly([(0.40, 0.40), (0.70, 0.44), (0.74, 0.64), (0.44, 0.62)], 0.06, 4),
        rounded_poly([(-0.17, 0.41), (0.17, 0.41), (0.17, 0.63), (-0.17, 0.63)], 0.06, 4),
        rounded_poly([(-0.70, 0.44), (-0.40, 0.40), (-0.44, 0.62), (-0.74, 0.64)], 0.06, 4),
    ]
    for i, wp in enumerate(wins):
        boolean(mnt, prism('aems_mwin_%d' % i, wp, -0.75, 0.75), 'DIFFERENCE')
    boolean(mnt, box('aems_mtunnel', -1.10, 1.10, 0.30, 0.70, -0.30, 0.30), 'DIFFERENCE')
    parts.append(fin(mnt, ms['anoBlack2'], 0.012, 1))
    parts.append(fin(box('aems_clamp_l', -0.42, 0.42, -0.14, 0.22, -0.63, -0.56), B2, 0.012, 1))
    parts.append(fin(cyl('aems_xbolt_l', (0.0, 0.05, -0.64), 'z', 0.10, 0.04, 16), ms['steel'], 0.005, 1))
    parts.append(fin(cyl('aems_xbolt_r', (0.0, 0.10, 0.60), 'z', 0.16, 0.08, 20), B2, 0.012, 1))
    parts.append(fin(screw('aems_xbolt_r_scr', 'z', None, 0.0, 0.10, 0.635, 0.645, 0.06, 'torx', 12), ms['screwBlack']))
    save_part('optics_aems.glb', parts)



def build_aems_pb33b():
    reset(); ms = make_mats(); parts = []
    B = ms['aemsBody']; B2 = ms['aemsBody2']
    yb, yt = 0.84, 2.54          # body bottom / roof top: 1.70" body height (published)
    yc = 1.66
    hw = 0.77                    # body half width 1.54" (published)
    ytap = 1.46                  # side taper (front-to-back) starts at the top of the buttons

    # ---- one solid from roof to mount foot: side outline tapers in one straight line from ytap down
    out = [
        ( 1.08, yt - 0.04), ( 1.04, yt),
        (-1.04, yt), (-1.08, yt - 0.04),
        (-1.08, ytap),
        (-0.73, -0.16),
        ( 0.73, -0.16),
        ( 1.08, ytap),
    ]
    body = prism('aems_body', out, -hw, hw)
    # width: full width down to the buttons, then slight inward taper to the foot (front view)
    bm = bmesh.new(); bm.from_mesh(body.data)
    for v in bm.verts:
        y = v.co.z
        if y < ytap:
            s = 1.0 + 0.05 * (ytap - y) / (ytap + 0.16)
            v.co.y *= s
    bm.to_mesh(body.data); bm.free()

    # crisp flat chamfers: roof edges to the sides, and the 4 vertical front/rear corners
    def cut(c):
        boolean(body, c, 'DIFFERENCE')
    # roof chamfers as hull wedges
    for sgn in (-1, 1):
        pts = []
        for x in (-1.3, 1.3):
            pts += [(x, yt, sgn * 0.55), (x, yt + 0.5, sgn * 0.55), (x, yt + 0.5, sgn * 1.1), (x, yt - 0.22, sgn * 1.1), (x, yt - 0.22, sgn * hw)]
        cut(hull('aems_roofch', pts))
    # vertical corner chamfers at front/rear x edges (45 deg, 0.13)
    for sx in (-1, 1):
        for sz in (-1, 1):
            pts = []
            for y in (-0.3, 2.8):
                pts += [(sx * 1.30, y, sz * (hw - 0.13)), (sx * (1.08 - 0.13), y, sz * 1.1), (sx * 1.30, y, sz * 1.1)]
            cut(hull('aems_cornch', pts))
    # lower front/rear chamfer on the tapered ends (front view shows chamfered lower hood corners)
    boolean(body, box('aems_win_cut', -1.3, 1.3, yc - 0.47, yc + 0.47, -0.55, 0.55), 'DIFFERENCE')

    # corner grip notches: 3 deep stepped notches cut into each front/rear corner, both sides
    for sx in (-1, 1):
        for sz in (-1, 1):
            for gy in (1.76, 1.97, 2.18):
                z0, z1 = sorted([sz * (hw - 0.11), sz * 0.95])
                cut(box('aems_notch', min(sx * 0.86, sx * 1.30), max(sx * 0.86, sx * 1.30), gy - 0.045, gy + 0.045, z0, z1))

    # top: slim recessed solar strip, round finger dish at each end
    cut(box('aems_solar_cut', -0.40, 0.40, yt - 0.04, yt + 0.05, -0.40, 0.40))
    cut(cyl('aems_well_f', ( 0.72, yt + 0.012, 0.0), 'y', 0.20, 0.09, 24))
    cut(cyl('aems_well_r', (-0.72, yt + 0.012, 0.0), 'y', 0.20, 0.09, 24))

    # mount windows: higher, close under the body, wider, thin webs; outer ones slanted
    wins = [
        rounded_poly([(0.335, 0.56), (0.83, 0.615), (0.905, 0.815), (0.375, 0.80)], 0.045, 3),
        rounded_poly([(-0.225, 0.565), (0.225, 0.565), (0.225, 0.81), (-0.225, 0.81)], 0.045, 3),
        rounded_poly([(-0.83, 0.615), (-0.335, 0.56), (-0.375, 0.80), (-0.905, 0.815)], 0.045, 3),
    ]
    for i, wp in enumerate(wins):
        cut(prism('aems_mwin_%d' % i, wp, -0.95, -0.625))
        cut(prism('aems_mwin_%dr' % i, wp, 0.625, 0.95))
    # front-to-rear tunnel (wide open window seen from the front)
    cut(box('aems_mtunnel', -1.10, 1.10, 0.16, 0.72, -0.575, 0.575))
    # rail channel
    rail_zy = [(-0.42, -0.18), (-0.36, -0.10), (-0.43, -0.02), (-0.41, 0.00),
               (0.41, 0.00), (0.43, -0.02), (0.36, -0.10), (0.42, -0.18)]
    cut(extrude_x('aems_rail_cut', rail_zy, -1.10, 1.10))
    # small notch each side of the lower cross screw on the left mount side
    for nx in (-0.20, 0.20):
        cut(prism('aems_snotch', rounded_poly([(nx - 0.05, -0.18), (nx + 0.05, -0.18), (nx + 0.05, 0.02), (nx - 0.05, 0.02)], 0.04, 3), -0.95, -0.66))
    parts.append(fin(body, B, 0.0, 1))
    parts.append(fin(box('aems_solar', -0.385, 0.385, yt - 0.04, yt - 0.016, -0.385, 0.385), ms['solarDark'], 0.0, 1))

    # cover latches at each end
    for x_end, sx, zo in [(1.00, 1, 0.30), (-1.00, -1, -0.30)]:
        lp = [
            (x_end - sx * 0.16, yt - 0.02), (x_end + sx * 0.10, yt - 0.02),
            (x_end + sx * 0.10, yt + 0.07), (x_end - sx * 0.02, yt + 0.10),
            (x_end - sx * 0.20, yt + 0.05),
        ]
        parts.append(fin(prism('aems_latch', lp, zo - 0.17, zo + 0.17), ms['rubber'], 0.0, 1))

    # ---- armour panels: ~60% of body length at top, from just under roof edge down to the buttons
    for sgn in (-1, 1):
        pp = [(-0.65, 2.46), (0.65, 2.46), (0.69, 2.40), (0.69, 1.80), (0.47, 1.45),
              (-0.47, 1.45), (-0.69, 1.80), (-0.69, 2.40)]
        z0, z1 = sorted([sgn * (hw - 0.012), sgn * (hw + 0.045)])
        parts.append(fin(prism('aems_armour', pp, z0, z1), B, 0.0, 1))
        z0, z1 = sorted([sgn * (hw + 0.040), sgn * (hw + 0.068)])
        parts.append(fin(prism('aems_nameplate', stadium_xy(0.0, 1.99, 0.55, 0.165), z0, z1), B2, 0.0, 1))

    hoods = {}
    # ---- front & rear lens hoods: nearly full body width, crisp chamfered corners
    for x_end, sx, nm in [(1.08, 1, 'f'), (-1.08, -1, 'r')]:
        xa, xb = sorted([x_end - sx * 0.02, x_end + sx * 0.06])
        outer = [(-0.56, 1.06), (0.56, 1.06), (0.74, 1.24), (0.74, 2.20), (0.56, 2.38), (-0.56, 2.38), (-0.74, 2.20), (-0.74, 1.24)]
        inner = rounded_poly([(-0.57, 1.19), (0.57, 1.19), (0.57, 2.15), (-0.57, 2.15)], 0.10, 4)
        bez = extrude_x('aems_hood_' + nm, outer, xa, xb)
        boolean(bez, extrude_x('aems_hood_c_' + nm, inner, xa - 0.05, xb + 0.05), 'DIFFERENCE')
        hoods[sx] = bez
        hx0, hx1 = sorted([x_end - sx * 0.01, x_end + sx * 0.07])
        parts.append(fin(box('aems_hinge_' + nm, hx0, hx1, 0.90, 1.08, -0.40, 0.40), B, 0.0, 1))
        for zs in (-0.24, 0.24):
            s0 = x_end + sx * 0.065
            parts.append(fin(screw('aems_hscr_%s_%s' % (nm, zs), 'x', None, 0.99, zs, s0 - sx * 0.005, s0 + sx * 0.028, 0.056, 'phillips', 12), ms['screwBlack']))
    # close the corner grooves off from the lens: charcoal backing plate just inside each groove floor
    for sx in (-1, 1):
        for sz in (-1, 1):
            xa, xb = sorted([sx * 0.84, sx * 1.17])
            z0, z1 = sorted([sz * 0.585, sz * 0.675])
            parts.append(fin(box('aems_groove_back', xa, xb, 1.66, 2.30, z0, z1), B, 0.0, 1))

    # corner notches continue through the lens hood frames so they show in the side outline
    for x_end, sx in [(1.08, 1), (-1.08, -1)]:
        for sz in (-1, 1):
            for gy in (1.76, 1.97, 2.18):
                z0, z1 = sorted([sz * 0.665, sz * 0.95])
                xa, xb = sorted([x_end - sx * 0.10, x_end + sx * 0.12])
                boolean(hoods[sx], box('aems_hnotch', xa, xb, gy - 0.045, gy + 0.045, z0, z1), 'DIFFERENCE')

    for bez in hoods.values():
        parts.append(fin(bez, B2, 0.0, 1))
    parts.append(fin(box('aems_lens_f', 1.00, 1.03, yc - 0.46, yc + 0.46, -0.56, 0.56), ms['roseLens']))
    parts.append(fin(box('aems_lens_r', -1.03, -1.00, yc - 0.46, yc + 0.46, -0.56, 0.56), ms['roseLensR']))

    # side surface z at height y (follows the width taper), negative = left
    def zside(y):
        s = 1.0 if y >= ytap else 1.0 + 0.05 * (ytap - y) / (ytap + 0.16)
        return hw * s

    # ---- left side (-z): surround + two rounded-square pads, large round slotted dial with metal rim
    zin = -zside(1.2) + 0.01; zout = -zside(1.2) - 0.04
    sur = rounded_poly([(-0.08, 0.96), (0.88, 0.96), (0.88, 1.42), (-0.08, 1.42)], 0.05, 3)
    parts.append(fin(prism('aems_btn_surround', sur, zout, zin), B2, 0.0, 1))
    for nm, x0, x1 in [('plus', 0.45, 0.83), ('minus', -0.03, 0.35)]:
        pad = rounded_poly([(x0, 1.00), (x1, 1.00), (x1, 1.38), (x0, 1.38)], 0.06, 3)
        parts.append(fin(prism('aems_btn_' + nm, pad, zout - 0.025, zout + 0.005), B2, 0.0, 1))
    plus_minus(parts, ms, 'plus', 0.64, 1.19, zout - 0.025, -1, size=0.18, t=0.038, h=0.012)
    plus_minus(parts, ms, 'minus', 0.16, 1.19, zout - 0.025, -1, size=0.18, t=0.038, h=0.012)
    parts.append(fin(cyl('aems_wd_rim', (-0.50, 1.19, zout + 0.02), 'z', 0.225, 0.05, 28), ms['screwBlack'], 0.0, 1))
    parts.append(fin(cyl('aems_wd_dial', (-0.50, 1.19, zout - 0.01), 'z', 0.17, 0.05, 28), B2, 0.0, 1))
    parts.append(fin(box('aems_wd_slot', -0.64, -0.36, 1.17, 1.21, zout - 0.045, zout - 0.025), ms['hole']))

    # ---- right side (+z): battery tray + round slotted dial
    zr = zside(1.12)
    parts.append(fin(prism('aems_batt_tray', stadium_xy(0.24, 1.12, 0.50, 0.12), zr - 0.01, zr + 0.035), B2, 0.0, 1))
    for xs in (-0.14, 0.62):
        parts.append(fin(screw('aems_tray_scr_%s' % xs, 'z', None, xs, 1.12, zr + 0.03, zr + 0.058, 0.075, 'phillips', 14), ms['screwBlack']))
    parts.append(fin(cyl('aems_el_rim', (-0.56, 1.14, zr - 0.02), 'z', 0.21, 0.05, 28), ms['screwBlack'], 0.0, 1))
    parts.append(fin(cyl('aems_el_dial', (-0.56, 1.14, zr + 0.01), 'z', 0.16, 0.05, 28), B2, 0.0, 1))
    parts.append(fin(box('aems_el_slot', -0.58, -0.54, 1.03, 1.25, zr + 0.025, zr + 0.045), ms['hole']))

    # ---- lower cross screw on the left mount side (round, no plate)
    zl = -zside(0.05)
    parts.append(fin(cyl('aems_xbolt_l', (0.0, 0.02, zl - 0.012), 'z', 0.105, 0.03, 20), ms['steel'], 0.0, 1))
    parts.append(fin(cyl('aems_xbolt_r', (0.0, 0.10, -zl + 0.01), 'z', 0.15, 0.05, 20), B2, 0.0, 1))
    save_part('optics_aems.glb', parts)



# ==============================================================================
# PB33: SIG ROMEO4T-PRO rebuilt from scratch (build_romeo4t_v2)
# Published: length 2.66"; bore centre y = 1.41" (stock mount, no spacer).
# Everything else traced from romeo4t_eo1.jpg, r4t_bp1.jpg and the right-front
# view in the OpticsPlanet ROMEO4T-PRO sell sheet (approx).
# Model frame: +x muzzle, +y up, +z right.
# ==============================================================================
R4_YC = 1.41

def r4_lerp(a, b, t):
    return a + (b - a) * t

def r4_clamp(v, lo, hi):
    return max(lo, min(hi, v))

def r4_ss(t):
    t = r4_clamp(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)

def r4_shroud_params(x):
    """yt top of ramp, zs side half-width, a top of side flat, b bottom of side flat."""
    if x >= -0.93:
        yt = 1.905 + (0.40 - x) * (0.275 / 1.33)
    else:
        yt = 1.905 + (0.40 + 0.93) * (0.275 / 1.33) - (-0.93 - x) * 0.9
    if x >= -0.90:
        zs = 0.600 + 0.072 * r4_clamp((0.40 - x) / 1.30, 0.0, 1.0)
    else:
        zs = 0.672 - 0.35 * (-0.90 - x)
    # side flat grows out of a point at the front (x ~ 0.33) into a band at the rear
    g = r4_ss((0.33 - x) / 0.75)
    a = R4_YC + 0.29 * g
    b = R4_YC - 0.29 * g
    return yt, zs, a, b

def r4_shroud_sec(x, n_arc=7):
    yt, zs, a, b = r4_shroud_params(x)
    kb = r4_clamp((0.40 - x) / 0.22, 0.0, 1.0)
    yb = r4_lerp(0.80, 0.845, kb)
    pts = [(0.0, yt)]
    z_top = 0.27
    y_top = yt - 0.045
    pts.append((z_top, y_top))
    pts.append((zs, a))
    pts.append((zs, b))
    z_low = 0.555
    y_low = r4_lerp(b - 0.005, 0.905, kb)
    y_low = min(b - 0.004, y_low)
    pts.append((z_low, y_low))
    a0 = math.atan2(y_low - R4_YC, z_low)
    rb0 = math.hypot(z_low, y_low - R4_YC)
    rb1 = R4_YC - yb
    for i in range(1, n_arc + 1):
        t = i / n_arc
        ang = r4_lerp(a0, -math.pi / 2, t)
        rr = r4_lerp(rb0, rb1, t)
        pts.append((rr * math.cos(ang), R4_YC + rr * math.sin(ang)))
    full = list(pts)
    for z, y in reversed(pts[1:-1]):
        full.append((-z, y))
    return full


def r4_pocket_cutter(name, outline, sgn, depth=0.014, out=0.06):
    """Cutter for the recessed side area: side-plane outline extruded in z, inner face
    following the side surface zs(x) minus depth."""
    xs = sorted(set([p[0] for p in outline] + [-0.9, -0.6, -0.3, 0.0, 0.2]))
    # build a prism whose z faces follow zs(x): do it as a loft along y? simpler: loft along x
    # cross-section in (z, y): rectangle from ylo to yhi spanning the outline's y range
    ys = [p[1] for p in outline]
    ylo, yhi = min(ys) - 0.001, max(ys) + 0.001
    # The outline is not a rectangle; instead make the cutter by extruding outline in z and
    # then it has flat z faces. Use a flat inner face at min(zs) - depth would overcut.
    # So construct mesh directly: for each outline vertex use its own x to get zs.
    bm = bmesh.new()
    inner, outer = [], []
    for x, y in outline:
        zs = r4_shroud_params(x)[1]
        zi = sgn * (zs - depth); zo = sgn * (zs + out)
        inner.append(bm.verts.new(V(x, y, zi)))
        outer.append(bm.verts.new(V(x, y, zo)))
    n = len(outline)
    bm.faces.new(inner); bm.faces.new(list(reversed(outer)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([inner[i], inner[j], outer[j], outer[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def r4_side_pocket_outline():
    """Elongated arrow outline of the recessed side text area (side plane x, y)."""
    top = [(-0.965, 1.665), (-0.45, 1.680), (-0.12, 1.660), (0.10, 1.600), (0.24, 1.505), (0.315, 1.410)]
    bot = [(0.24, 1.315), (0.10, 1.220), (-0.12, 1.160), (-0.45, 1.140), (-0.965, 1.155)]
    return top + bot

def r4_ear(name, xc, R, ang_deg, ln=0.075, w=0.055, th=0.10, mat=None):
    """Small rounded tab on a cover ring at clock angle ang_deg (0 = 12 o'clock, + toward +z)."""
    a = math.radians(ang_deg)
    uy, uz = math.cos(a), math.sin(a)
    r0 = R - 0.03
    c = (xc, R4_YC + (r0 + ln * 0.5) * uy, (r0 + ln * 0.5) * uz)
    ob = box(name, -th / 2, th / 2, -ln / 2, ln / 2, -w / 2, w / 2)
    # orient local axes: x -> x, local y -> radial, local z -> tangential
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for v in bm.verts:
        lx, ly, lz = v.co.x, v.co.z, -v.co.y   # blender -> model
        mx = c[0] + lx
        my = c[1] + ly * uy - lz * uz
        mz = c[2] + ly * uz + lz * uy
        v.co = V(mx, my, mz)
    bm.to_mesh(ob.data); bm.free()
    return ob

def build_romeo4t_v2():
    reset(); ms = make_mats(); parts = []
    yc = R4_YC
    B = ms['r4tBody']; B2 = ms['r4tBody2']

    # ---- 1. optical tube with front & rear bores -------------------------------
    prof = [
        ( 1.07, 0.00), ( 1.07, 0.470),
        ( 1.17, 0.470), ( 1.17, 0.600),
        ( 0.80, 0.600),
        ( 0.80, 0.576), ( 0.47, 0.576),
        ( 0.44, 0.590), (-0.98, 0.590),
        (-1.00, 0.600), (-1.17, 0.600),
        (-1.17, 0.470), (-1.07, 0.470), (-1.07, 0.00),
    ]
    tube = lathe_x_at('r4t_tube', prof, yc, 0.0, 24)
    # small notch/port on the left of the front collar
    notch = box('r4t_notch', 0.585, 0.705, yc + 0.02, yc + 0.17, -0.70, -0.50)
    boolean(tube, notch, 'DIFFERENCE')
    parts.append(fin(tube, B, 0.004, 1))
    parts.append(fin(cyl('r4t_obj_lens', (1.085, yc, 0.0), 'x', 0.466, 0.02, 28), ms['r4tLens']))
    parts.append(fin(cyl('r4t_ocu_lens', (-1.085, yc, 0.0), 'x', 0.466, 0.02, 28), ms['r4tLens']))

    # ---- 2. faceted shroud -----------------------------------------------------
    xs = [0.47, 0.40, 0.36, 0.32, 0.24, 0.16, 0.08, 0.00, -0.10, -0.20, -0.30, -0.40, -0.50,
          -0.60, -0.70, -0.80, -0.90, -0.95, -0.985]
    shroud = loft_x('r4t_shroud', [(x, r4_shroud_sec(x)) for x in xs])
    # recessed side text areas (shallow pockets, fine edges)
    outl = r4_side_pocket_outline()
    for sgn in (-1, 1):
        boolean(shroud, r4_pocket_cutter('r4t_pocket', outl, sgn, 0.022, 0.08), 'DIFFERENCE')
    # elevation turret well between the two rear ears
    well = box('r4t_well', -0.93, -0.55, 2.045, 2.60, -0.183, 0.183)
    boolean(shroud, well, 'DIFFERENCE')
    parts.append(fin(shroud, B, 0.0))

    # ---- 3. top buttons on the ramp --------------------------------------------
    def ramp_y(x):
        return 1.905 + (0.40 - x) * (0.275 / 1.33)
    for i, bx in enumerate((0.20, -0.035, -0.27)):
        top = ramp_y(bx)
        top = top + 0.012 + 0.018 * (0.36 - bx) / 0.86 + 0.004
        btn = box(f'r4t_btn_{i}', bx - 0.080, bx + 0.080, top - 0.05, top + 0.030, -0.125, 0.125)
        parts.append(fin(btn, ms['rubber'], 0.022, 1))
        if i != 1:
            sy = top + 0.030
            parts.append(fin(box(f'r4t_sym_h{i}', bx - 0.045, bx + 0.045, sy - 0.004, sy + 0.007, -0.011, 0.011), ms['r4tBody2']))
            if i == 0:
                parts.append(fin(box(f'r4t_sym_v{i}', bx - 0.011, bx + 0.011, sy - 0.004, sy + 0.007, -0.045, 0.045), ms['r4tBody2']))

    # raised top ridge (spine) from front of the ramp back to the turret well
    ridge_poly = [(0.36, ramp_y(0.36) - 0.06), (0.36, ramp_y(0.36) + 0.012),
                  (-0.50, ramp_y(-0.50) + 0.030), (-0.50, ramp_y(-0.50) - 0.06)]
    parts.append(fin(prism('r4t_ridge', ridge_poly, -0.165, 0.165), B, 0.008, 1))
    # rear turret ears: two raised cheeks flanking the elevation turret
    for sgn in (-1, 1):
        z0, z1 = sorted((sgn * 0.150, sgn * 0.285))
        ear = prism('r4t_tear', [(-0.985, 2.00), (-0.50, 2.00), (-0.50, ramp_y(-0.50) + 0.035),
                                 (-0.93, 2.225), (-0.985, 2.19)], z0, z1)
        parts.append(fin(ear, B, 0.008, 1))

    # ---- 4. elevation turret (top rear, sunk between ears) ---------------------
    parts.append(fin(cyl_ab('r4t_el_base', 'y', None, -0.735, 0.0, 1.95, 2.03, 0.17, 28), B, 0.004, 1))
    parts.append(fin(knurl_band('r4t_el_k', 'y', -0.735, 0.0, 2.02, 2.165, 0.176, 0.012, 14), ms['knurlBlack'], 0.004, 1))
    cap = cyl_ab('r4t_el_cap', 'y', None, -0.735, 0.0, 2.16, 2.225, 0.168, 32)
    boolean(cap, box('r4t_el_slot', -0.735 - 0.15, -0.735 + 0.15, 2.205, 2.25, -0.026, 0.026), 'DIFFERENCE')
    parts.append(fin(cap, ms['knurlBlack'], 0.006, 1))

    # ---- 5. right side: battery cap and windage cap ---------------------------
    parts.append(fin(cyl_ab('r4t_batt_boss', 'z', None, 0.20, yc + 0.03, 0.50, 0.66, 0.40, 28), B, 0.006, 1))
    parts.append(fin(knurl_band('r4t_batt_k', 'z', 0.20, yc + 0.03, 0.645, 0.905, 0.385, 0.016, 18), ms['knurlBlack'], 0.006, 1))
    bc = cyl_ab('r4t_batt_face', 'z', None, 0.20, yc + 0.03, 0.90, 0.925, 0.366, 28)
    boolean(bc, box('r4t_batt_slot', 0.20 - 0.21, 0.20 + 0.21, yc + 0.03 - 0.03, yc + 0.03 + 0.03, 0.905, 0.95), 'DIFFERENCE')
    parts.append(fin(bc, ms['knurlBlack'], 0.006, 1))
    parts.append(fin(cyl_ab('r4t_wd_boss', 'z', None, -0.72, yc, 0.52, 0.64, 0.185, 28), B, 0.005, 1))
    parts.append(fin(knurl_band('r4t_wd_k', 'z', -0.72, yc, 0.63, 0.775, 0.176, 0.010, 14), ms['knurlBlack'], 0.004, 1))
    wc = cyl_ab('r4t_wd_face', 'z', None, -0.72, yc, 0.77, 0.79, 0.162, 30)
    boolean(wc, box('r4t_wd_slot', -0.72 - 0.11, -0.72 + 0.11, yc - 0.02, yc + 0.02, 0.80, 0.84), 'DIFFERENCE')
    parts.append(fin(wc, ms['knurlBlack'], 0.004, 1))

    # ---- 6. flip-cover rings ---------------------------------------------------
    def cover(name, x0, x1, r_in, r_out):
        return ring_axis(name, 'x', yc, 0.0, x0, x1, r_in, r_out, 24)
    fc = cover('r4t_fcov', 1.165, 1.315, 0.505, 0.652)
    parts.append(fin(fc, B2, 0.008, 1))
    parts.append(fin(ring_axis('r4t_fcov_lip', 'x', yc, 0.0, 1.30, 1.33, 0.505, 0.60, 22), B2, 0.004, 1))
    rc = cover('r4t_rcov', -1.315, -1.165, 0.505, 0.652)
    parts.append(fin(rc, B2, 0.008, 1))
    parts.append(fin(ring_axis('r4t_rcov_lip', 'x', yc, 0.0, -1.33, -1.30, 0.505, 0.60, 22), B2, 0.004, 1))
    for nm, ring, xo in (('f', fc, 1), ('r', rc, -1)):
        for ang in (35, 70, 110, 145, 215, 250, 290, 325):
            a = math.radians(ang)
            cy_, cz_ = R4_YC + 0.652 * math.cos(a), 0.652 * math.sin(a)
            g = box('r4t_bg', xo * 1.15, xo * 1.35, -0.075, 0.075, -0.020, 0.020)
            bm = bmesh.new(); bm.from_mesh(g.data)
            for v in bm.verts:
                lx, ly, lz = v.co.x, v.co.z, -v.co.y
                v.co = V(lx, cy_ + ly * math.cos(a) - lz * math.sin(a), cz_ + ly * math.sin(a) + lz * math.cos(a))
            bm.to_mesh(g.data); bm.free()
            boolean(ring, g, 'DIFFERENCE')
    for nm, xc in (('f', 1.225), ('r', -1.225)):
        for k, ang in enumerate((-60, 60)):
            parts.append(fin(r4_ear(f'r4t_{nm}_ear{k}', xc, 0.652, ang), B2, 0.018, 1))
    # front hinge: chunky block hanging below the front ring, arm running back
    fh = prism('r4t_f_hinge', [(1.33, 0.86), (1.33, 0.66), (1.27, 0.585), (1.13, 0.585), (1.08, 0.66),
                              (0.80, 0.70), (0.78, 0.82), (1.10, 0.86)], -0.215, 0.215)
    parts.append(fin(fh, B2, 0.012, 1))
    # rear hinge with visible pin on the side
    rh = prism('r4t_r_hinge', [(-1.33, 0.86), (-1.33, 0.66), (-1.27, 0.585), (-1.13, 0.585), (-1.08, 0.66),
                              (-0.86, 0.70), (-0.84, 0.82), (-1.10, 0.86)], -0.20, 0.20)
    parts.append(fin(rh, B2, 0.012, 1))
    parts.append(fin(cyl('r4t_r_pin', (-1.20, 0.72, 0.0), 'z', 0.028, 0.43, 14), ms['screwBlack'], 0.003, 1))

    # ---- 7. saddle under the body ----------------------------------------------
    sad = prism('r4t_saddle', [(-0.93, 0.66), (0.66, 0.66), (0.66, 0.90), (-0.93, 0.90)], -0.50, 0.50)
    parts.append(fin(sad, B, 0.01, 1))

    # ---- 8. skeletonized mount -------------------------------------------------
    mnt_poly = [
        (-0.86, -0.16), (0.86, -0.16), (0.86, 0.10), (0.80, 0.20),
        (0.80, 0.66), (-0.80, 0.66), (-0.80, 0.20), (-0.86, 0.10),
    ]
    mnt = prism('r4t_mount', mnt_poly, -0.47, 0.47)
    rail_zy = [(-0.42, -0.18), (-0.36, -0.10), (-0.43, -0.02), (-0.41, 0.00),
               ( 0.41,  0.00), ( 0.43, -0.02), ( 0.36, -0.10), ( 0.42, -0.18)]
    boolean(mnt, extrude_x('r4t_rail_cut', rail_zy, -1.00, 1.00), 'DIFFERENCE')
    boolean(mnt, prism('r4t_side_slot', stadium_xy(-0.10, 0.45, 0.30, 0.075), -0.65, 0.65), 'DIFFERENCE')
    # round hole through the front of the riser, rounded-rect hole through the rear
    fh_pts = [(0.0 + 0.150 * math.cos(2 * math.pi * i / 28), 0.40 + 0.185 * math.sin(2 * math.pi * i / 28)) for i in range(28)]
    boolean(mnt, extrude_x('r4t_front_hole', [(z, y) for z, y in fh_pts], 0.40, 1.0), 'DIFFERENCE')
    boolean(mnt, extrude_x('r4t_rear_hole', rrect(-0.13, 0.13, 0.27, 0.53, 0.06), -1.0, -0.40), 'DIFFERENCE')
    boolean(mnt, extrude_x('r4t_tunnel', [(-0.22, 0.12), (0.22, 0.12), (0.22, 0.60), (-0.22, 0.60)], -1.0, 1.0), 'DIFFERENCE')
    parts.append(fin(mnt, B, 0.0))
    # flared foot
    foot = prism('r4t_foot', [(-0.86, -0.16), (0.86, -0.16), (0.80, 0.06), (-0.80, 0.06)], -0.53, 0.53)
    boolean(foot, extrude_x('r4t_rail_cut2', rail_zy, -1.00, 1.00), 'DIFFERENCE')
    parts.append(fin(foot, B, 0.012, 1))
    # oval window through the front leg (front-to-back)
    # clamp bar on the left, bevelled, angled at both ends
    clamp_poly = [(-0.80, -0.14), (0.60, -0.14), (0.72, -0.02), (0.62, 0.12), (0.30, 0.30),
                  (-0.10, 0.34), (-0.55, 0.27), (-0.84, 0.08)]
    parts.append(fin(prism('r4t_clamp', clamp_poly, -0.76, -0.47), B2, 0.018, 1))
    # hex nut with screwdriver slot
    npts = [(-0.22 + 0.215 * math.cos(math.radians(60 * i)), 0.09 + 0.215 * math.sin(math.radians(60 * i))) for i in range(6)]
    nut = prism('r4t_nut', npts, -0.90, -0.755)
    boolean(nut, cyl('r4t_nut_rec', (-0.22, 0.09, -0.90), 'z', 0.135, 0.08, 24), 'DIFFERENCE')
    parts.append(fin(nut, B, 0.012, 1))
    parts.append(fin(cyl('r4t_nut_screw', (-0.22, 0.09, -0.875), 'z', 0.11, 0.03, 24), ms['screwBlack'], 0.003, 1))
    parts.append(fin(box('r4t_nut_slot', -0.22 - 0.09, -0.22 + 0.09, 0.09 - 0.016, 0.09 + 0.016, -0.866, -0.856), ms['hole']))
    save_part('optics_romeo4t.glb', parts)

BUILDERS = {
    'optics_g33': build_g33,
    'optics_g45': build_g45,
    'optics_aems': build_aems_pb33b,
    'optics_romeo4t': build_romeo4t_v2,
}

def aems_stretch_body(parts, y0=0.84, k=1.70 / 1.60):
    """Scale body parts vertically (Blender Z = BMG up) about y0; mount parts untouched."""
    mount = ('aems_mount', 'aems_clamp_l', 'aems_xbolt')
    for o in parts:
        if o.name.startswith(mount):
            continue
        mw = o.matrix_world.copy()
        inv = mw.inverted()
        for v in o.data.vertices:
            w = mw @ v.co
            w.z = y0 + (w.z - y0) * k
            v.co = inv @ w
        o.data.update()


if __name__ == '__main__':
    for name, fn in BUILDERS.items():
        if TARGETS is None or name in TARGETS:
            fn()

