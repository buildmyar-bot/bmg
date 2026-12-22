"""Wave 1 (v42) Stage 2 DETAIL PASS — 11 GLBs covering all 12 Wave 1 parts.
Fixes every shape gap identified against the real reference photos in previews/v42_wave1_rough/_refs/.
No brand logos or trademark text on any mesh. Real-world inch frames matching BMG's app conventions.
Usage: blender -b --python blender/wave1_detail_v42.py -- <out_dir>
"""
import sys, os, math, bpy, bmesh
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *
from bmg import _obj

OUT_DIR = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT_DIR, exist_ok=True)

def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob

def box_m(name, x0, x1, y0, y1, z0, z1):
    return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

def cyl_axis(name, axis, c0, c1, r, a_pos, b_pos, segs=32):
    bm = bmesh.new()
    rings = []
    for c in (c0, c1):
        ring = []
        for i in range(segs):
            ang = 2 * math.pi * i / segs
            u, v = r * math.cos(ang), r * math.sin(ang)
            if axis == 'x': p = V(c, a_pos + u, b_pos + v)
            elif axis == 'y': p = V(a_pos + u, c, b_pos + v)
            else: p = V(a_pos + u, b_pos + v, c)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    r0, r1 = rings
    bm.faces.new(list(reversed(r0)))
    bm.faces.new(r1)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def lathe_x_at(name, prof, y0=0.0, z0=0.0, segs=40):
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new(V(x, y0 + r * math.cos(a), z0 + r * math.sin(a))) for x, r in prof])
    n = len(prof)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def finish_all(objs):
    for o in objs:
        clean(o)
        finish_normals(o)
    return objs

# ==============================================================================
# 1 & 2. EOTech EXPS3-0 / EXPS2-0 (3.8" L x 2.3" W x 2.9" H, axis ~1.69")
# Ref fix: tapered curved front hood, rounder transverse CR123 battery tube,
# recessed side button pad + NV boss, right-side recessed slotted dials, QD base.
# ==============================================================================
def build_exps():
    reset()
    m_ano = material('anoBlack', (0.044, 0.046, 0.050), 0.38, 0.40)
    m_ano2 = material('anoBlack2', (0.072, 0.075, 0.082), 0.44, 0.35)
    m_rub = material('rubber', (0.028, 0.029, 0.031), 0.05, 0.78)
    m_lens = material('lensCoat', (0.05, 0.16, 0.24), 0.10, 0.06, clearcoat=1.0)
    m_steel = material('steel', (0.30, 0.31, 0.34), 0.82, 0.30)

    objs = []
    # Integrated 7mm raised Picatinny QD base (rail y=0..0.48)
    base = prism('base', rounded_poly([
        (-1.62, 0.0), (1.35, 0.0), (1.35, 0.46), (-1.62, 0.46)
    ], 0.03, 4), -0.62, 0.62)
    bevel(base, 0.025, 2)
    objs.append(set_mat(base, m_ano))

    # Left-side QD throw lever + front locking tab
    qd = prism('qd_lever', rounded_poly([
        (-0.85, 0.06), (0.58, 0.06), (0.64, 0.40), (-0.78, 0.40)
    ], 0.04, 4), -0.84, -0.60)
    bevel(qd, 0.025, 2)
    objs.append(set_mat(qd, m_ano2))
    qd_lug = box_m('qd_lug', 0.62, 1.05, 0.02, 0.42, -0.78, -0.58)
    bevel(qd_lug, 0.02, 2)
    objs.append(set_mat(qd_lug, m_ano))
    # Right-side cross-bolt nut boss
    r_nut = cyl_axis('r_nut', 'z', 0.56, 0.72, 0.16, 0.05, 0.24, 20)
    objs.append(set_mat(r_nut, m_steel))

    # Inner rear optical housing + open viewing window
    inner = prism('inner', rounded_poly([
        (-1.72, 0.44), (0.05, 0.44), (0.05, 2.48), (-1.72, 2.48)
    ], 0.10, 5), -0.90, 0.90)
    win_cut = prism('win_cut', rounded_poly([
        (-1.90, 1.18), (0.25, 1.18), (0.25, 2.26), (-1.90, 2.26)
    ], 0.08, 4), -0.68, 0.68)
    boolean(inner, win_cut, 'DIFFERENCE')
    objs.append(set_mat(inner, m_ano2))

    # Recessed viewing glass
    glass = box_m('glass', -0.98, -0.88, 1.20, 2.24, -0.66, 0.66)
    objs.append(set_mat(glass, m_lens))

    # Properly tapered & curved EOTech protective aluminum hood (2.30" W, 2.90" H)
    # Matches exps3_ls.png: curved upper front face sweeping smoothly down to battery housing,
    # curved rear top visor overhang, stepped lower skirt over QD base.
    hood = prism('hood', rounded_poly([
        (-1.82, 0.34), (-0.42, 0.34), (-0.10, 0.48), (0.72, 0.48),
        (0.72, 1.18), (0.36, 1.62), (0.08, 2.88), (-1.38, 2.88),
        (-1.26, 2.46), (-1.45, 2.02), (-1.82, 1.68)
    ], [0.06, 0.08, 0.08, 0.08, 0.18, 0.28, 0.16, 0.12, 0.22, 0.24, 0.18], 6), -1.14, 1.14)
    hood_cut = prism('hood_cut', rounded_poly([
        (-2.05, 1.05), (0.85, 1.05), (0.85, 2.68), (-2.05, 2.68)
    ], 0.10, 4), -0.94, 0.94)
    boolean(hood, hood_cut, 'DIFFERENCE')
    bevel(hood, 0.03, 2)
    objs.append(set_mat(hood, m_ano))

    # Rounder transverse CR123 battery compartment extending forward (x=+0.55..+1.90)
    batt_neck = prism('batt_neck', rounded_poly([
        (0.45, 0.56), (1.35, 0.56), (1.35, 1.54), (0.45, 1.54)
    ], 0.08, 4), -0.92, 0.92)
    objs.append(set_mat(batt_neck, m_ano))
    batt_cyl = cyl_axis('batt_cyl', 'z', -1.04, 1.06, 0.50, 1.40, 1.06, 36)
    bevel(batt_cyl, 0.04, 2)
    objs.append(set_mat(batt_cyl, m_ano))
    # Right-side knurled slotted battery cap
    batt_cap = cyl_axis('batt_cap', 'z', 1.02, 1.24, 0.44, 1.40, 1.06, 28)
    cap_slot = box_m('cap_slot', 1.35, 1.45, 0.62, 1.50, 1.16, 1.28)
    boolean(batt_cap, cap_slot, 'DIFFERENCE')
    objs.append(set_mat(batt_cap, m_ano2))

    # Left-side control pad: up/down buttons + circular NV button + 2 torx hood bolts
    btn_bezel = box_m('btn_bezel', -1.66, -0.78, 0.52, 0.96, -1.19, -1.10)
    bevel(btn_bezel, 0.02, 2)
    objs.append(set_mat(btn_bezel, m_ano2))
    for bx in (-1.44, -1.00):
        bt = box_m('btn', bx - 0.16, bx + 0.16, 0.58, 0.90, -1.24, -1.16)
        bevel(bt, 0.02, 2)
        objs.append(set_mat(bt, m_rub))
    nv_btn = cyl_axis('nv_btn', 'z', -1.22, -1.10, 0.16, -1.36, 1.34, 20)
    objs.append(set_mat(nv_btn, m_rub))
    for sx in (-0.36, 0.44):
        sc = cyl_axis('hood_scr', 'z', -1.19, -1.10, 0.11, sx, 0.64, 16)
        objs.append(set_mat(sc, m_steel))

    # Right-side recessed elevation/windage slotted adjusters
    for (dx, dy) in [(-0.88, 1.30), (0.14, 1.00)]:
        d = cyl_axis('dial', 'z', 1.08, 1.22, 0.24, dx, dy, 24)
        sl = box_m('d_sl', dx - 0.18, dx + 0.18, dy - 0.03, dy + 0.03, 1.18, 1.26)
        boolean(d, sl, 'DIFFERENCE')
        objs.append(set_mat(d, m_ano2))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_exps.glb'), objs)
    print('Built Stage 2 optics_exps.glb')

