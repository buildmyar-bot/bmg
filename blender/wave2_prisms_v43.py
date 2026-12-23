"""Wave 2 (v43) STAGE 1 FROM-SCRATCH REBUILD — Primary Arms SLx 1x & 3x MicroPrisms (Round 5 Final):
  - optics_slx1x.glb (Primary Arms SLx 1x MicroPrism, SKU 710034, ACSS Cyclops Gen II, black)
    2.48" body length, compact Straight Spacer mount (1.535" optical centerline height).
  - optics_slx3x.glb (Primary Arms SLx 3x MicroPrism, SKU 710036, black)
    2.95" body length, thick wedge Cantilever High Spacer mount (1.64" optical centerline height).

Frame: BMG inch frame (+x muzzle/objective, +y up, +z right/windage).
Origin (0, 0, 0) = Picatinny rail top contact plane under center of the 2-bolt rail clamp.
No brand logos or trademark text on any mesh.
Usage: blender -b --python blender/wave2_prisms_v43.py -- <out_dir> [part_names...]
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
    'amberLens':  ((0.42,  0.14,  0.06 ), 0.20, 0.10),
    'ember':      ((0.55,  0.14,  0.05 ), 0.20, 0.10),
    'solar':      ((0.04,  0.06,  0.14 ), 0.30, 0.15),
    'steel':      ((0.36,  0.37,  0.40 ), 0.88, 0.28),
    'hole':       ((0.010, 0.010, 0.012), 0.10, 0.92),
    'fde':        ((0.46,  0.40,  0.31 ), 0.55, 0.40),
    'polymer':    ((0.050, 0.052, 0.056), 0.03, 0.60),
}

def make_mats():
    ms = {}
    for name, (rgb, met, rough) in OPT_RGB.items():
        cc = 0.8 if name in ('glass', 'lensCoat', 'amberLens', 'ember', 'solar') else 0.0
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

def extrude_x(name, poly_zy, x0, x1):
    bm = bmesh.new()
    lo = [bm.verts.new(V(x0, y, z)) for z, y in poly_zy]
    hi = [bm.verts.new(V(x1, y, z)) for z, y in poly_zy]
    n = len(poly_zy)
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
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

def lathe_x_at(name, prof, y0=0.0, z0=0.0, segs=24):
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

def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)

def scalloped_ring_axis(name, center, axis, r_outer, depth, length, n_flutes=16, bevel_w=0.020, segs_per_flute=4):
    """Cylinder with smooth ROUNDED U-scallops (flat-topped lands, concave U-grooves),
    never pointed star teeth, with chamfered front/rear rims."""
    cx, cy, cz = center
    total = n_flutes * segs_per_flute
    radii = []
    for i in range(total):
        phase = (i % segs_per_flute) / float(segs_per_flute)
        u = abs(phase - 0.5) * 2.0
        if u < 0.50:
            g = 0.5 * (1.0 + math.cos(math.pi * (u / 0.50)))
            r = r_outer - depth * g
        else:
            r = r_outer
        radii.append(r)

    h = length * 0.5
    bw = min(bevel_w, length * 0.22)
    z_levels = [(-h, 1.0 - bw / r_outer), (-h + bw, 1.0), (h - bw, 1.0), (h, 1.0 - bw / r_outer)]

    bm = bmesh.new()
    rings = []
    for zl, sc in z_levels:
        ring = []
        for i in range(total):
            ang = 2.0 * math.pi * i / total
            rr = radii[i] * sc
            px = rr * math.cos(ang)
            py = rr * math.sin(ang)
            if axis == 'z':
                pt = V(cx + px, cy + py, cz + zl)
            elif axis == 'x':
                pt = V(cx + zl, cy + px, cz + py)
            else:
                pt = V(cx + px, cy + zl, cz + py)
            ring.append(bm.verts.new(pt))
        rings.append(ring)

    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(total):
            j = (i + 1) % total
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def convex_lens_x(name, x_center, y0, r, bulge, facing=1, segs=20, rings_n=4):
    bm = bmesh.new()
    v_tip = bm.verts.new(V(x_center + facing * bulge, y0, 0.0))
    rings = []
    for ri in range(1, rings_n + 1):
        t = ri / float(rings_n)
        rr = r * t
        dx = facing * bulge * math.sqrt(max(0.0, 1.0 - t * t))
        ring = []
        for si in range(segs):
            a = 2.0 * math.pi * si / segs
            ring.append(bm.verts.new(V(x_center + dx, y0 + rr * math.cos(a), rr * math.sin(a))))
        rings.append(ring)
    v_back = bm.verts.new(V(x_center - facing * 0.02, y0, 0.0))
    for si in range(segs):
        sj = (si + 1) % segs
        bm.faces.new([v_tip, rings[0][si], rings[0][sj]])
        bm.faces.new([v_back, rings[-1][sj], rings[-1][si]])
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for si in range(segs):
            sj = (si + 1) % segs
            bm.faces.new([r0[si], r1[si], r1[sj], r0[sj]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def save_part(filename, parts):
    p = os.path.join(OUT_DIR, filename)
    export_glb(p, parts)
    print(f'Built {filename} ({sum(tris(o) for o in parts)} tris)')


# ==============================================================================
# SHARED PRIMARY ARMS 2-BOLT PICATINNY RAIL CLAMP
# Centered at x = 0.0, rail top contact plane y = 0.00".
# ==============================================================================
def build_pa_clamp(prefix, ms, length=1.90, bolt_x=0.56, front_deck=0.22, rear_deck=0.22, jaw_bot=-0.24):
    parts = []
    hl = length * 0.5

    body_zy = [
        (-0.54, jaw_bot), (-0.58, jaw_bot + 0.08), (-0.58,  0.17), (-0.48,  0.29),
        (-0.40,  0.29),   (-0.40,  0.18),          ( 0.40,  0.18), ( 0.40,  0.29),
        ( 0.48,  0.29),   ( 0.54,  0.18),          ( 0.54, jaw_bot + 0.08), ( 0.48, jaw_bot),
    ]
    base = extrude_x(f'{prefix}_clamp_body', body_zy, -hl, hl)

    # Real Picatinny rail dovetail cut along bottom: rail top strictly at y = 0.00"
    rail_zy = [
        (-0.425, jaw_bot - 0.04), (-0.425, -0.18), (-0.365, -0.10), (-0.430, -0.02),
        (-0.415,  0.00),          ( 0.415,  0.00), ( 0.430, -0.02), ( 0.365, -0.10),
        ( 0.425, -0.18),          ( 0.425, jaw_bot - 0.04),
    ]
    boolean(base, extrude_x(f'{prefix}_rail_cut', rail_zy, -hl - 0.10, hl + 0.10), 'DIFFERENCE')

    if front_deck > 0:
        boolean(base, box(f'{prefix}_fcut', hl - front_deck, hl + 0.05, 0.18, 0.34, -0.62, 0.62), 'DIFFERENCE')
    if rear_deck > 0:
        boolean(base, box(f'{prefix}_rcut', -hl - 0.05, -hl + rear_deck, 0.18, 0.34, -0.62, 0.62), 'DIFFERENCE')

    waist_l = box(f'{prefix}_waist_l', -bolt_x + 0.27, bolt_x - 0.27, jaw_bot - 0.04, 0.17, -0.66, -0.50)
    boolean(base, waist_l, 'DIFFERENCE')

    parts.append(fin(base, ms['anoBlack2'], 0.016, 1))

    # Left side (-z): 2 chunky chamfered octagonal nut bosses
    for bx in (-bolt_x, bolt_x):
        cx, cy = bx, -0.03
        hw, hh, ch = 0.27, 0.22, 0.085
        oct_pts = [
            (cx - hw + ch, cy - hh), (cx + hw - ch, cy - hh),
            (cx + hw, cy - hh + ch), (cx + hw, cy + hh - ch),
            (cx + hw - ch, cy + hh), (cx - hw + ch, cy + hh),
            (cx - hw, cy + hh - ch), (cx - hw, cy - hh + ch),
        ]
        boss = prism(f'{prefix}_nutboss_{bx:+.2f}', oct_pts, -0.70, -0.50)
        cb = cyl(f'{prefix}_nutcb_{bx:+.2f}', (cx, cy, -0.685), 'z', 0.148, 0.065, 14)
        boolean(boss, cb, 'DIFFERENCE')
        parts.append(fin(boss, ms['anoBlack2'], 0.016, 1))
        parts.append(fin(cyl(f'{prefix}_nutin_{bx:+.2f}', (cx, cy, -0.652), 'z', 0.128, 0.03, 18), ms['knurlBlack'], 0.006, 1))
        parts.append(fin(cyl(f'{prefix}_nutpin_{bx:+.2f}', (cx, cy, -0.664), 'z', 0.065, 0.03, 14), ms['hole']))

    # Right side (+z): beveled clamp bar spanning both bolts
    bar_pts = [
        (-hl + 0.06, jaw_bot + 0.02), (hl - 0.06, jaw_bot + 0.02),
        (hl - 0.03, -0.13),           (hl - 0.03,  0.14),
        (hl - 0.15,  0.24),           (-hl + 0.15, 0.24),
        (-hl + 0.03, 0.14),           (-hl + 0.03, -0.13),
    ]
    bar = prism(f'{prefix}_clampbar', bar_pts, 0.44, 0.65)
    mid_cut = box(f'{prefix}_bar_mid', -bolt_x + 0.25, bolt_x - 0.25, jaw_bot - 0.04, 0.28, 0.56, 0.71)
    boolean(bar, mid_cut, 'DIFFERENCE')
    parts.append(fin(bar, ms['anoBlack2'], 0.016, 1))

    # 2 chunky socket-head Torx bolts on right side (+z)
    for bx in (-bolt_x, bolt_x):
        cx, cy = bx, -0.03
        hd = cyl(f'{prefix}_torx_{bx:+.2f}', (cx, cy, 0.69), 'z', 0.18, 0.19, 16)
        sock = cyl(f'{prefix}_sock_{bx:+.2f}', (cx, cy, 0.765), 'z', 0.098, 0.075, 12)
        boolean(hd, sock, 'DIFFERENCE')
        parts.append(fin(hd, ms['knurlBlack'], 0.015, 1))
        parts.append(fin(cyl(f'{prefix}_sockdark_{bx:+.2f}', (cx, cy, 0.732), 'z', 0.090, 0.02, 12), ms['hole']))

    return parts


# ==============================================================================
# SHARED FLUSH CROSS-SLOTTED TURRET
# ==============================================================================
def build_flush_turret(prefix, ms, center, axis, r_outer=0.265):
    parts = []
    cx, cy, cz = center
    r_dial = r_outer * 0.85
    if axis == 'y':
        parts.append(fin(cyl(f'{prefix}_bez', (cx, cy, cz), 'y', r_outer, 0.032, 16), ms['hole']))
        disc = cyl(f'{prefix}_disc', (cx, cy + 0.008, cz), 'y', r_dial, 0.034, 16)
        s1 = box(f'{prefix}_s1', cx - r_dial * 0.74, cx + r_dial * 0.74, cy + 0.006, cy + 0.042, cz - 0.026, cz + 0.026)
        s2 = box(f'{prefix}_s2', cx - 0.026, cx + 0.026, cy + 0.006, cy + 0.042, cz - r_dial * 0.54, cz + r_dial * 0.54)
        boolean(disc, s1, 'DIFFERENCE')
        boolean(disc, s2, 'DIFFERENCE')
        parts.append(fin(disc, ms['anoBlack2'], 0.005, 1))
    elif axis == 'z':
        parts.append(fin(cyl(f'{prefix}_bez', (cx, cy, cz), 'z', r_outer, 0.032, 16), ms['hole']))
        disc = cyl(f'{prefix}_disc', (cx, cy, cz + 0.008), 'z', r_dial, 0.034, 16)
        s1 = box(f'{prefix}_s1', cx - r_dial * 0.74, cx + r_dial * 0.74, cy - 0.026, cy + 0.026, cz + 0.006, cz + 0.042)
        s2 = box(f'{prefix}_s2', cx - 0.026, cx + 0.026, cy - r_dial * 0.54, cy + r_dial * 0.54, cz + 0.006, cz + 0.042)
        boolean(disc, s1, 'DIFFERENCE')
        boolean(disc, s2, 'DIFFERENCE')
        parts.append(fin(disc, ms['anoBlack2'], 0.005, 1))
    return parts


# ==============================================================================
# SHARED ILLUMINATION DIAL & BATTERY CAP (LEFT SIDE, -Z)
# ==============================================================================
def build_illum_dial(prefix, ms, cx, cy, z_boss_start, r_dial=0.495):
    parts = []
    parts.append(fin(cyl(f'{prefix}_neck', (cx, cy, z_boss_start - 0.06), 'z', r_dial * 0.89, 0.16, 16), ms['anoBlack'], 0.015, 1))
    parts.append(fin(cyl(f'{prefix}_col', (cx, cy, z_boss_start - 0.135), 'z', r_dial * 0.95, 0.07, 16), ms['anoBlack2'], 0.008, 1))
    ring1 = scalloped_ring_axis(f'{prefix}_ring1', (cx, cy, z_boss_start - 0.245), 'z',
                                r_outer=r_dial * 0.98, depth=0.044, length=0.16, n_flutes=16, bevel_w=0.018, segs_per_flute=4)
    parts.append(fin(ring1, ms['knurlBlack']))
    parts.append(fin(cyl(f'{prefix}_gap', (cx, cy, z_boss_start - 0.34), 'z', r_dial * 0.89, 0.036, 14), ms['hole']))
    cap_z = z_boss_start - 0.455
    cap = scalloped_ring_axis(f'{prefix}_cap', (cx, cy, cap_z), 'z',
                              r_outer=r_dial, depth=0.048, length=0.20, n_flutes=16, bevel_w=0.024, segs_per_flute=4)
    face_cut = cyl(f'{prefix}_fcut', (cx, cy, cap_z - 0.100), 'z', r_dial * 0.78, 0.028, 16)
    boolean(cap, face_cut, 'DIFFERENCE')
    slot_len = r_dial * 0.96
    slot = box(f'{prefix}_cslot', -slot_len * 0.5, slot_len * 0.5, -0.034, 0.034, -0.045, 0.045)
    bm = bmesh.new(); bm.from_mesh(slot.data)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(68), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=V(cx, cy, cap_z - 0.096))
    bm.to_mesh(slot.data); bm.free()
    boolean(cap, slot, 'DIFFERENCE')
    parts.append(fin(cap, ms['anoBlack2']))

    px, py = cx - r_dial * 0.46, cy - r_dial * 0.96
    parts.append(fin(cyl(f'{prefix}_port', (px, py, z_boss_start + 0.04), 'z', 0.165, 0.18, 18), ms['anoBlack'], 0.016, 1))
    parts.append(fin(cyl(f'{prefix}_portin', (px, py, z_boss_start - 0.05), 'z', 0.105, 0.03, 14), ms['hole']))
    return parts


# ==============================================================================
# SHARED OBJECTIVE HOOD, DEEP ANTI-GLARE BAFFLES & RECESSED CONVEX LENS (+X FRONT)
# ==============================================================================
def build_objective_end(prefix, ms, x_front, y0, r_outer, r_lens):
    parts = []
    prof = [
        (x_front - 0.40, r_lens * 0.95),
        (x_front - 0.40, r_outer * 0.72),
        (x_front - 0.30, r_outer * 0.72),
        (x_front - 0.30, r_outer * 0.79),
        (x_front - 0.20, r_outer * 0.79),
        (x_front - 0.20, r_outer * 0.85),
        (x_front - 0.10, r_outer * 0.85),
        (x_front - 0.10, r_outer * 0.91),
        (x_front,        r_outer * 0.91),
        (x_front,        r_outer * 0.98),
        (x_front - 0.025, r_outer),
        (x_front - 0.42, r_outer),
    ]
    parts.append(fin(lathe_x_at(f'{prefix}_obj_hood', prof, y0=y0, segs=24), ms['anoBlack']))
    parts.append(fin(cyl(f'{prefix}_obj_dark', (x_front - 0.42, y0, 0.0), 'x', r_lens + 0.04, 0.04, 18), ms['hole']))
    parts.append(fin(convex_lens_x(f'{prefix}_obj_lens', x_front - 0.36, y0, r_lens, 0.10, facing=1, segs=20), ms['lensCoat']))
    return parts


# ==============================================================================
# SHARED EYEPIECE COLLAR, SCALLOPED DIOPTER RING & DEEP OCULAR HOOD (-X REAR)
# ==============================================================================
def build_eyepiece_end(prefix, ms, x_rear, y0, r_collar, r_diopter, r_hood,
                       collar_len=0.16, diopter_len=0.22, hood_len=0.18, n_flutes=18):
    parts = []
    x_c1 = x_rear + hood_len + diopter_len + collar_len
    x_c0 = x_rear + hood_len + diopter_len
    c_prof = [
        (x_c0, r_diopter * 0.82),
        (x_c0, r_collar * 0.95),
        (x_c0 + 0.03, r_collar),
        (x_c1, r_collar),
        (x_c1, r_diopter * 0.82),
    ]
    parts.append(fin(lathe_x_at(f'{prefix}_eye_col', c_prof, y0=y0, segs=24), ms['anoBlack']))

    x_d_mid = x_rear + hood_len + diopter_len * 0.5
    diop = scalloped_ring_axis(f'{prefix}_diop', (x_d_mid, y0, 0.0), 'x',
                               r_outer=r_diopter, depth=0.028, length=diopter_len,
                               n_flutes=n_flutes, bevel_w=0.016, segs_per_flute=4)
    parts.append(fin(diop, ms['serrBlack']))

    x_h1 = x_rear + hood_len
    h_prof = [
        (x_h1, r_hood * 0.78),
        (x_rear + 0.015, r_hood * 0.90),
        (x_rear, r_hood * 0.94),
        (x_rear, r_hood * 0.985),
        (x_rear + 0.015, r_hood),
        (x_h1, r_hood),
    ]
    parts.append(fin(lathe_x_at(f'{prefix}_eye_hood', h_prof, y0=y0, segs=24), ms['anoBlack']))
    parts.append(fin(cyl(f'{prefix}_eye_dark', (x_h1 + 0.04, y0, 0.0), 'x', r_hood * 0.80, 0.04, 18), ms['hole']))
    parts.append(fin(convex_lens_x(f'{prefix}_eye_lens', x_rear + hood_len * 0.92, y0, r_hood * 0.78, 0.09, facing=-1, segs=20), ms['lensCoat']))
    return parts


# ==============================================================================
# SCULPTED CROSS-SECTION FOR LOFTED PRISM HOUSING
# ==============================================================================
def prism_housing_section(r_base, y0, top_bump, top_flat_w, right_bump, left_bump, bot_flat_y, bot_half_w,
                          boxy=0.0, n_pts=28):
    sec = []
    for i in range(n_pts):
        ang = 2.0 * math.pi * i / n_pts
        ca = math.cos(ang)
        sa = math.sin(ang)
        r = r_base

        if boxy > 0.0:
            r *= (1.0 + boxy * (0.04 * math.cos(4.0 * ang)))

        if top_bump > 0.0 and ca > 0.0:
            w = smoothstep((ca - 0.30) / 0.68)
            r += top_bump * w

        if right_bump > 0.0 and sa > 0.0:
            w = smoothstep((sa - 0.38) / 0.62)
            r += right_bump * w

        if left_bump > 0.0 and sa < 0.0:
            w = smoothstep((-sa - 0.38) / 0.62)
            r += left_bump * w

        z = r * sa
        y = y0 + r * ca

        if top_bump > 0.04:
            y_cap = y0 + r_base + top_bump * 0.84
            if y > y_cap:
                y = y_cap
                if abs(z) > top_flat_w:
                    z = math.copysign(top_flat_w + (abs(z) - top_flat_w) * 0.5, z)

        if bot_flat_y is not None and ca < -0.42:
            bw = smoothstep((-ca - 0.42) / 0.45)
            y = y * (1.0 - bw) + bot_flat_y * bw
            z = max(-bot_half_w, min(bot_half_w, z)) * bw + z * (1.0 - bw)

        sec.append((z, y))
    return sec


# ==============================================================================
# 1. PRIMARY ARMS SLx 1x MICROPRISM (SKU 710034, ACSS Cyclops Gen II, Black)
# Published L = 2.48", compact Straight Spacer mount (1.535" optical centerline)
# Round 4 refinement: sleeker body radius (0.648") & top dome (+0.835" rel) to match
# real aspect ratio, Straight Spacer seated at rear of 2.04" clamp with exposed front deck.
# ==============================================================================
def build_slx1x(ms):
    parts = []
    y0 = 1.535
    x_shift = -0.32
    x_rear = -1.24 + x_shift   # -1.56
    x_front = 1.24 + x_shift   # +0.92 (L = 2.48" exact!)
    x_turret = -0.18 + x_shift # -0.50

    stations = []
    xs = [
        -0.76 + x_shift, -0.66 + x_shift, -0.56 + x_shift, -0.44 + x_shift,
        -0.30 + x_shift, -0.18 + x_shift, -0.06 + x_shift,  0.08 + x_shift,
         0.22 + x_shift,  0.38 + x_shift,  0.54 + x_shift,  0.70 + x_shift,
         0.86 + x_shift,
    ]
    for x in xs:
        xr = x - x_shift
        if xr < -0.52:
            t = smoothstep((xr - (-0.76)) / 0.24)
            r_b = 0.595 + 0.055 * t
        elif xr > 0.35:
            t = smoothstep((xr - 0.35) / 0.51)
            r_b = 0.650 - 0.045 * t
        else:
            r_b = 0.650

        dt = abs(x - x_turret)
        top_b = 0.225 * smoothstep(1.0 - max(0.0, (dt - 0.24) / 0.28)) if dt < 0.52 else 0.0
        right_b = 0.145 * smoothstep(1.0 - max(0.0, (dt - 0.18) / 0.26)) if dt < 0.44 else 0.0
        left_b = 0.125 * smoothstep(1.0 - max(0.0, (dt - 0.18) / 0.26)) if dt < 0.44 else 0.0

        if -0.66 <= xr <= 0.86:
            bot_y = y0 - 0.68
            bot_hw = 0.42
        else:
            bot_y = None
            bot_hw = 0.42

        stations.append((x, prism_housing_section(r_b, y0, top_b, 0.33, right_b, left_b, bot_y, bot_hw, boxy=0.25, n_pts=28)))

    housing = loft_x('slx1x_body', stations, cap_start=True, cap_end=False)
    parts.append(fin(housing, ms['anoBlack']))

    # Top flat elevation turret boss rim + flush cross-slotted turret
    y_top_flat = y0 + 0.650 + 0.225 * 0.84
    parts.append(fin(cyl('slx1x_et_boss', (x_turret, y_top_flat - 0.015, 0.0), 'y', 0.33, 0.05, 18), ms['anoBlack'], 0.014, 1))
    parts.extend(build_flush_turret('slx1x_et', ms, (x_turret, y_top_flat + 0.008, 0.0), 'y', r_outer=0.265))

    # Right windage turret boss rim + flush cross-slotted turret (+z)
    z_right_face = 0.650 + 0.145
    parts.append(fin(cyl('slx1x_wt_boss', (x_turret, y0, z_right_face - 0.03), 'z', 0.33, 0.095, 18), ms['anoBlack'], 0.016, 1))
    parts.extend(build_flush_turret('slx1x_wt', ms, (x_turret, y0, z_right_face + 0.014), 'z', r_outer=0.265))

    # Left illumination dial & battery cap (-z)
    parts.extend(build_illum_dial('slx1x_dial', ms, x_turret + 0.04, y0 - 0.02, z_boss_start=-0.69, r_dial=0.475))

    # Objective hooded bezel + deep baffles + recessed convex coated lens (+x front)
    parts.extend(build_objective_end('slx1x', ms, x_front=x_front, y0=y0, r_outer=0.605, r_lens=0.39))

    # Eyepiece stepped collar + scalloped diopter + protruding hood (-x rear)
    parts.extend(build_eyepiece_end('slx1x', ms, x_rear=x_rear, y0=y0,
                                    r_collar=0.595, r_diopter=0.555, r_hood=0.505,
                                    collar_len=0.14, diopter_len=0.18, hood_len=0.16, n_flutes=18))

    # Integral optic base lug (slightly deeper so Straight Spacer visible band matches PA gallery!)
    lug_poly = [
        (-0.96, 0.65), (0.38, 0.65), (0.54, 0.74), (0.54, 0.94),
        (-0.96, 0.94),
    ]
    parts.append(fin(prism('slx1x_lug', lug_poly, -0.43, 0.43), ms['anoBlack'], 0.015, 1))

    # Compact Straight Spacer block seated at REAR of 2.04" clamp (x = -0.96 .. +0.34)
    spacer_poly = [
        (-0.96, 0.18), (0.34, 0.18), (0.34, 0.635), (-0.96, 0.635),
    ]
    parts.append(fin(prism('slx1x_spacer', spacer_poly, -0.40, 0.40), ms['anoBlack2'], 0.018, 1))

    # Shared 2-bolt Picatinny rail clamp centered at x = 0.0 (length 2.04", exposed front deck)
    parts.extend(build_pa_clamp('slx1x', ms, length=2.04, bolt_x=0.57, front_deck=0.64, rear_deck=0.06, jaw_bot=-0.23))

    save_part('optics_slx1x.glb', parts)


# ==============================================================================
# 2. PRIMARY ARMS SLx 3x MICROPRISM (SKU 710036, Black)
# Published L = 2.95", Cantilever High Spacer mount -> optical centerline y = 1.64"
# ==============================================================================
def build_slx3x(ms):
    parts = []
    y0 = 1.64
    x_front = -0.74
    x_rear = x_front - 2.95  # -3.69
    x_turret = -1.56

    stations = []
    xs = [
        -3.06, -2.96, -2.82, -2.62, -2.42, -2.22, -2.06, -1.94,
        -1.80, -1.66, -1.52, -1.38, -1.24, -1.12, -1.04,
    ]
    for x in xs:
        if x < -2.92:
            t = smoothstep((x - (-3.06)) / 0.14)
            r_b = 0.675 + 0.065 * t
        else:
            r_b = 0.740

        dt = abs(x - x_turret)
        top_b = 0.258 * smoothstep(1.0 - max(0.0, (dt - 0.36) / 0.20)) if dt < 0.56 else 0.0
        right_b = 0.14 * smoothstep(1.0 - max(0.0, (dt - 0.20) / 0.28)) if dt < 0.48 else 0.0
        left_b = 0.12 * smoothstep(1.0 - max(0.0, (dt - 0.20) / 0.28)) if dt < 0.48 else 0.0

        if -2.62 <= x <= -1.04:
            bot_y = y0 - 0.81
            bot_hw = 0.45
        else:
            bot_y = None
            bot_hw = 0.45

        stations.append((x, prism_housing_section(r_b, y0, top_b, 0.36, right_b, left_b, bot_y, bot_hw, boxy=0.55, n_pts=28)))

    housing = loft_x('slx3x_body', stations, cap_start=True, cap_end=False)
    parts.append(fin(housing, ms['anoBlack']))

    y_top_flat = y0 + 0.740 + 0.258 * 0.84
    parts.append(fin(cyl('slx3x_et_boss', (x_turret, y_top_flat - 0.015, 0.0), 'y', 0.34, 0.05, 18), ms['anoBlack'], 0.014, 1))
    parts.extend(build_flush_turret('slx3x_et', ms, (x_turret, y_top_flat + 0.008, 0.0), 'y', r_outer=0.275))

    z_right_face = 0.740 + 0.14
    parts.append(fin(cyl('slx3x_wt_boss', (x_turret, y0, z_right_face - 0.03), 'z', 0.34, 0.095, 18), ms['anoBlack'], 0.016, 1))
    parts.extend(build_flush_turret('slx3x_wt', ms, (x_turret, y0, z_right_face + 0.014), 'z', r_outer=0.275))

    parts.extend(build_illum_dial('slx3x_dial', ms, x_turret + 0.08, y0 - 0.04, z_boss_start=-0.75, r_dial=0.515))

    parts.extend(build_objective_end('slx3x', ms, x_front=x_front, y0=y0, r_outer=0.710, r_lens=0.435))

    parts.extend(build_eyepiece_end('slx3x', ms, x_rear=x_rear, y0=y0,
                                    r_collar=0.675, r_diopter=0.600, r_hood=0.530,
                                    collar_len=0.23, diopter_len=0.25, hood_len=0.15, n_flutes=18))

    lug_poly = [
        (-2.58, 0.74), (-0.70, 0.74), (-0.60, 0.84), (-0.74, 0.98),
        (-2.52, 0.98),
    ]
    parts.append(fin(prism('slx3x_lug', lug_poly, -0.43, 0.43), ms['anoBlack'], 0.015, 1))

    # Thick wedge-shaped cantilever spacer (refined from K3 overlay)
    cant_poly = [
        (-2.50, 0.46),
        (-1.02, 0.34),
        (-1.02, 0.18),
        ( 0.70, 0.18),
        ( 0.70, 0.34),
        (-0.62, 0.735),
        (-2.50, 0.735),
    ]
    cant = prism('slx3x_cant', cant_poly, -0.40, 0.40)

    pock_poly = [
        (-0.52, 0.72), (0.54, 0.37), (0.54, 0.24), (-0.52, 0.53),
    ]
    pock = prism('slx3x_cant_pock', pock_poly, -0.23, 0.23)
    boolean(cant, pock, 'DIFFERENCE')
    parts.append(fin(cant, ms['anoBlack2'], 0.016, 1))

    parts.append(fin(cyl('slx3x_cant_bolt', (0.20, 0.33, 0.0), 'y', 0.105, 0.04, 14), ms['hole']))

    # Shared 2-bolt Picatinny rail clamp centered at x = 0.0 (length 1.94")
    parts.extend(build_pa_clamp('slx3x', ms, length=1.94, bolt_x=0.57, front_deck=0.22, rear_deck=0.06, jaw_bot=-0.24))

    save_part('optics_slx3x.glb', parts)


def main():
    builders = {
        'optics_slx1x': build_slx1x,
        'optics_slx3x': build_slx3x,
    }
    for name, fn in builders.items():
        if TARGETS is not None and name not in TARGETS:
            continue
        reset()
        ms = make_mats()
        fn(ms)

main()
