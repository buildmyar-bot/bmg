"""Wave 1 (v42) SCRAP & REBUILD FROM SCRATCH (Pass 2 polish) — 5 rejected models:
  1. optics_exps.glb      (EOTech EXPS3-0 / EXPS2-0 — 3.80" L, 1.69" optic center)
  2. optics_t2.glb        (Aimpoint Micro T-2 w/ 39mm LRP QD mount — 3.05" L, 1.535" center)
  3. optics_acog_ta31.glb (Trijicon ACOG TA31F 4x32 w/ TA51 mount — 5.80" L, 1.535" center)
  4. optics_romeo5.glb    (Sig Sauer ROMEO5 SOR52001 w/ M1913 riser — 2.47" L, 1.41" center)
  5. grips_b5_p23.glb     (B5 Systems Type 23 P-Grip — 13 deg vertical, organic loft + bevel)

Direct silhouette tracing from real studio reference photos + BMG's native PBR material names.
No brand logos or trademark text on any mesh.
Usage: blender -b --python blender/wave1_rebuild_5_v42.py -- <out_dir>
"""
import sys, os, math, bpy, bmesh
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *
from bmg import _obj

OUT_DIR = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT_DIR, exist_ok=True)

OPT_RGB = {
    'anoBlack':  ((0.048, 0.050, 0.055), 0.72, 0.38),
    'anoBlack2': ((0.078, 0.081, 0.088), 0.65, 0.44),
    'knurlBlack':((0.038, 0.040, 0.045), 0.75, 0.50),
    'serrBlack': ((0.042, 0.044, 0.049), 0.72, 0.46),
    'rubber':    ((0.030, 0.031, 0.035), 0.04, 0.84),
    'glass':     ((0.14,  0.24,  0.26 ), 0.15, 0.06),
    'lensCoat':  ((0.10,  0.34,  0.28 ), 0.25, 0.08),
    'amberLens': ((0.82,  0.34,  0.05 ), 0.20, 0.10),
    'ember':     ((0.78,  0.16,  0.04 ), 0.20, 0.10),
    'steel':     ((0.36,  0.37,  0.40 ), 0.88, 0.28),
    'hole':      ((0.010, 0.010, 0.012), 0.10, 0.92),
    'fde':       ((0.46,  0.40,  0.31 ), 0.55, 0.40),
    'polymer':   ((0.050, 0.052, 0.056), 0.03, 0.60),
    'gripTex':   ((0.028, 0.030, 0.033), 0.02, 0.92),
}

def make_mats():
    ms = {}
    for name, (rgb, met, rough) in OPT_RGB.items():
        cc = 0.8 if name in ('glass', 'lensCoat', 'amberLens', 'ember') else 0.0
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

def lathe_x_at(name, prof, y0=0.0, z0=0.0, segs=48):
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

def loft_x(name, stations):
    bm = bmesh.new(); rings = []
    for x, sec in stations:
        rings.append([bm.verts.new(V(x, y, z)) for z, y in sec])
    m = len(rings[0])
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def chamfer_oct_sec(hw, hh, ch, yc=0.0):
    return [
        (hw - ch, yc + hh), (hw, yc + hh - ch),
        (hw, yc - hh + ch), (hw - ch, yc - hh),
        (-hw + ch, yc - hh), (-hw, yc - hh + ch),
        (-hw, yc + hh - ch), (-hw + ch, yc + hh),
    ]

def vprism(name, poly, y0, y1):
    bm = bmesh.new()
    a = [bm.verts.new(V(x, y0, z)) for x, z in poly]
    b = [bm.verts.new(V(x, y1, z)) for x, z in poly]
    n = len(poly)
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[j], a[i], b[i], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def finish_part(ob, mat, bev=0.0, segs=2, ang=35):
    clean(ob)
    if bev > 0:
        bevel(ob, bev, segs, ang)
    finish_normals(ob)
    set_mat(ob, mat)
    return ob

def add_picatinny_jaws(parts, ms, x0, x1, y_top=0.05, y_bot=-0.20, z_in=0.44, z_out=0.61, lug_xs=(0.0,)):
    for sg in (-1, 1):
        z0 = z_in if sg > 0 else -z_out
        z1 = z_out if sg > 0 else -z_in
        j = box(f'jaw_{sg}', x0, x1, y_bot, y_top, z0, z1)
        parts.append(finish_part(j, ms['anoBlack'], 0.025, 2))
    for i, lx in enumerate(lug_xs):
        lug = box(f'lug_{i}', lx - 0.09, lx + 0.09, -0.095, 0.02, -0.36, 0.36)
        parts.append(finish_part(lug, ms['anoBlack'], 0.01, 1))


# ==============================================================================
# 1. EOTech EXPS3-0 / EXPS2-0 (3.80" L x 2.30" W x 2.90" H, optic center 1.69")
# ==============================================================================
def exps_ring(name, cx, cy, profile, segs=48, teeth=0, amp=0.0, modulated=()):
    """Closed lathe around the side axis; optional serration on selected profile rings."""
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ring = []
        for j, (r, z) in enumerate(profile):
            rr = r
            if j in modulated and teeth:
                rr -= amp * (0.5 - 0.5 * math.cos(teeth * a))
            ring.append(bm.verts.new(V(cx + rr * math.cos(a), cy + rr * math.sin(a), z)))
        rings.append(ring)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for j in range(len(profile)):
            k = (j + 1) % len(profile)
            bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def exps_join(name, obs, mat):
    for o in obs:
        clean(o)
    ob = join(obs)
    ob.name = name
    finish_normals(ob)
    set_mat(ob, mat)
    return ob