# ==============================================================================
# 3. Aimpoint Micro T-2 (w/ 39mm LRP QD Mount, optical axis y=1.535)
# Ref fix: crisp forged T-2 body, stepped turret ridges, prominent right-side
# 12-pos knurled rotary dial, sculpted 39mm spacer + LRP QD lever, open-rim covers.
# ==============================================================================
def build_t2():
    reset()
    m_ano = material('anoBlack', (0.044, 0.046, 0.050), 0.38, 0.40)
    m_ano2 = material('anoBlack2', (0.075, 0.078, 0.084), 0.44, 0.35)
    m_rub = material('rubber', (0.026, 0.027, 0.030), 0.05, 0.80)
    m_lens = material('lensCoat', (0.16, 0.06, 0.04), 0.10, 0.06, clearcoat=1.0)
    m_steel = material('steel', (0.36, 0.37, 0.39), 0.82, 0.30)

    objs = []
    # LRP QD base (y=0..0.44) + waisted 39mm spacer (y=0.44..1.00)
    base = prism('lrp_base', rounded_poly([
        (-0.84, 0.0), (0.84, 0.0), (0.84, 0.44), (-0.84, 0.44)
    ], 0.03, 4), -0.60, 0.60)
    bevel(base, 0.025, 2)
    objs.append(set_mat(base, m_ano))
    # Left-side spring-loaded LRP QD throw lever (distinctive silver/steel latch)
    lever = prism('lrp_lever', rounded_poly([
        (-0.98, 0.08), (0.48, 0.08), (0.56, 0.36), (-0.98, 0.32)
    ], 0.03, 4), -0.82, -0.56)
    bevel(lever, 0.02, 2)
    objs.append(set_mat(lever, m_steel))

    spacer = prism('spacer', rounded_poly([
        (-0.74, 0.42), (0.74, 0.42), (0.72, 0.54), (0.64, 0.62),
        (0.64, 0.90), (0.72, 0.98), (-0.72, 0.98), (-0.64, 0.90),
        (-0.64, 0.62), (-0.72, 0.54)
    ], 0.03, 4), -0.50, 0.50)
    bevel(spacer, 0.02, 2)
    objs.append(set_mat(spacer, m_ano))

    # Micro T-2 forged optic body centered at y=1.535, L=3.1" (-1.45..+1.45)
    body = lathe_x_at('t2_body', [
        (-1.38, 0.58), (-1.38, 0.46), (-1.24, 0.46), (-1.24, 0.56),
        (-1.05, 0.58), (-0.88, 0.56), (0.85, 0.56), (1.08, 0.62),
        (1.38, 0.62), (1.38, 0.48), (1.24, 0.48), (1.24, 0.58)
    ], y0=1.535, z0=0.0, segs=40)
    objs.append(set_mat(body, m_ano))

    # Integrated lower mounting saddle
    saddle = box_m('saddle', -0.82, 0.82, 0.96, 1.32, -0.52, 0.52)
    bevel(saddle, 0.03, 2)
    objs.append(set_mat(saddle, m_ano))

    # Raised top forged turret protection walls + knurled elevation turret cap
    top_shroud = prism('top_shroud', rounded_poly([
        (-0.95, 1.98), (0.58, 1.98), (0.58, 2.28), (-0.52, 2.28), (-0.95, 2.08)
    ], 0.04, 4), -0.34, 0.34)
    turret_cut = cyl_axis('t_cut', 'y', 1.96, 2.34, 0.24, 0.14, 0.0, 24)
    boolean(top_shroud, turret_cut, 'DIFFERENCE')
    bevel(top_shroud, 0.02, 2)
    objs.append(set_mat(top_shroud, m_ano))
    top_t = cyl_axis('top_t', 'y', 2.02, 2.27, 0.20, 0.14, 0.0, 24)
    objs.append(set_mat(top_t, m_ano2))

    # Right-side windage turret protection ridges + turret cap
    rt_r1 = box_m('rt_r1', 0.34, 0.52, 1.30, 1.76, 0.46, 0.78)
    rt_r2 = box_m('rt_r2', -0.20, -0.04, 1.30, 1.76, 0.46, 0.78)
    for o in (rt_r1, rt_r2):
        bevel(o, 0.02, 2); objs.append(set_mat(o, m_ano))
    rt_t = cyl_axis('rt_t', 'z', 0.48, 0.76, 0.19, 0.14, 1.535, 24)
    objs.append(set_mat(rt_t, m_ano2))

    # Prominent right-side 12-position rotary brightness/battery dial (matches t2_03.jpg)
    rheo = cyl_axis('rheo', 'z', 0.38, 0.96, 0.42, -0.58, 1.58, 32)
    r_slot = box_m('r_slot', -0.84, -0.32, 1.55, 1.61, 0.90, 0.99)
    boolean(rheo, r_slot, 'DIFFERENCE')
    bevel(rheo, 0.025, 2)
    objs.append(set_mat(rheo, m_ano2))

    # Hollow flip-up cover rings + top hinge knuckles + recessed coated lenses
    for x in (-1.40, 1.40):
        ring = lathe_x_at('cov_ring', [
            (x - 0.14, 0.65), (x + 0.14, 0.65), (x + 0.14, 0.50), (x - 0.14, 0.50)
        ], y0=1.535, z0=0.0, segs=36)
        objs.append(set_mat(ring, m_rub))
        hinge = cyl_axis('hinge', 'z', -0.22, 0.22, 0.12, x, 2.24, 16)
        objs.append(set_mat(hinge, m_rub))
    objs.append(set_mat(cyl_axis('fl', 'x', 1.22, 1.28, 0.49, 1.535, 0.0, 32), m_lens))
    objs.append(set_mat(cyl_axis('rl', 'x', -1.28, -1.22, 0.47, 1.535, 0.0, 32), m_lens))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_t2.glb'), objs)
    print('Built Stage 2 optics_t2.glb')