def build_exps():
    reset()
    ms = make_mats()
    ms['dialMark'] = material('dialMark', (0.8, 0.8, 0.77), 0, 0.7)
    ms['expsDial'] = material('expsDial', (0.12, 0.125, 0.13), 0.45, 0.40)
    ms['expsDialCenter'] = material('expsDialCenter', (0.22, 0.225, 0.23), 0.55, 0.36)
    parts = []

    # v44b: hood proportions from Chad's side photo (EXPS aligned by length and base bottom, ~87 px/in).
    # Hood top 2.48 in, rear shoulder and front slope follow the photo; the window stays 1.30..2.15 (center 1.725).
    HOOD_TOP = float(os.environ.get('HOOD_TOP', '2.48'))
    hood_poly = rounded_poly([
        (-1.58, 0.31),   # bottom rear corner (tighter to QD base)
        (-0.56, 0.31),   # lower base step start
        (-0.40, 0.23),   # front skirt drops below the larger front dial, as in the photo
        ( 0.88, 0.20),   # front bottom of hood skirt
        ( 0.88, 1.50),   # front vertical skirt
        ( 0.62, 1.50),   # front shoulder
        ( 0.47, 2.02),   # front hood pillar
        ( 0.43, HOOD_TOP),   # front top roof corner
        (-1.19, HOOD_TOP),   # rear top roof corner
        (-1.25, 1.66),   # rear shoulder top
        (-1.40, 1.46),   # rear shoulder
        (-1.58, 1.22),   # rear upper wall
    ], [0.06, 0.08, 0.08, 0.11, 0.10, 0.14, 0.06, 0.05, 0.05, 0.16, 0.14, 0.10], 6)
    W_HOOD = 1.04
    DIALS = [(-0.75, 1.01), (0.42, 0.74)]   # DOWN, RIGHT dial centers from Chad's photo
    BX, BY = 1.50, 0.73                      # battery cap center from Chad's photo
    hood = prism('exps_hood', hood_poly, -W_HOOD, W_HOOD)
    triangulate(hood)
    hood_sec = rounded_poly([
        (-W_HOOD, 0.20), (W_HOOD, 0.20), (W_HOOD, HOOD_TOP), (-W_HOOD, HOOD_TOP)
    ], [0.04, 0.04, 0.30, 0.30], 8)
    boolean(hood, xprism('hood_arch', hood_sec, -1.8, 1.2), 'INTERSECT')

    win_sec = rounded_poly([
        (-0.78, 1.20), (0.78, 1.20), (0.78, 2.165), (-0.78, 2.165)
    ], [0.10, 0.10, 0.16, 0.16], 6)
    boolean(hood, xprism('hood_win', win_sec, -1.9, 1.3), 'DIFFERENCE')

    for idx, (cx, cy) in enumerate(DIALS):
        well = cyl(f'rwell_{idx}', (cx, cy, W_HOOD - 0.01), 'z', 0.405, 0.14, 48)
        boolean(hood, well, 'DIFFERENCE')

    l_pkt = box('l_pkt', -1.42, -0.44, 0.64, 1.04, -W_HOOD - 0.06, -W_HOOD + 0.07)
    boolean(hood, l_pkt, 'DIFFERENCE')

    clean(hood); triangulate(hood)
    bevel(hood, 0.032, 2, 35)
    finish_normals(hood); set_mat(hood, ms['anoBlack'])
    parts.append(hood)

    inner = box('exps_inner', -1.16, 0.44, 1.06, 2.19, -0.74, 0.74)
    inner_win = xprism('inner_win', rounded_poly([
        (-0.56, 1.30), (0.56, 1.30), (0.56, 2.15), (-0.56, 2.15)
    ], 0.10, 5), -1.30, 0.60)
    boolean(inner, inner_win, 'DIFFERENCE')
    parts.append(finish_part(inner, ms['anoBlack2'], 0.025, 2))

    parts.append(finish_part(box('exps_fglass', 0.30, 0.33, 1.300, 2.150, -0.56, 0.56), ms['lensCoat']))
    parts.append(finish_part(box('exps_rglass', -1.04, -1.01, 1.300, 2.150, -0.56, 0.56), ms['glass']))

    # Battery deck top from the side photo: approx 1.32 in at the rear, 1.25 in toward the front.
    deck_poly = rounded_poly([
        (0.55, 0.76), (1.76, 0.76), (1.88, 1.12), (1.74, 1.25), (0.68, 1.32), (0.55, 1.24)
    ], [0.06, 0.12, 0.10, 0.10, 0.06, 0.05], 5)
    deck = prism('exps_deck', deck_poly, -0.76, 0.76)
    parts.append(finish_part(deck, ms['anoBlack'], 0.035, 2))

    batt = cyl('exps_batt', (BX, BY, 0.0), 'z', 0.48, 1.74, 40)
    parts.append(finish_part(batt, ms['anoBlack'], 0.04, 2))
    lcap = cyl('exps_lcap', (BX, BY, -0.90), 'z', 0.45, 0.12, 36)
    parts.append(finish_part(lcap, ms['anoBlack2'], 0.05, 3))
    rcap = cyl('exps_rcap', (BX, BY, 0.91), 'z', 0.455, 0.12, 40)
    parts.append(finish_part(rcap, ms['knurlBlack'], 0.025, 2))
    rface = cyl('exps_rface', (BX, BY, 0.97), 'z', 0.39, 0.03, 36)
    parts.append(finish_part(rface, ms['anoBlack2'], 0.01, 1))
    # Short radial grip teeth around the battery cap, visible from the side.
    teeth = []
    for i in range(32):
        a = 2 * math.pi * i / 32
        poly = []
        for r, da in [(0.388, -0.027), (0.442, -0.018), (0.442, 0.018), (0.388, 0.027)]:
            poly.append((BX + r * math.cos(a + da), BY + r * math.sin(a + da)))
        teeth.append(prism(f'cap_tooth_{i}', poly, 0.982, 0.990))
    parts.append(exps_join('exps_cap_knurl', teeth, ms['hole']))
    rslot = box('exps_rslot', BX - 0.035, BX + 0.035, BY - 0.34, BY + 0.34, 0.975, 0.995)
    parts.append(finish_part(rslot, ms['hole']))

    # Clean arched steel tether cable terminating cleanly into the front hood wall
    tpts = [(BX - 0.08, BY + 0.40), (BX - 0.20, BY + 0.64), (1.10, 1.80), (0.84, 1.76), (0.64, 1.60)]
    for i in range(len(tpts) - 1):
        p0, p1 = tpts[i], tpts[i + 1]
        mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        seg = cyl(f'tether_{i}', (mx, my, 0.94), (dx / L, dy / L, 0.0), 0.018, L + 0.02, 10)
        parts.append(finish_part(seg, ms['steel']))

    # Approximate photo measurements: 0.81 in recess, 0.75 in dial, 0.36 in raised center,
    # and a 0.91 in ring of tick dots. Centers remain unchanged.
    bm_dots = bmesh.new()
    for idx, (cx, cy) in enumerate(DIALS):
        W = W_HOOD
        back = cyl(f'rdial_back_{idx}', (cx, cy, W - 0.073), 'z', 0.404, 0.012, 32)
        parts.append(finish_part(back, ms['hole']))

        bm = bmesh.new()
        rings = []
        n = 80
        profile = [
            (0.375, -0.070, True),
            (0.375, -0.022, True),
            (0.360, -0.012, True),
            (0.310, -0.012, False),
            (0.298, -0.030, False),
        ]
        for r, z, serr in profile:
            ring = []
            for i in range(n):
                a = 2 * math.pi * i / n
                rr = r - (0.034 * (0.5 + 0.5 * math.cos(20 * a)) ** 2 if serr else 0)
                ring.append(bm.verts.new(V(cx + rr * math.cos(a), cy + rr * math.sin(a), W + z)))
            rings.append(ring)
        for j in range(len(rings) - 1):
            for i in range(n):
                k = (i + 1) % n
                bm.faces.new([rings[j][i], rings[j][k], rings[j+1][k], rings[j+1][i]])
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        parts.append(finish_part(_obj(f'rdial_{idx}', bm), ms['expsDial']))

        notch = exps_ring(f'rdial_notch_{idx}', cx, cy,
            [(0.172, W - 0.032), (0.172, W - 0.016), (0.218, W - 0.016), (0.218, W - 0.032)],
            segs=36, teeth=12, amp=0.030, modulated=(1, 2))
        parts.append(finish_part(notch, ms['hole']))

        angle = math.radians(12 if idx == 0 else 43)
        ca, sa = math.cos(angle), math.sin(angle)
        center = cyl(f'rcenter_{idx}', (cx, cy, W - 0.016), 'z', 0.180, 0.028, 28)
        parts.append(finish_part(center, ms['expsDialCenter'], 0.007, 1))
        sw, sl = 0.030, 0.180
        poly = [(cx + x*ca-y*sa, cy + x*sa+y*ca) for x,y in
                [(-sl,-sw),(sl,-sw),(sl,sw),(-sl,sw)]]
        parts.append(finish_part(prism(f'rslot_{idx}', poly, W - 0.003, W + 0.000), ms['hole']))

        for i in range(24):
            a = 2 * math.pi * (i + 0.5) / 24
            x, y = cx + (0.435 if idx == 1 and math.cos(a) > 0 else 0.452) * math.cos(a), cy + 0.452 * math.sin(a)
            ring_dots = [bm_dots.verts.new(V(x + 0.014 * math.cos(2*math.pi*k/6),
                         y + 0.014 * math.sin(2*math.pi*k/6), W + 0.003)) for k in range(6)]
            bm_dots.faces.new(ring_dots)
    bm_dots.normal_update()
    for f in bm_dots.faces:
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    dot_ob = _obj('rdial_dots', bm_dots)
    set_mat(dot_ob, ms['dialMark'])
    parts.append(dot_ob)
    parts.append(finish_part(cyl('rtorx', (-1.38, 0.32, W_HOOD), 'z', 0.09, 0.04, 16), ms['steel'], 0.01, 1))

    nv_ring = cyl('nv_ring', (-1.18, 1.48, -W_HOOD - 0.01), 'z', 0.18, 0.06, 24)
    parts.append(finish_part(nv_ring, ms['anoBlack2'], 0.015, 1))
    nv_btn = cyl('nv_btn', (-1.18, 1.48, -W_HOOD - 0.04), 'z', 0.125, 0.05, 24)
    parts.append(finish_part(nv_btn, ms['rubber'], 0.02, 2))
    for i, bx in enumerate((-1.18, -0.68)):
        btn = box(f'lbtn_{i}', bx - 0.17, bx + 0.17, 0.70, 0.98, -W_HOOD - 0.03, -W_HOOD + 0.04)
        parts.append(finish_part(btn, ms['rubber'], 0.03, 2))
    for i, sx in enumerate((0.54, -0.26)):
        parts.append(finish_part(cyl(f'ltorx_{i}', (sx, 0.72, -W_HOOD), 'z', 0.085, 0.04, 16), ms['steel'], 0.01, 1))

    base = box('exps_base', -1.50, 0.98, 0.0, 0.54, -0.60, 0.60)
    parts.append(finish_part(base, ms['anoBlack'], 0.03, 2))
    add_picatinny_jaws(parts, ms, -1.50, 0.98, y_top=0.05, y_bot=-0.20, z_in=0.44, z_out=0.61, lug_xs=(-0.25,))
    parts.append(finish_part(cyl('qd_nut', (0.14, 0.02, 0.61), 'z', 0.13, 0.06, 20), ms['steel'], 0.015, 1))
    lever_poly = rounded_poly([
        (-1.42, 0.08), (0.34, 0.08), (0.42, 0.34), (-0.42, 0.34), (-0.58, 0.30), (-1.42, 0.30)
    ], 0.04, 4)
    lever = prism('exps_lever', lever_poly, -0.76, -0.60)
    parts.append(finish_part(lever, ms['anoBlack2'], 0.02, 2))
    latch = box('exps_latch', 0.42, 0.78, 0.04, 0.34, -0.78, -0.60)
    parts.append(finish_part(latch, ms['anoBlack'], 0.025, 2))

    # Join by finish to reduce file size without changing the geometry.
    groups = {}
    merged = []
    for ob in parts:
        mat = ob.data.materials[0].name
        if mat in ('glass', 'lensCoat'):
            merged.append(ob)
        else:
            groups.setdefault(mat, []).append(ob)
    for mat, obs in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = 'exps_' + mat
        merged.append(ob)
    parts = merged
    export_glb(os.path.join(OUT_DIR, 'optics_exps.glb'), parts)
    print(f'Built REBUILT optics_exps.glb ({sum(tris(o) for o in parts)} tris)')