# ==============================================================================
# 4. Trijicon ACOG TA31F 4x32 (w/ TA51 Flattop Mount, L=5.8", axis y=1.535)
# Ref fix: much stronger flared front objective bell, forged prism bosses,
# sloped top fiber-optic tube riding the objective taper, sculpted TA51 mount.
# ==============================================================================
def build_acog():
    reset()
    m_ano = material('anoBlack', (0.042, 0.044, 0.048), 0.36, 0.44)
    m_ano2 = material('anoBlack2', (0.072, 0.075, 0.082), 0.42, 0.36)
    m_ember = material('ember', (0.90, 0.14, 0.04), 0.05, 0.14, clearcoat=1.0)
    m_lens = material('lensCoat', (0.05, 0.18, 0.25), 0.10, 0.06, clearcoat=1.0)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # Sculpted TA51 Flattop Picatinny Mount (x=-1.75..+1.35, y=0..0.82)
    ta51 = prism('ta51', rounded_poly([
        (-1.75, 0.0), (1.35, 0.0), (1.35, 0.42), (1.10, 0.50),
        (0.85, 0.82), (-1.20, 0.82), (-1.45, 0.48), (-1.75, 0.40)
    ], 0.03, 4), -0.58, 0.58)
    bevel(ta51, 0.025, 2)
    objs.append(set_mat(ta51, m_ano2))
    # Left-side clamp bar + twin knurled thumbscrews
    cbar = box_m('cbar', -1.55, 1.15, 0.04, 0.40, -0.68, -0.54)
    bevel(cbar, 0.02, 2)
    objs.append(set_mat(cbar, m_ano))
    for tx in (-1.02, 0.62):
        ts = cyl_axis('thumbscrew', 'z', -0.96, -0.62, 0.27, tx, 0.22, 24)
        sl = box_m('ts_sl', tx - 0.20, tx + 0.20, 0.19, 0.25, -0.99, -0.90)
        boolean(ts, sl, 'DIFFERENCE')
        bevel(ts, 0.02, 2)
        objs.append(set_mat(ts, m_ano))

    # Main forged ACOG body: clearly flared 32mm front objective bell (r=0.90")
    # tapering down into central waist (r=0.56") and compact rear ocular bell (r=0.70")
    body = lathe_x_at('acog_body', [
        (-2.90, 0.70), (-2.90, 0.54), (-2.74, 0.54), (-2.74, 0.68),
        (-2.35, 0.72), (-1.95, 0.66), (-1.65, 0.56), (-1.10, 0.56),
        (0.25, 0.56), (0.80, 0.66), (1.45, 0.78), (2.25, 0.88),
        (2.90, 0.90), (2.90, 0.72), (2.56, 0.72), (2.56, 0.84)
    ], y0=1.535, z0=0.0, segs=44)
    objs.append(set_mat(body, m_ano))

    # Forged central prism housing & stepped underside mount boss
    prism_core = prism('prism_core', rounded_poly([
        (-1.28, 0.76), (0.95, 0.76), (1.15, 1.35), (0.85, 2.08),
        (0.10, 2.24), (-0.98, 2.22), (-1.38, 1.92), (-1.38, 1.15)
    ], 0.08, 4), -0.62, 0.62)
    bevel(prism_core, 0.05, 2)
    objs.append(set_mat(prism_core, m_ano))

    # Sloped top fiber-optic light collector housing + glowing red-orange tube riding the objective bell
    fo_spine = prism('fo_spine', rounded_poly([
        (0.05, 2.12), (2.45, 2.38), (2.45, 2.54), (2.18, 2.56),
        (0.05, 2.34)
    ], 0.04, 4), -0.22, 0.22)
    fo_cut = prism('fo_cut', [
        (0.26, 2.24), (2.18, 2.46), (2.18, 2.65), (0.26, 2.45)
    ], -0.15, 0.15)
    boolean(fo_spine, fo_cut, 'DIFFERENCE')
    bevel(fo_spine, 0.02, 2)
    objs.append(set_mat(fo_spine, m_ano))

    # Glowing fiber-optic rod along the slope
    bm = bmesh.new()
    segs = 18
    p0, p1 = (0.22, 2.32), (2.22, 2.50)
    r_fo = 0.11
    rings = []
    for (px, py) in (p0, p1):
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ring.append(bm.verts.new(V(px, py + r_fo * math.cos(a), r_fo * math.sin(a))))
        rings.append(ring)
    r0, r1 = rings
    bm.faces.new(list(reversed(r0))); bm.faces.new(r1)
    for i in range(segs):
        j = (i + 1) % segs; bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objs.append(set_mat(_obj('fo_rod', bm), m_ember))

    # Top & right capped turrets with forged bosses
    t_top = cyl_axis('turret_top', 'y', 2.12, 2.56, 0.26, -0.52, 0.0, 24)
    t_rt = cyl_axis('turret_rt', 'z', 0.56, 0.98, 0.26, -0.52, 1.535, 24)
    bevel(t_top, 0.02, 2); bevel(t_rt, 0.02, 2)
    objs.append(set_mat(t_top, m_ano2))
    objs.append(set_mat(t_rt, m_ano2))

    # Objective & ocular lenses
    objs.append(set_mat(cyl_axis('fl', 'x', 2.52, 2.62, 0.71, 1.535, 0.0, 36), m_lens))
    objs.append(set_mat(cyl_axis('rl', 'x', -2.78, -2.68, 0.53, 1.535, 0.0, 32), m_lens))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_acog_ta31.glb'), objs)
    print('Built Stage 2 optics_acog_ta31.glb')