# ==============================================================================
# 2. Aimpoint Micro T-2 w/ 39mm LRP QD Mount (3.05" L, 1.535" optical center)
# ==============================================================================
def build_t2():
    reset()
    ms = make_mats()
    parts = []
    YC = 1.535

    body_prof = [
        (-1.38, 0.44), (-1.38, 0.56), (-1.32, 0.60), (-1.12, 0.60),
        (-1.02, 0.54), ( 1.02, 0.54), ( 1.12, 0.61), ( 1.34, 0.61),
        ( 1.40, 0.56), ( 1.40, 0.45), ( 1.18, 0.45), ( 1.18, 0.0),
        (-1.16, 0.0),  (-1.16, 0.44),
    ]
    tube = lathe_x_at('t2_tube', body_prof, y0=YC, z0=0.0, segs=48)
    parts.append(finish_part(tube, ms['anoBlack']))

    parts.append(finish_part(cyl('t2_flens', (1.20, YC, 0.0), 'x', 0.45, 0.03, 36), ms['ember']))
    parts.append(finish_part(cyl('t2_rlens', (-1.18, YC, 0.0), 'x', 0.44, 0.03, 36), ms['glass']))

    ridge_poly = rounded_poly([
        (-0.98, YC + 0.40), (0.88, YC + 0.40), (0.82, YC + 0.58),
        ( 0.42, YC + 0.64), (0.14, YC + 0.72), (-0.42, YC + 0.72),
        (-0.56, YC + 0.60), (-0.92, YC + 0.56)
    ], 0.05, 4)
    ridge = prism('t2_ridge', ridge_poly, -0.34, 0.34)
    boolean(ridge, cyl('elev_pkt', (-0.16, YC + 0.70, 0.0), 'y', 0.25, 0.30, 32), 'DIFFERENCE')
    parts.append(finish_part(ridge, ms['anoBlack'], 0.025, 2))

    saddle = box('t2_saddle', -0.96, 0.92, 0.96, YC - 0.10, -0.52, 0.52)
    parts.append(finish_part(saddle, ms['anoBlack'], 0.04, 2))

    elev = cyl('t2_elev', (-0.16, YC + 0.62, 0.0), 'y', 0.205, 0.20, 32)
    parts.append(finish_part(elev, ms['knurlBlack'], 0.02, 2))
    for dz in (-0.06, 0.06):
        parts.append(finish_part(cyl(f'epip_{dz}', (-0.16, YC + 0.725, dz), 'y', 0.022, 0.03, 12), ms['anoBlack2']))

    # Smooth cylindrical windage boss (blends cleanly into tube instead of square block!)
    w_boss = cyl('t2_wboss', (-0.18, YC, 0.46), 'z', 0.25, 0.22, 28)
    parts.append(finish_part(w_boss, ms['anoBlack'], 0.03, 2))
    wind = cyl('t2_wind', (-0.18, YC, 0.61), 'z', 0.195, 0.18, 32)
    parts.append(finish_part(wind, ms['knurlBlack'], 0.02, 2))

    # Front-right knurled rotary brightness dial / CR2032 cap
    dial_base = cyl('t2_dbase', (0.50, YC - 0.02, 0.52), 'z', 0.39, 0.20, 36)
    parts.append(finish_part(dial_base, ms['anoBlack'], 0.02, 2))
    dial_knurl = cyl('t2_dknurl', (0.50, YC - 0.02, 0.69), 'z', 0.405, 0.20, 40)
    parts.append(finish_part(dial_knurl, ms['knurlBlack'], 0.025, 2))
    dial_cap = cyl('t2_dcap', (0.50, YC - 0.02, 0.80), 'z', 0.37, 0.05, 36)
    parts.append(finish_part(dial_cap, ms['anoBlack2'], 0.015, 1))
    ca, sa = math.cos(math.radians(38)), math.sin(math.radians(38))
    hw, hl = 0.025, 0.26
    sq = [(0.50 + ca * x - sa * y, YC - 0.02 + sa * x + ca * y) for x, y in [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]]
    parts.append(finish_part(prism('t2_dslot', sq, 0.818, 0.832), ms['hole']))

    # Tucked, sleek low-profile flip-cover bezels & compact rounded hinges
    for idx, (x0, x1, ro, ri, hx) in enumerate([
        (1.26, 1.48, 0.64, 0.48, 1.33),
        (-1.46, -1.24, 0.63, 0.47, -1.31),
    ]):
        ring = lathe_x_at(f't2_fcol_{idx}', [
            (x0, ri), (x0, ro), (x1, ro), (x1, ri)
        ], y0=YC, z0=0.0, segs=40)
        parts.append(finish_part(ring, ms['rubber']))
        # Compact rounded hinge knuckle tucked tight to bezel top
        h_blk = cyl(f't2_hinge_{idx}', (hx, YC + ro + 0.02, 0.0), 'z', 0.085, 0.34, 20)
        parts.append(finish_part(h_blk, ms['rubber'], 0.02, 2))
        h_pin = cyl(f't2_hpin_{idx}', (hx, YC + ro + 0.02, 0.0), 'z', 0.032, 0.38, 14)
        parts.append(finish_part(h_pin, ms['steel']))

    # Sleek 39mm LRP Spacer + QD Mount
    spacer_sec = mirror_sec([
        (0.54, 0.97), (0.54, 0.87), (0.43, 0.83),
        (0.42, 0.46), (0.56, 0.42), (0.56, 0.35),
    ])
    spacer = xprism('t2_spacer', spacer_sec, -0.94, 0.90)
    parts.append(finish_part(spacer, ms['anoBlack'], 0.025, 2))

    qbase = box('t2_qbase', -1.00, 0.96, 0.0, 0.36, -0.60, 0.60)
    parts.append(finish_part(qbase, ms['anoBlack'], 0.03, 2))
    add_picatinny_jaws(parts, ms, -1.00, 0.96, y_top=0.04, y_bot=-0.20, z_in=0.44, z_out=0.61, lug_xs=(-0.02,))
    parts.append(finish_part(cyl('t2_bolt', (-0.02, 0.17, 0.61), 'z', 0.08, 0.04, 16), ms['steel'], 0.01, 1))

    lev = prism('t2_lever', rounded_poly([
        (-1.38, 0.02), (0.55, 0.02), (0.55, 0.28), (-1.38, 0.28)
    ], 0.04, 4), -0.75, -0.60)
    parts.append(finish_part(lev, ms['fde'], 0.02, 2))
    for k in range(4):
        rib = box(f't2_lrib_{k}', -1.34 + 0.09 * k, -1.30 + 0.09 * k, 0.03, 0.27, -0.77, -0.74)
        parts.append(finish_part(rib, ms['fde']))

    export_glb(os.path.join(OUT_DIR, 'optics_t2.glb'), parts)
    print(f'Built REBUILT optics_t2.glb ({sum(tris(o) for o in parts)} tris)')