# ==============================================================================
# 5. Sig Sauer ROMEO5 (1x20mm, 2 MOA, w/ SOLID rectangular 1.41" M1913 Riser)
# Ref fix: solid rectangular M1913 riser (no triangle cutout!), hex cross-bolt,
# faceted compact 20mm body, top +/- buttons, right CR2032 cap, ruby lens tint.
# ==============================================================================
def build_romeo5():
    reset()
    m_ano = material('anoBlack', (0.045, 0.047, 0.052), 0.36, 0.42)
    m_ano2 = material('anoBlack2', (0.078, 0.080, 0.088), 0.44, 0.35)
    m_rub = material('rubber', (0.026, 0.027, 0.030), 0.05, 0.80)
    m_lens = material('lensCoat', (0.55, 0.16, 0.05), 0.10, 0.06, clearcoat=1.0)
    m_steel = material('steel', (0.30, 0.31, 0.34), 0.82, 0.30)

    objs = []
    # Solid rectangular M1913 riser (y=0..0.88, matches romeo_at3_3.jpg)
    riser = prism('riser', rounded_poly([
        (-0.82, 0.0), (0.82, 0.0), (0.84, 0.88), (-0.84, 0.88)
    ], 0.02, 4), -0.54, 0.54)
    # Subtle rail slot groove along bottom edge
    r_cut = box_m('r_cut', -0.88, 0.88, -0.02, 0.18, -0.38, 0.38)
    boolean(riser, r_cut, 'DIFFERENCE')
    bevel(riser, 0.02, 2)
    objs.append(set_mat(riser, m_ano))

    # Cross-bolt Torx screw head on side of riser
    bolt = cyl_axis('bolt', 'z', -0.60, 0.60, 0.13, 0.0, 0.24, 18)
    objs.append(set_mat(bolt, m_steel))

    # Compact faceted 20mm ROMEO5 optic body at y=1.41, L=2.47" (-1.235..+1.235)
    # Cylindrical lens ends + faceted central housing
    tube = lathe_x_at('r5_tube', [
        (-1.235, 0.58), (-1.235, 0.45), (-1.10, 0.45), (-1.10, 0.56),
        (-0.98, 0.60), (0.98, 0.60), (1.10, 0.58),
        (1.235, 0.60), (1.235, 0.46), (1.10, 0.46), (1.10, 0.57)
    ], y0=1.41, z0=0.0, segs=36)
    objs.append(set_mat(tube, m_ano))

    # Faceted outer shroud wrapping central body down to riser
    shroud = prism('r5_shroud', rounded_poly([
        (-0.96, 0.86), (0.96, 0.86), (1.12, 1.18), (1.06, 1.88),
        (0.76, 2.02), (-0.76, 2.02), (-1.06, 1.86), (-1.12, 1.18)
    ], 0.06, 4), -0.62, 0.62)
    bevel(shroud, 0.04, 2)
    objs.append(set_mat(shroud, m_ano))

    # Top rubberized +/- button bezel & two oval buttons
    pad = box_m('r5_pad', -0.52, 0.42, 1.96, 2.07, -0.26, 0.26)
    bevel(pad, 0.02, 2)
    objs.append(set_mat(pad, m_rub))
    for bx in (-0.28, 0.16):
        b = box_m('r5_btn', bx - 0.14, bx + 0.14, 2.04, 2.11, -0.14, 0.14)
        bevel(b, 0.02, 2)
        objs.append(set_mat(b, m_ano2))

    # Right-side CR2032 battery compartment cap
    bcap = cyl_axis('r5_bcap', 'z', 0.52, 0.78, 0.34, 0.24, 1.42, 24)
    bevel(bcap, 0.025, 2)
    objs.append(set_mat(bcap, m_ano2))

    # Low-profile knurled top & right turrets
    t_top = cyl_axis('t_top', 'y', 1.98, 2.16, 0.18, 0.66, 0.0, 20)
    t_rt = cyl_axis('t_rt', 'z', 0.54, 0.72, 0.18, -0.46, 1.42, 20)
    objs.append(set_mat(t_top, m_ano2))
    objs.append(set_mat(t_rt, m_ano2))

    # Ruby-tinted objective & ocular lenses
    objs.append(set_mat(cyl_axis('fl', 'x', 1.06, 1.13, 0.46, 1.41, 0.0, 32), m_lens))
    objs.append(set_mat(cyl_axis('rl', 'x', -1.13, -1.06, 0.44, 1.41, 0.0, 32), m_lens))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_romeo5.glb'), objs)
    print('Built Stage 2 optics_romeo5.glb')

# ==============================================================================
# 6. B5 Systems Enhanced SOPMOD Stock (L=7.43", front x=-2.55, top y=+0.714)
# Ref fix: open webbed lower triangle frame with horizontal & vertical sling
# slots, sculpted angled front latch lever + locking pin boss, twin sloped
# battery storage tubes, vertical rubber buttpad, steel QD socket.
# ==============================================================================
def build_b5_sopmod():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.055), 0.04, 0.62)
    m_rub = material('rubber', (0.025, 0.026, 0.028), 0.02, 0.85)
    m_steel = material('steel', (0.30, 0.31, 0.34), 0.82, 0.30)

    objs = []
    # Upper tube shroud (x=-2.55..-9.56, y=-0.72..+0.714)
    shroud = prism('sopmod_shroud', rounded_poly([
        (-2.55, 0.56), (-2.68, 0.714), (-9.56, 0.714), (-9.56, -0.74), (-2.85, -0.74)
    ], [0.06, 0.08, 0.04, 0.04, 0.10], 5), -0.70, 0.70)
    bore = cyl_axis('bore', 'x', -2.40, -9.25, 0.59, 0.0, 0.0, 32)
    boolean(shroud, bore, 'DIFFERENCE')
    bevel(shroud, 0.04, 2)
    objs.append(set_mat(shroud, m_poly))

    # Open webbed lower triangle frame (matches sopmod_00.jpg):
    # Outer structural perimeter ribs (w=1.08") + recessed inner web (w=0.44") with clean cutouts
    tri_poly = rounded_poly([
        (-3.20, -0.70), (-9.56, -0.70), (-9.56, -4.38), (-9.15, -4.38),
        (-5.65, -2.02), (-3.20, -1.35)
    ], [0.04, 0.04, 0.04, 0.12, 0.16, 0.08], 5)
    lower = prism('sopmod_lower', tri_poly, -0.54, 0.54)

    # Recess left & right sides of the lower triangle so perimeter ribs pop crisply
    rec_poly = rounded_poly([
        (-5.95, -0.96), (-9.28, -0.96), (-9.28, -3.96), (-6.05, -1.86)
    ], 0.10, 4)
    rec_l = prism('rec_l', rec_poly, -0.62, -0.22)
    rec_r = prism('rec_r', rec_poly, 0.22, 0.62)
    # Clean through-cutouts: horizontal upper sling slot + vertical rear sling slot
    h_slot = prism('h_slot', rounded_poly([
        (-7.95, -1.38), (-6.15, -1.38), (-6.15, -1.16), (-7.95, -1.16)
    ], 0.09, 4), -0.70, 0.70)
    v_slot = prism('v_slot', rounded_poly([
        (-9.08, -3.65), (-8.86, -3.65), (-8.86, -1.68), (-9.08, -1.68)
    ], 0.09, 4), -0.70, 0.70)
    boolean(lower, [rec_l, rec_r, h_slot, v_slot], 'DIFFERENCE')
    bevel(lower, 0.03, 2)
    objs.append(set_mat(lower, m_poly))

    # Forward nose lug with cross-pin hole (under front of tube)
    nose = prism('nose_lug', rounded_poly([
        (-2.95, -0.70), (-3.65, -0.70), (-3.65, -1.32), (-3.22, -1.32)
    ], 0.04, 4), -0.44, 0.44)
    n_hole = cyl_axis('n_hole', 'z', -0.55, 0.55, 0.09, -3.32, -1.04, 16)
    boolean(nose, n_hole, 'DIFFERENCE')
    objs.append(set_mat(nose, m_poly))

    # Sculpted angled adjustment latch lever + protruding vertical locking pin boss
    latch = prism('latch', rounded_poly([
        (-3.68, -0.82), (-5.20, -0.82), (-6.15, -1.85), (-5.92, -2.18),
        (-5.00, -1.38), (-3.68, -1.38)
    ], 0.08, 4), -0.42, 0.42)
    bevel(latch, 0.03, 2)
    objs.append(set_mat(latch, m_poly))
    l_pin = cyl_axis('l_pin', 'y', -1.82, -1.30, 0.16, -4.45, 0.0, 18)
    objs.append(set_mat(l_pin, m_poly))

    # Signature twin sloped waterproof battery storage tubes (max width ~2.25")
    for s in (-1, 1):
        tube = lathe_x_at('batt_tube', [
            (-9.42, 0.40), (-9.42, 0.42), (-3.45, 0.42), (-2.95, 0.24), (-2.95, 0.06)
        ], y0=-0.34, z0=s * 0.72, segs=28)
        objs.append(set_mat(tube, m_poly))
        plug = cyl_axis('plug', 'x', -9.56, -9.36, 0.36, -0.34, s * 0.72, 20)
        objs.append(set_mat(plug, m_rub))
        cheek = hull('cheek_' + ('r' if s > 0 else 'l'), [
            (-2.90, 0.66, s * 0.56), (-9.50, 0.66, s * 0.56),
            (-3.20, -0.05, s * 1.12), (-9.50, -0.05, s * 1.12),
            (-3.20, -0.68, s * 0.94), (-9.50, -0.68, s * 0.94),
            (-2.90, 0.66, s * 0.25), (-9.50, 0.66, s * 0.25),
        ])
        objs.append(set_mat(cheek, m_poly))

    # Vertical cushioned rubber buttpad (x=-9.56..-9.98)
    pad = prism('buttpad', rounded_poly([
        (-9.54, 0.70), (-9.98, 0.64), (-9.98, -4.32), (-9.54, -4.40)
    ], [0.02, 0.12, 0.16, 0.02], 5), -0.78, 0.78)
    bevel(pad, 0.04, 2)
    objs.append(set_mat(pad, m_rub))

    # Anti-rotation raised QD sling cup + steel insert
    qd_cup = cyl_axis('qd_cup', 'z', -0.58, 0.58, 0.34, -8.12, -2.08, 24)
    qd_in = cyl_axis('qd_in', 'z', -0.60, 0.60, 0.21, -8.12, -2.08, 20)
    qd_hole = cyl_axis('qd_h', 'z', -0.65, 0.65, 0.14, -8.12, -2.08, 18)
    qd_hole2 = cyl_axis('qd_h2', 'z', -0.65, 0.65, 0.14, -8.12, -2.08, 18)
    boolean(qd_cup, qd_hole, 'DIFFERENCE')
    boolean(qd_in, qd_hole2, 'DIFFERENCE')
    objs.append(set_mat(qd_cup, m_poly))
    objs.append(set_mat(qd_in, m_steel))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'stocks_b5_sopmod.glb'), objs)
    print('Built Stage 2 stocks_b5_sopmod.glb')