# ==============================================================================
# 3. Trijicon ACOG TA31F 4x32 w/ TA51 Mount (5.80" L, 1.535" optical center)
# ==============================================================================
def build_acog():
    reset()
    ms = make_mats()
    parts = []
    YC = 1.535

    # Dramatic forged hourglass body + wider flared objective bell (1.88" OD!)
    acog_prof = [
        (-2.60, 0.0), (-2.60, 0.50), (-2.82, 0.53),
        (-2.85, 0.62), (-2.80, 0.69), (-2.55, 0.69), (-2.46, 0.63),
        (-2.08, 0.62),
        (-1.96, 0.72), (-1.36, 0.72),
        (-1.16, 0.57), (-0.75, 0.54), (0.35, 0.56),
        ( 0.68, 0.64), ( 1.05, 0.78), ( 1.40, 0.90),
        ( 1.48, 0.95), ( 1.72, 0.95), ( 1.80, 0.92),
        ( 2.95, 0.93), ( 2.95, 0.80), ( 1.92, 0.78), ( 1.85, 0.66),
        ( 1.85, 0.0),
    ]
    body = lathe_x_at('acog_body', acog_prof, y0=YC, z0=0.0, segs=56)

    hood_cut_poly = [
        (2.96, YC + 1.20), (3.80, YC + 1.20), (3.80, YC - 1.20), (1.92, YC - 1.20), (2.96, YC + 0.98)
    ]
    boolean(body, prism('hood_slice', hood_cut_poly, -1.3, 1.3), 'DIFFERENCE')
    parts.append(finish_part(body, ms['anoBlack'], 0.015, 2, 42))

    parts.append(finish_part(cyl('acog_flens', (1.88, YC, 0.0), 'x', 0.68, 0.03, 40), ms['lensCoat']))
    parts.append(finish_part(cyl('acog_rlens', (-2.62, YC, 0.0), 'x', 0.50, 0.03, 36), ms['glass']))

    for sg in (-1, 1):
        lug = box(f'acog_olug_{sg}', -2.72, -2.42, YC - 0.10, YC + 0.10, sg * 0.58 if sg > 0 else -0.74, 0.74 if sg > 0 else -0.58)
        parts.append(finish_part(lug, ms['anoBlack'], 0.025, 2))

    # Softer clover-shaped forged rear prism flange + 4 corner bolt bosses
    flange_sec = rounded_poly([
        (-0.72, YC - 0.72), (0.72, YC - 0.72), (0.72, YC + 0.72), (-0.72, YC + 0.72)
    ], 0.36, 8)
    flange = xprism('acog_flange', flange_sec, -1.90, -1.38)
    parts.append(finish_part(flange, ms['anoBlack'], 0.04, 2))
    for sy in (-1, 1):
        for sz in (-1, 1):
            bx_y = YC + sy * 0.55
            bx_z = sz * 0.55
            boss = cyl(f'acog_fboss_{sy}_{sz}', (-1.65, bx_y, bx_z), 'x', 0.165, 0.58, 20)
            parts.append(finish_part(boss, ms['anoBlack'], 0.025, 2))
            bolt = cyl(f'acog_fbolt_{sy}_{sz}', (-1.95, bx_y, bx_z), 'x', 0.09, 0.08, 16)
            parts.append(finish_part(bolt, ms['steel'], 0.015, 1))
            hexh = cyl(f'acog_fhex_{sy}_{sz}', (-1.99, bx_y, bx_z), 'x', 0.048, 0.02, 6)
            parts.append(finish_part(hexh, ms['hole']))

    # Top fiber-optic light collector: raised forged protective wings + VISIBLE glowing red-orange rod!
    bridge_poly = rounded_poly([
        (-0.28, YC + 0.50), (2.82, YC + 0.84), (2.90, YC + 0.96),
        ( 2.66, YC + 1.03), (-0.28, YC + 0.76)
    ], 0.05, 4)
    bridge = prism('acog_bridge', bridge_poly, -0.27, 0.27)
    ch_poly = [(-0.35, YC + 0.62), (2.95, YC + 0.88), (2.95, YC + 1.25), (-0.35, YC + 1.25)]
    boolean(bridge, prism('acog_fch', ch_poly, -0.135, 0.135), 'DIFFERENCE')
    parts.append(finish_part(bridge, ms['anoBlack'], 0.02, 2))

    # Bright visible red-orange fiber-optic light collector rod sitting proudly between the forged wings!
    f_pts = [(-0.22, YC + 0.74), (0.55, YC + 0.86), (1.35, YC + 0.95), (2.15, YC + 1.00), (2.84, YC + 0.99)]
    for i in range(len(f_pts) - 1):
        p0, p1 = f_pts[i], f_pts[i + 1]
        mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        rod = cyl(f'acog_frod_{i}', (mx, my, 0.0), (dx / L, dy / L, 0.0), 0.088, L + 0.04, 20)
        parts.append(finish_part(rod, ms['ember']))
    # Clear front/rear collector end caps
    parts.append(finish_part(cyl('acog_fcap_f', (2.84, YC + 0.99, 0.0), 'x', 0.105, 0.14, 18), ms['glass']))
    parts.append(finish_part(cyl('acog_fcap_r', (-0.22, YC + 0.74, 0.0), 'x', 0.105, 0.12, 18), ms['glass']))

    # Elevation & Windage Turret Caps + Left Boss
    parts.append(finish_part(cyl('acog_eboss', (-0.56, YC + 0.64, 0.0), 'y', 0.28, 0.36, 28), ms['anoBlack'], 0.02, 2))
    parts.append(finish_part(cyl('acog_ecap', (-0.56, YC + 0.95, 0.0), 'y', 0.31, 0.28, 36), ms['knurlBlack'], 0.025, 2))
    parts.append(finish_part(cyl('acog_ering', (-0.56, YC + 0.94, 0.0), 'y', 0.32, 0.05, 36), ms['anoBlack2']))

    parts.append(finish_part(cyl('acog_wboss', (-0.56, YC, 0.60), 'z', 0.28, 0.32, 28), ms['anoBlack'], 0.02, 2))
    parts.append(finish_part(cyl('acog_wcap', (-0.56, YC, 0.88), 'z', 0.31, 0.26, 36), ms['knurlBlack'], 0.025, 2))
    parts.append(finish_part(cyl('acog_lboss', (-0.90, YC - 0.04, -0.60), 'z', 0.20, 0.28, 24), ms['anoBlack'], 0.03, 2))

    # Deeper, fuller forged lower saddle bridge (zero daylight gap under bell!) + front lightening arch
    sad_poly = rounded_poly([
        (-0.98, 0.40), (2.28, 0.40), (2.28, 0.56), (1.80, 0.72),
        ( 1.56, 1.12), (1.10, 1.18), (-0.98, 1.18)
    ], [0.04, 0.04, 0.05, 0.10, 0.08, 0.08, 0.04], 5)
    saddle = prism('acog_saddle', sad_poly, -0.40, 0.40)
    boolean(saddle, cyl('sad_arch', (1.76, 0.56, 0.0), 'z', 0.13, 1.1, 20), 'DIFFERENCE')
    parts.append(finish_part(saddle, ms['anoBlack'], 0.03, 2))

    # Long TA51 Picatinny rail mount + dual left knurled thumbscrews
    ta51 = box('acog_ta51', -1.05, 2.45, 0.0, 0.44, -0.60, 0.60)
    parts.append(finish_part(ta51, ms['anoBlack'], 0.03, 2))
    add_picatinny_jaws(parts, ms, -1.05, 2.45, y_top=0.04, y_bot=-0.22, z_in=0.44, z_out=0.61, lug_xs=(-0.55, 1.65))

    for i, tx in enumerate((-0.55, 1.65)):
        parts.append(finish_part(cyl(f'ta_stem_{i}', (tx, 0.18, -0.68), 'z', 0.18, 0.18, 24), ms['anoBlack2'], 0.015, 1))
        parts.append(finish_part(cyl(f'ta_knob_{i}', (tx, 0.18, -0.84), 'z', 0.33, 0.18, 36), ms['knurlBlack'], 0.03, 2))
        parts.append(finish_part(box(f'ta_slot_{i}', tx - 0.24, tx + 0.24, 0.15, 0.21, -0.945, -0.92), ms['hole']))
        parts.append(finish_part(cyl(f'ta_rpin_{i}', (tx, 0.18, 0.61), 'z', 0.11, 0.04, 20), ms['steel'], 0.01, 1))

    export_glb(os.path.join(OUT_DIR, 'optics_acog_ta31.glb'), parts)
    print(f'Built REBUILT optics_acog_ta31.glb ({sum(tris(o) for o in parts)} tris)')