# ==============================================================================
# 7. B5 Systems Bravo Stock (L=7.20", front x=-2.55, top y=+0.714)
# Ref fix: open webbed lower triangle frame with horizontal upper & angled lower
# sling slots, angled front adjustment latch + locking pin, slimmer cheek weld,
# angled cushioned rubber buttpad, raised steel QD cup.
# ==============================================================================
def build_b5_bravo():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.055), 0.04, 0.62)
    m_rub = material('rubber', (0.025, 0.026, 0.028), 0.02, 0.85)
    m_steel = material('steel', (0.30, 0.31, 0.34), 0.82, 0.30)

    objs = []
    # Upper tube shroud (x=-2.55..-9.36, y=-0.70..+0.714)
    shroud = prism('bravo_shroud', rounded_poly([
        (-2.55, 0.56), (-2.68, 0.714), (-9.36, 0.714), (-9.28, -0.72), (-2.75, -0.72)
    ], [0.06, 0.08, 0.04, 0.04, 0.08], 5), -0.66, 0.66)
    bore = cyl_axis('bore', 'x', -2.40, -9.05, 0.59, 0.0, 0.0, 32)
    boolean(shroud, bore, 'DIFFERENCE')
    bevel(shroud, 0.04, 2)
    objs.append(set_mat(shroud, m_poly))

    # Open webbed lower triangle frame (matches bravo_00.jpg)
    tri_poly = rounded_poly([
        (-2.75, -0.68), (-9.30, -0.68), (-8.94, -4.30), (-8.52, -4.30),
        (-5.60, -2.05), (-3.85, -1.48), (-3.15, -1.48)
    ], [0.04, 0.04, 0.04, 0.12, 0.16, 0.08, 0.08], 5)
    lower = prism('bravo_lower', tri_poly, -0.52, 0.52)

    rec_poly = rounded_poly([
        (-6.00, -0.94), (-8.96, -0.94), (-8.68, -3.86), (-6.08, -1.86)
    ], 0.10, 4)
    rec_l = prism('rec_l', rec_poly, -0.60, -0.20)
    rec_r = prism('rec_r', rec_poly, 0.20, 0.60)
    # Horizontal upper sling slot + angled lower sling slot parallel to diagonal strut
    h_slot = prism('h_slot', rounded_poly([
        (-7.95, -1.36), (-6.40, -1.36), (-6.40, -1.14), (-7.95, -1.14)
    ], 0.09, 4), -0.68, 0.68)
    d_slot = prism('d_slot', rounded_poly([
        (-8.36, -3.65), (-8.18, -3.72), (-7.18, -2.76), (-7.36, -2.68)
    ], 0.08, 4), -0.68, 0.68)
    boolean(lower, [rec_l, rec_r, h_slot, d_slot], 'DIFFERENCE')
    bevel(lower, 0.03, 2)
    objs.append(set_mat(lower, m_poly))

    # Sculpted angled adjustment latch lever + locking pin boss
    latch = prism('latch', rounded_poly([
        (-4.05, -1.04), (-5.45, -1.04), (-6.45, -2.12), (-6.22, -2.42),
        (-5.25, -1.56), (-4.05, -1.56)
    ], 0.08, 4), -0.42, 0.42)
    bevel(latch, 0.03, 2)
    objs.append(set_mat(latch, m_poly))
    l_pin = cyl_axis('l_pin', 'y', -2.02, -1.48, 0.16, -4.65, 0.0, 18)
    objs.append(set_mat(l_pin, m_poly))

    # Slimmer SOPMOD-slope cheek weld (~1.82" max width, no battery tubes)
    for s in (-1, 1):
        cheek = hull('cheek_' + ('r' if s > 0 else 'l'), [
            (-2.85, 0.66, s * 0.54), (-9.28, 0.66, s * 0.54),
            (-3.05, -0.15, s * 0.91), (-9.22, -0.15, s * 0.91),
            (-3.05, -0.66, s * 0.72), (-9.20, -0.66, s * 0.72),
            (-2.85, 0.66, s * 0.25), (-9.28, 0.66, s * 0.25),
        ])
        objs.append(set_mat(cheek, m_poly))

    # Angled cushioned rubber buttpad (L=7.20" to x=-9.75)
    pad = prism('buttpad', rounded_poly([
        (-9.34, 0.70), (-9.75, 0.64), (-9.34, -4.22), (-8.92, -4.30)
    ], [0.02, 0.12, 0.16, 0.02], 5), -0.74, 0.74)
    bevel(pad, 0.04, 2)
    objs.append(set_mat(pad, m_rub))

    # Anti-rotation QD cup + steel insert
    qd_cup = cyl_axis('qd_cup', 'z', -0.56, 0.56, 0.34, -7.88, -1.96, 24)
    qd_in = cyl_axis('qd_in', 'z', -0.58, 0.58, 0.21, -7.88, -1.96, 20)
    qd_hole = cyl_axis('qd_h', 'z', -0.65, 0.65, 0.14, -7.88, -1.96, 18)
    qd_hole2 = cyl_axis('qd_h2', 'z', -0.65, 0.65, 0.14, -7.88, -1.96, 18)
    boolean(qd_cup, qd_hole, 'DIFFERENCE')
    boolean(qd_in, qd_hole2, 'DIFFERENCE')
    objs.append(set_mat(qd_cup, m_poly))
    objs.append(set_mat(qd_in, m_steel))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'stocks_b5_bravo.glb'), objs)
    print('Built Stage 2 stocks_b5_bravo.glb')

# ==============================================================================
# 8. B5 Systems Type 23 P-Grip (13 deg steep angle, chunkier profile, fuller
# palm swell, rounder extended beavertail, recessed stipple panels, y=0 top pad)
# ==============================================================================
def build_b5_p23():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.055), 0.04, 0.62)
    m_tex = material('gripTex', (0.032, 0.034, 0.037), 0.03, 0.88)

    objs = []
    # Matches pgrip_B5PGR-1122_02.jpg: chunkier front-to-back (~1.55" grip width),
    # rounder curved beavertail horn, fuller palm swell, steep 13 deg vertical angle,
    # top front kept x<=0.38 and top width <=0.96" for zero lower-receiver clipping.
    grip_poly = rounded_poly([
        (0.36, 0.0), (0.38, -0.52), (0.20, -0.82), (0.14, -1.15),
        (-0.46, -3.92), (-1.92, -3.68), (-1.66, -2.35), (-1.42, -1.10),
        (-1.32, -0.38), (-1.72, 0.18), (-1.58, 0.44), (-1.34, 0.34),
        (-1.02, 0.0)
    ], [0.03, 0.12, 0.14, 0.12, 0.12, 0.14, 0.22, 0.20, 0.12, 0.12, 0.10, 0.08, 0.05], 6)

    body = prism('p23_body', grip_poly, -0.60, 0.60)
    # Trim top slice (y > -0.20) to <= 0.96" wide so it seats inside lower tang cleanly
    tt_l = box_m('tt_l', -2.0, 0.60, -0.18, 0.90, -0.80, -0.47)
    tt_r = box_m('tt_r', -2.0, 0.60, -0.18, 0.90, 0.47, 0.80)
    boolean(body, [tt_l, tt_r], 'DIFFERENCE')
    bevel(body, 0.11, 3)
    objs.append(set_mat(body, m_poly))

    # Recessed side stipple panels (subtle inset look, no logos)
    tex_poly = rounded_poly([
        (-0.02, -1.12), (-0.52, -3.66), (-1.48, -3.48), (-1.08, -0.98)
    ], 0.08, 4)
    tex = prism('p23_tex', tex_poly, -0.615, 0.615)
    objs.append(set_mat(tex, m_tex))

    # Front strap texture strip
    f_tex = prism('p23_ftex', [
        (0.14, -1.25), (0.19, -1.25), (-0.39, -3.72), (-0.44, -3.72)
    ], -0.26, 0.26)
    objs.append(set_mat(f_tex, m_tex))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'grips_b5_p23.glb'), objs)
    print('Built Stage 2 grips_b5_p23.glb')

# ==============================================================================
# 9. SB Tactical SBA3 Pistol Brace (L=6.75", front x=-2.55, top y=+0.714)
# Ref fix: slimmer forward carbine tube body with stepped latch housing + QD cup,
# narrower front-to-back flexible rear arm cuff hanging straight down at rear,
# and VERTICAL nylon Velcro retention strap wrapped around the cuff!
# ==============================================================================
def build_sba3():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.055), 0.04, 0.60)
    m_rub = material('rubber', (0.030, 0.031, 0.034), 0.02, 0.84)
    m_strap = material('polyMatte', (0.020, 0.021, 0.023), 0.02, 0.92)
    m_steel = material('steel', (0.32, 0.33, 0.36), 0.82, 0.30)

    objs = []
    # Slimmer forward rigid polymer buffer-tube body (x=-2.55..-7.45, y=-0.62..+0.714)
    sleeve = prism('sba3_sleeve', rounded_poly([
        (-2.55, 0.56), (-2.68, 0.714), (-7.50, 0.714), (-7.50, -0.68),
        (-6.85, -0.68), (-6.40, -1.52), (-5.05, -1.52), (-4.75, -1.06),
        (-3.20, -1.06), (-2.55, -0.68)
    ], [0.06, 0.08, 0.06, 0.06, 0.08, 0.12, 0.10, 0.08, 0.08, 0.06], 5), -0.68, 0.68)
    bore = cyl_axis('bore', 'x', -2.40, -7.65, 0.59, 0.0, 0.0, 32)
    boolean(sleeve, bore, 'DIFFERENCE')
    bevel(sleeve, 0.04, 2)
    objs.append(set_mat(sleeve, m_poly))

    # Forward angled adjustment latch lever + pin boss (matches sba3_prod.jpg)
    latch = prism('sba3_latch', rounded_poly([
        (-3.25, -0.78), (-5.35, -0.78), (-5.35, -1.16), (-3.55, -1.16)
    ], 0.06, 4), -0.44, 0.44)
    bevel(latch, 0.025, 2)
    objs.append(set_mat(latch, m_poly))

    # Ambi steel QD socket tucked right behind the latch (x=-6.05, y=-1.14)
    qd = cyl_axis('qd', 'z', -0.72, 0.72, 0.24, -6.05, -1.14, 20)
    qd_h = cyl_axis('qd_h', 'z', -0.76, 0.76, 0.15, -6.05, -1.14, 18)
    boolean(qd, qd_h, 'DIFFERENCE')
    objs.append(set_mat(qd, m_steel))

    # Narrower front-to-back flexible rubberized rear arm cuff (x=-7.28..-9.30, y=+0.714..-4.10)
    cuff = prism('sba3_cuff', rounded_poly([
        (-7.28, 0.70), (-9.30, 0.68), (-9.15, -4.10), (-7.68, -4.10), (-7.28, -1.60)
    ], [0.06, 0.08, 0.12, 0.12, 0.10], 5), -0.94, 0.94)
    # Open center split between left & right flexible flaps + tube bore
    split_cut = box_m('split_cut', -9.45, -7.10, -4.30, -0.60, -0.48, 0.48)
    bore2 = cyl_axis('bore2', 'x', -7.10, -9.45, 0.59, 0.0, 0.0, 32)
    boolean(cuff, [split_cut, bore2], 'DIFFERENCE')
    bevel(cuff, 0.04, 2)
    objs.append(set_mat(cuff, m_rub))

    # Top strap loop bar (distinctive SBA3 raised top keeper)
    top_bar = box_m('top_bar', -9.12, -7.52, 0.68, 0.86, -0.84, 0.84)
    top_bar_c = box_m('top_bar_c', -9.00, -7.64, 0.70, 0.79, -0.95, 0.95)
    boolean(top_bar, top_bar_c, 'DIFFERENCE')
    objs.append(set_mat(top_bar, m_poly))

    # VERTICAL nylon Velcro retention strap wrapped around the rear arm cuff (matches sba3_prod.jpg!)
    strap = prism('sba3_strap', rounded_poly([
        (-7.62, 0.76), (-9.02, 0.76), (-8.94, -4.16), (-7.74, -4.16)
    ], 0.06, 4), -1.03, 1.03)
    strap_in = prism('strap_in', [
        (-7.50, 0.66), (-9.15, 0.66), (-9.05, -4.06), (-7.62, -4.06)
    ], -0.93, 0.93)
    boolean(strap, strap_in, 'DIFFERENCE')
    bevel(strap, 0.02, 2)
    objs.append(set_mat(strap, m_strap))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'stocks_sba3.glb'), objs)
    print('Built Stage 2 stocks_sba3.glb')

# ==============================================================================
# 10. LaRue Tactical MBT-2S Trigger (F.trig frame: trig (-0.54,-0.20), ham (+0.30,+0.12))
# Ref fix: broad, curved S7 steel hammer sweeping back right over the trigger bow
# (matching Primary Arms photo mbt_pa_LT-MBT-2S_02.jpg), wide flat-faced curved shoe.
# ==============================================================================
def build_mbt2s():
    reset()
    m_body = material('body', (0.14, 0.15, 0.16), 0.78, 0.34)
    m_shoe = material('shoe', (0.22, 0.23, 0.25), 0.85, 0.28)
    m_steel = material('steel', (0.30, 0.31, 0.33), 0.85, 0.30)
    m_spr = material('spring', (0.40, 0.41, 0.44), 0.88, 0.24)

    objs = []
    # Solid CNC S7 trigger body pivoting on (-0.54, -0.20)
    trig_body = prism('trig_body', rounded_poly([
        (-1.46, -0.22), (-1.22, 0.08), (-0.82, 0.12), (-0.28, 0.06),
        (0.06, -0.18), (-0.22, -0.44), (-0.82, -0.46), (-1.46, -0.38)
    ], 0.04, 4), -0.16, 0.16)
    t_pin_hole = cyl_axis('tph', 'z', -0.25, 0.25, 0.077, -0.54, -0.20, 18)
    boolean(trig_body, t_pin_hole, 'DIFFERENCE')
    bevel(trig_body, 0.015, 2)
    objs.append(set_mat(trig_body, m_body))

    # Wider flat-faced curved trigger shoe (w=0.33")
    shoe = prism('trig_shoe', rounded_poly([
        (-0.62, -0.38), (-0.32, -0.38), (-0.34, -0.82), (-0.18, -1.28),
        (-0.08, -1.46), (-0.32, -1.48), (-0.50, -1.16), (-0.64, -0.76)
    ], 0.03, 4), -0.165, 0.165)
    bevel(shoe, 0.015, 2)
    objs.append(set_mat(shoe, m_shoe))

    # Disconnector nestled above trigger body
    disco = prism('disco', rounded_poly([
        (-1.12, 0.06), (-0.40, 0.08), (-0.26, 0.40), (-0.64, 0.42), (-1.12, 0.24)
    ], 0.03, 4), -0.075, 0.075)
    objs.append(set_mat(disco, m_steel))

    # Broad, curved S7 steel hammer pivoting on (+0.30, +0.12) and sweeping back over trigger
    ham = prism('hammer', rounded_poly([
        (0.08, -0.08), (0.48, -0.06), (0.58, 0.34), (0.44, 0.78),
        (-0.18, 1.04), (-0.82, 1.06), (-0.88, 0.84), (-0.48, 0.66),
        (-0.42, 0.36), (-0.16, 0.34), (-0.08, 0.56), (0.14, 0.46)
    ], 0.05, 5), -0.15, 0.15)
    h_pin_hole = cyl_axis('hph', 'z', -0.25, 0.25, 0.077, 0.30, 0.12, 18)
    boolean(ham, h_pin_hole, 'DIFFERENCE')
    bevel(ham, 0.018, 2)
    objs.append(set_mat(ham, m_body))

    # Pin bosses + torsion spring coils
    for (px, py) in [(-0.54, -0.20), (0.30, 0.12)]:
        for s in (-1, 1):
            coil = cyl_axis('coil', 'z', s * 0.15, s * 0.24, 0.15, px, py, 18)
            objs.append(set_mat(coil, m_spr))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'fcg_mbt2s.glb'), objs)
    print('Built Stage 2 fcg_mbt2s.glb')