# ==============================================================================
# 4. Sig Sauer ROMEO5 SOR52001 w/ M1913 Riser (2.47" L, 1.41" optical center)
# ==============================================================================
def build_romeo5():
    reset()
    ms = make_mats()
    parts = []
    YC = 1.41

    stations = [
        (-1.08, chamfer_oct_sec(0.56, 0.46, 0.17, YC)),
        (-0.92, chamfer_oct_sec(0.68, 0.56, 0.20, YC)),
        ( 0.92, chamfer_oct_sec(0.68, 0.56, 0.20, YC)),
        ( 1.08, chamfer_oct_sec(0.56, 0.46, 0.17, YC)),
    ]
    hsg = loft_x('r5_hsg', stations)
    ca, sa = math.cos(math.radians(52)), math.sin(math.radians(52))
    for k in range(8):
        gx = -0.64 + k * 0.175
        gy = 1.00
        gpoly = [(gx + ca * u - sa * v, gy + sa * u + ca * v)
                 for u, v in [(-0.14, -0.022), (0.14, -0.022), (0.14, 0.022), (-0.14, 0.022)]]
        for sg in (-1, 1):
            z0 = 0.62 if sg > 0 else -0.74
            z1 = 0.74 if sg > 0 else -0.62
            boolean(hsg, prism(f'r5_grv_{k}_{sg}', gpoly, z0, z1), 'DIFFERENCE')
    parts.append(finish_part(hsg, ms['anoBlack'], 0.025, 2, 35))

    for idx, (x0, x1, ro, ri, lm, lx) in enumerate([
        (1.04, 1.235, 0.50, 0.41, ms['amberLens'], 1.12),
        (-1.235, -1.04, 0.48, 0.39, ms['glass'], -1.12),
    ]):
        bez = lathe_x_at(f'r5_bez_{idx}', [
            (x0, ri), (x0, ro), (x1, ro), (x1, ri)
        ], y0=YC, z0=0.0, segs=40)
        parts.append(finish_part(bez, ms['anoBlack'], 0.015, 1))
        parts.append(finish_part(cyl(f'r5_lens_{idx}', (lx, YC, 0.0), 'x', ri + 0.01, 0.03, 36), lm))

    pad = box('r5_pad', -0.02, 0.84, YC + 0.53, YC + 0.585, -0.22, 0.22)
    parts.append(finish_part(pad, ms['rubber'], 0.02, 2))
    for i, bx in enumerate((0.20, 0.62)):
        btn = box(f'r5_btn_{i}', bx - 0.12, bx + 0.12, YC + 0.57, YC + 0.615, -0.13, 0.13)
        parts.append(finish_part(btn, ms['anoBlack2'], 0.025, 2))

    elev = cyl('r5_elev', (-0.56, YC + 0.61, 0.0), 'y', 0.24, 0.16, 32)
    parts.append(finish_part(elev, ms['knurlBlack'], 0.02, 2))
    erib = box('r5_erib', -0.60, -0.52, YC + 0.68, YC + 0.725, -0.09, 0.09)
    parts.append(finish_part(erib, ms['anoBlack2'], 0.01, 1))

    bcap = cyl('r5_bcap', (0.34, YC, 0.72), 'z', 0.31, 0.13, 36)
    parts.append(finish_part(bcap, ms['knurlBlack'], 0.02, 2))
    bface = cyl('r5_bface', (0.34, YC, 0.79), 'z', 0.26, 0.025, 32)
    parts.append(finish_part(bface, ms['anoBlack2'], 0.01, 1))
    bslot = box('r5_bslot', 0.16, 0.52, YC - 0.02, YC + 0.02, 0.798, 0.812)
    parts.append(finish_part(bslot, ms['hole']))

    wcap = cyl('r5_wcap', (-0.56, YC, 0.72), 'z', 0.21, 0.12, 28)
    parts.append(finish_part(wcap, ms['knurlBlack'], 0.02, 2))

    riser_poly = [
        (-0.92, 0.0), (0.92, 0.0), (0.92, 0.75), (0.96, 0.855),
        (-0.96, 0.855), (-0.92, 0.75)
    ]
    riser = prism('r5_riser', riser_poly, -0.60, 0.60)
    win = xprism('r5_rwin', rounded_poly([
        (-0.35, 0.19), (0.35, 0.19), (0.35, 0.69), (-0.35, 0.69)
    ], 0.06, 4), -1.20, 1.20)
    boolean(riser, win, 'DIFFERENCE')
    parts.append(finish_part(riser, ms['anoBlack'], 0.028, 2))

    add_picatinny_jaws(parts, ms, -0.92, 0.92, y_top=0.04, y_bot=-0.20, z_in=0.44, z_out=0.60, lug_xs=(0.0,))
    for sg in (-1, 1):
        parts.append(finish_part(cyl(f'r5_bolt_{sg}', (0.0, 0.19, sg * 0.605), 'z', 0.11, 0.04, 18), ms['steel'], 0.015, 1))
        parts.append(finish_part(cyl(f'r5_bhex_{sg}', (0.0, 0.19, sg * 0.628), 'z', 0.05, 0.02, 6), ms['hole']))

    export_glb(os.path.join(OUT_DIR, 'optics_romeo5.glb'), parts)
    print(f'Built REBUILT optics_romeo5.glb ({sum(tris(o) for o in parts)} tris)')