# ==============================================================================
# 11. Criterion CORE 16" Barrel (standalone ref GLB for compare sheet)
# ==============================================================================
def build_criterion_core16_ref():
    reset()
    m_phos = material('phosphate', (0.048, 0.050, 0.054), 0.56, 0.44)
    m_steel = material('steel', (0.55, 0.56, 0.58), 0.85, 0.28)
    m_hole = material('hole', (0.008, 0.008, 0.008), 0.0, 0.95)
    prof = [
        (0.0, 0.495), (1.02, 0.495), (1.05, 0.58), (1.18, 0.58), (1.20, 0.495),
        (1.55, 0.495), (1.60, 0.52), (2.40, 0.50), (3.10, 0.48),
        (4.50, 0.44), (6.50, 0.39), (8.95, 0.335),
        (9.00, 0.3125), (9.95, 0.3125), (10.02, 0.3125), (15.35, 0.3125),
        (15.38, 0.245), (16.00, 0.245), (16.00, 0.112), (15.60, 0.112), (15.60, 0.22)
    ]
    b = lathe_x('core16', prof, 48)
    set_mat(b, m_phos)
    # Alignment pin on barrel extension
    pin = cyl_axis('align_pin', 'y', 0.46, 0.58, 0.06, 0.88, 0.0, 14)
    set_mat(pin, m_steel)
    bore = cyl_axis('bore', 'x', 15.85, 16.01, 0.112, 0.0, 0.0, 20)
    set_mat(bore, m_hole)
    objs = finish_all([b, pin, bore])
    export_glb(os.path.join(OUT_DIR, 'barrel_criterion_core16.glb'), objs)
    print('Built Stage 2 barrel_criterion_core16.glb')

# ==============================================================================
# 12. Otter Creek Labs Polonium K (L=4.80", OD=1.625", HUB 1.375x24 + 1/2x28 DT)
# Ref fix: smoother CNC-welded tubeless body (subtle weld seams near front/rear
# matching polo_bp1.jpg), stepped rear taper + visible 6-sided HEX wrench flats
# on rear 1/2x28 HUB adapter, crisp recessed end cap with 2 opposing front lugs.
# ==============================================================================
def build_polonium_k():
    reset()
    m_tube = material('tube', (0.044, 0.046, 0.050), 0.56, 0.44)
    m_mnt = material('mount', (0.062, 0.064, 0.070), 0.68, 0.36)
    m_cap = material('cap', (0.048, 0.050, 0.054), 0.58, 0.42)
    m_bore = material('bore', (0.006, 0.006, 0.006), 0.0, 0.95)

    objs = []
    # Rear 1/2x28 HUB direct-thread adapter with visible hexagonal wrench flats (x=0..0.34)
    hex_nut = cyl_axis('pk_hex', 'x', 0.0, 0.30, 0.58, 0.0, 0.0, 6)
    bevel(hex_nut, 0.015, 2)
    objs.append(set_mat(hex_nut, m_mnt))
    mnt_collar = lathe_x('pk_collar', [
        (0.28, 0.54), (0.30, 0.72), (0.38, 0.76), (0.44, 0.76), (0.44, 0.30)
    ], 40)
    objs.append(set_mat(mnt_collar, m_mnt))

    # Smooth CNC-welded tubeless cylinder (OD=1.625", r=0.8125") with subtle weld seams
    # matching polo_bp1.jpg (smooth main body + 3 subtle bands near front cap)
    R = 0.8125
    prof = [(0.42, 0.76), (0.50, 0.80), (0.60, R)]
    for wx in (3.72, 4.10, 4.38):
        prof.extend([(wx - 0.025, R), (wx, R - 0.009), (wx + 0.025, R)])
    prof.extend([(4.64, R), (4.64, 0.60), (0.42, 0.60)])
    tube = lathe_x('pk_tube', prof, 48)
    objs.append(set_mat(tube, m_tube))

    # Crisp recessed stepped front end cap + opposing wrench/flash-hider lugs (matches polo_bp1.jpg)
    cap = lathe_x('pk_cap', [
        (4.62, R), (4.72, R), (4.78, R - 0.05), (4.80, 0.72),
        (4.80, 0.58), (4.73, 0.55), (4.73, 0.145), (4.62, 0.145)
    ], 48)
    objs.append(set_mat(cap, m_cap))
    # Two small raised flash-hider/wrench tabs on front cap lip
    for s in (-1, 1):
        lug = box_m('cap_lug', 4.74, 4.86, s * 0.24 - 0.08, s * 0.24 + 0.08, -0.10, 0.10)
        objs.append(set_mat(lug, m_cap))

    # Front & rear bore holes
    objs.append(set_mat(cyl_axis('fb', 'x', 4.65, 4.82, 0.142, 0.0, 0.0, 24), m_bore))
    objs.append(set_mat(cyl_axis('rb', 'x', -0.01, 0.32, 0.245, 0.0, 0.0, 24), m_bore))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'cans_polonium_k.glb'), objs)
    print('Built Stage 2 cans_polonium_k.glb')

build_exps()
build_t2()
build_acog()
build_romeo5()
build_b5_sopmod()
build_b5_bravo()
build_b5_p23()
build_sba3()
build_mbt2s()
build_criterion_core16_ref()
build_polonium_k()
print('ALL 11 STAGE 2 WAVE 1 MODELS BUILT!')