# ==============================================================================
# 5. B5 Systems Type 23 P-Grip (13 deg vertical angle, ~4.0" H)
# True organic sculpted superellipse-lofted body + smooth plump curved beavertail
# traced directly from pgrip_B5PGR-1122_02.jpg!
# ==============================================================================
def build_b5_p23():
    reset()
    ms = make_mats()

    # Smooth side silhouette helpers: front x(y) and rear x(y) traced from pgrip_B5PGR-1122_02.jpg
    # Top mounting pad at y = 0.0 (x from -0.92 to +0.36, width <= 0.94" for 0 lower-tang clip)
    front_pts = [
        ( 0.00,  0.36), (-0.18,  0.36), (-0.42,  0.35), (-0.70,  0.33),
        (-0.94,  0.27), (-1.14,  0.17), (-1.36,  0.11), (-1.75,  0.03),
        (-2.25, -0.08), (-2.80, -0.20), (-3.35, -0.32), (-3.80, -0.43),
        (-3.94, -0.49),
    ]
    rear_pts = [
        ( 0.00, -0.92), (-0.18, -1.30), (-0.42, -1.24), (-0.70, -1.22),
        (-0.94, -1.26), (-1.14, -1.30), (-1.36, -1.35), (-1.75, -1.43),
        (-2.25, -1.53), (-2.80, -1.64), (-3.35, -1.75), (-3.72, -1.78),
        (-3.94, -1.70),
    ]
    def interp_y(pts, y):
        if y >= pts[0][0]: return pts[0][1]
        if y <= pts[-1][0]: return pts[-1][1]
        for i in range(len(pts) - 1):
            y0, x0 = pts[i]; y1, x1 = pts[i + 1]
            if y0 >= y >= y1:
                t = (y - y0) / (y1 - y0)
                return x0 + t * (x1 - x0)
        return pts[-1][1]

    # Loft horizontal superellipse rings from y = 0.0 down to y = -3.94 (organic oval cross-section!)
    # Exponent p: 0.72 = crisp rounded-rect at top pad, smoothly becoming 0.92 = true ergonomic oval on handle!
    bm = bmesh.new()
    SEGS = 48
    ys = [0.00, -0.06, -0.14, -0.24, -0.40, -0.62, -0.88, -1.12, -1.38,
          -1.72, -2.10, -2.50, -2.90, -3.30, -3.65, -3.84, -3.94]
    rings = []
    for y in ys:
        xf = interp_y(front_pts, y)
        xr = interp_y(rear_pts, y)
        cx = 0.5 * (xf + xr)
        rx_a = 0.5 * (xf - xr)
        # Half-width: <= 0.46" at y >= -0.18 (seats cleanly inside lower tang), smoothly swelling to 0.58" on palm!
        if y >= -0.18:
            rz = 0.455
            exp_p = 0.48   # flatter sides at top mounting pad
        elif y >= -0.55:
            t = (-0.18 - y) / 0.37
            rz = 0.455 + (0.58 - 0.455) * (t * t * (3 - 2 * t))
            exp_p = 0.48 + (0.76 - 0.48) * t
        else:
            taper = min(0.08, max(0.0, (-y - 3.0) * 0.08))
            rz = 0.58 * (1.0 - taper)
            exp_p = 0.78   # true rounded oval/elliptical grip cross-section!
        # Gentle bottom toe bevel slope (y drops slightly from heel to toe as in real grip)
        ring = []
        for i in range(SEGS):
            a = 2.0 * math.pi * i / SEGS
            ca, sa = math.cos(a), math.sin(a)
            ux = math.copysign(abs(ca) ** exp_p, ca)
            uz = math.copysign(abs(sa) ** exp_p, sa)
            vx = cx + rx_a * ux
            vz = rz * uz
            vy = y
            # Angle the bottom face smoothly (heel slightly higher than toe, matching pgrip_B5PGR-1122_02.jpg!)
            if y < -3.60:
                blend = (-3.60 - y) / 0.34
                vy = y + blend * (0.12 * (-ux))
            ring.append(bm.verts.new(V(vx, vy, vz)))
        rings.append(ring)

    # Cap top (y=0 flat bearing pad!) and bottom
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(SEGS):
            j = (i + 1) % SEGS
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    body = _obj('p23_body', bm)

    # --- Smooth organic curved beavertail horn (traced from pgrip_B5PGR-1122_02.jpg!) ---
    # Loft smooth horizontal oval rings rising from y = -0.35 up through y = +0.66
    # Stays behind x <= -0.92 above y = 0 so it never clips the M4E1 lower tang!
    bm_h = bmesh.new()
    horn_stations = [
        # (y, x_front, x_rear, half_z)
        (-0.36, -0.80, -1.28, 0.44),
        (-0.18, -0.86, -1.36, 0.44),
        ( 0.00, -0.92, -1.48, 0.43),
        ( 0.14, -1.00, -1.64, 0.41),
        ( 0.28, -1.10, -1.73, 0.39),
        ( 0.44, -1.24, -1.74, 0.36),
        ( 0.56, -1.40, -1.72, 0.31),
        ( 0.64, -1.56, -1.68, 0.22),
        ( 0.67, -1.60, -1.66, 0.10),
    ]
    h_rings = []
    HSEGS = 32
    for y, xf, xr, rz in horn_stations:
        cx = 0.5 * (xf + xr); rx_a = max(0.03, 0.5 * (xf - xr))
        ring = []
        for i in range(HSEGS):
            a = 2.0 * math.pi * i / HSEGS
            ca, sa = math.cos(a), math.sin(a)
            ux = math.copysign(abs(ca) ** 0.78, ca)
            uz = math.copysign(abs(sa) ** 0.78, sa)
            ring.append(bm_h.verts.new(V(cx + rx_a * ux, y, rz * uz)))
        h_rings.append(ring)
    bm_h.faces.new(list(reversed(h_rings[0])))
    bm_h.faces.new(h_rings[-1])
    for s in range(len(h_rings) - 1):
        r0, r1 = h_rings[s], h_rings[s + 1]
        for i in range(HSEGS):
            j = (i + 1) % HSEGS
            bm_h.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm_h, faces=bm_h.faces)
    horn = _obj('p23_horn', bm_h)

    boolean(body, horn, 'UNION')

    # Tang pocket in top pad (keeps flat bearing rims at y=0, z=+-0.30 for test-clip seating rays!)
    pk = vprism('c_tang', rrect(-0.52, 0.18, -0.18, 0.18, 0.05, 3), -0.12, 0.60)
    triangulate(pk)
    # Hollow grip core cavity from bottom
    core = prism('c_core', [
        (-0.72, -4.05), (-1.48, -3.90), (-1.18, -2.35), (-0.45, -2.50)
    ], -0.34, 0.34)
    triangulate(core)
    boolean(body, [pk, core], 'DIFFERENCE')
    clean(body); triangulate(body); drop_slivers(body)
    finish_normals(body); set_mat(body, ms['polymer'])

    # --- Signature B5 Type 23 dark stippled side panels + front/back texture strips ---
    # Built directly as thin surface-hugging shells offset +0.014" proud of the lofted body!
    bm_t = bmesh.new()
    # 1. Left & right rectangular stipple panels (y from -1.35 to -3.65, angular band along sides)
    t_ys = [-1.32 - i * (2.32 / 14) for i in range(15)]
    for sgn in (1, -1):
        # Angular range around z-side (a near pi/2 for +z, -pi/2 for -z)
        ang_c = math.pi * 0.5 * sgn
        angs = [ang_c + (-0.92 + 1.84 * j / 10) for j in range(11)]
        grid_out = []; grid_in = []
        for y in t_ys:
            xf = interp_y(front_pts, y); xr = interp_y(rear_pts, y)
            cx = 0.5 * (xf + xr); rx_a = 0.5 * (xf - xr)
            taper = min(0.08, max(0.0, (-y - 3.0) * 0.08))
            rz = 0.58 * (1.0 - taper)
            row_o = []; row_i = []
            for a in angs:
                ca, sa = math.cos(a), math.sin(a)
                ux = math.copysign(abs(ca) ** 0.78, ca)
                uz = math.copysign(abs(sa) ** 0.78, sa)
                vx = cx + rx_a * ux
                vz = rz * uz
                row_o.append(bm_t.verts.new(V(vx, y, vz + sgn * 0.016)))
                row_i.append(bm_t.verts.new(V(vx, y, vz - sgn * 0.015)))
            grid_out.append(row_o); grid_in.append(row_i)
        ny, na = len(t_ys), len(angs)
        for i in range(ny - 1):
            for j in range(na - 1):
                if sgn > 0:
                    bm_t.faces.new([grid_out[i][j], grid_out[i+1][j], grid_out[i+1][j+1], grid_out[i][j+1]])
                    bm_t.faces.new([grid_in[i][j+1], grid_in[i+1][j+1], grid_in[i+1][j], grid_in[i][j]])
                else:
                    bm_t.faces.new([grid_out[i][j+1], grid_out[i+1][j+1], grid_out[i+1][j], grid_out[i][j]])
                    bm_t.faces.new([grid_in[i][j], grid_in[i+1][j], grid_in[i+1][j+1], grid_in[i][j+1]])
        # Cap perimeter edges of each panel so it's watertight
        for i in range(ny - 1):
            bm_t.faces.new([grid_out[i][0], grid_in[i][0], grid_in[i+1][0], grid_out[i+1][0]])
            bm_t.faces.new([grid_out[i][-1], grid_out[i+1][-1], grid_in[i+1][-1], grid_in[i][-1]])
        for j in range(na - 1):
            bm_t.faces.new([grid_out[0][j], grid_out[0][j+1], grid_in[0][j+1], grid_in[0][j]])
            bm_t.faces.new([grid_out[-1][j+1], grid_out[-1][j], grid_in[-1][j], grid_in[-1][j+1]])

    # 2. Front strap & backstrap texture strips (hugging the curved front/rear straps!)
    for side_ang, y_start, y_end in [(0.0, -1.48, -3.72), (math.pi, -1.12, -3.54)]:
        s_ys = [y_start + i * (y_end - y_start) / 14 for i in range(15)]
        angs = [side_ang + (-0.36 + 0.72 * j / 6) for j in range(7)]
        dx_s = 1.0 if side_ang == 0.0 else -1.0
        grid_o = []; grid_i = []
        for y in s_ys:
            xf = interp_y(front_pts, y); xr = interp_y(rear_pts, y)
            cx = 0.5 * (xf + xr); rx_a = 0.5 * (xf - xr)
            taper = min(0.08, max(0.0, (-y - 3.0) * 0.08))
            rz = 0.58 * (1.0 - taper)
            ro = []; ri = []
            for a in angs:
                ca, sa = math.cos(a), math.sin(a)
                ux = math.copysign(abs(ca) ** 0.78, ca)
                uz = math.copysign(abs(sa) ** 0.78, sa)
                vx = cx + rx_a * ux
                vz = rz * uz
                ro.append(bm_t.verts.new(V(vx + dx_s * 0.015, y, vz)))
                ri.append(bm_t.verts.new(V(vx - dx_s * 0.015, y, vz)))
            grid_o.append(ro); grid_i.append(ri)
        ny, na = len(s_ys), len(angs)
        for i in range(ny - 1):
            for j in range(na - 1):
                bm_t.faces.new([grid_o[i][j], grid_o[i+1][j], grid_o[i+1][j+1], grid_o[i][j+1]])
                bm_t.faces.new([grid_i[i][j+1], grid_i[i+1][j+1], grid_i[i+1][j], grid_i[i][j]])
        for i in range(ny - 1):
            bm_t.faces.new([grid_o[i][0], grid_i[i][0], grid_i[i+1][0], grid_o[i+1][0]])
            bm_t.faces.new([grid_o[i][-1], grid_o[i+1][-1], grid_i[i+1][-1], grid_i[i][-1]])
        for j in range(na - 1):
            bm_t.faces.new([grid_o[0][j], grid_o[0][j+1], grid_i[0][j+1], grid_i[0][j]])
            bm_t.faces.new([grid_o[-1][j+1], grid_o[-1][j], grid_i[-1][j], grid_i[-1][j+1]])

    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    pan = _obj('p23_panels', bm_t)
    clean(pan); triangulate(pan); finish_normals(pan); set_mat(pan, ms['gripTex'])

    parts = [body, pan]
    export_glb(os.path.join(OUT_DIR, 'grips_b5_p23.glb'), parts)
    print(f'Built REBUILT grips_b5_p23.glb ({sum(tris(o) for o in parts)} tris)')


if __name__ == '__main__':
    build_exps()
    print('EXPS ALIGN DONE')
