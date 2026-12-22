"""Wave 1 (v42) Stage 1 ROUGH 3D mockups — 11 GLBs covering all 12 Wave 1 parts.
Silhouette + major sub-shapes only (Stage 1 shape review). No brand logos or trademark text.
Real-world inch frames matching BMG's existing app conventions:
  - Optics: origin = rail top (y=0) under optic/mount center, +x muzzle, +y up, +z right
  - Carbine stocks / SBA3: front edge at x=-2.55, tube axis y=0, closed top y=+0.714
  - Pistol grip (B5 Type 23): level top pad at y=0, front x<=0.40, top width <=1.0"
  - Trigger (LaRue MBT-2S): F.trig frame, trigger pin (-0.54,-0.20), hammer pin (+0.30,+0.12)
  - Suppressor (OCL Polonium K): x=0 rear face, x=4.80 front face, y=0 bore axis
  - Barrel (Criterion CORE 16" standalone ref): bolt face x=0, receiver face x=1.5, length 16"
Usage: blender -b --python blender/wave1_mock_v42.py -- <out_dir>
"""
import sys, os, math, bpy, bmesh
from mathutils import Vector, Matrix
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
    """Cylinder along axis ('x','y','z') from c0..c1 with radius r centered at (a_pos,b_pos)."""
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
# ==============================================================================
def build_exps():
    reset()
    m_ano = material('anoBlack', (0.045, 0.046, 0.050), 0.35, 0.42)
    m_ano2 = material('anoBlack2', (0.070, 0.072, 0.078), 0.40, 0.38)
    m_rub = material('rubber', (0.030, 0.031, 0.033), 0.05, 0.78)
    m_lens = material('lensCoat', (0.06, 0.16, 0.22), 0.10, 0.08, clearcoat=1.0)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # Integrated 7mm raised QD base (rail y=0..0.52)
    base = box_m('base', -1.65, 1.55, 0.0, 0.52, -0.64, 0.64)
    bevel(base, 0.04, 2)
    objs.append(set_mat(base, m_ano))

    # Left-side QD throw lever
    qd = prism('qd_lever', [(-0.85, 0.10), (0.45, 0.10), (0.55, 0.38), (-0.75, 0.38)], -0.86, -0.62)
    bevel(qd, 0.03, 2)
    objs.append(set_mat(qd, m_ano2))
    qd_pin = cyl_axis('qd_pin', 'z', -0.90, -0.60, 0.09, 0.30, 0.24, 16)
    objs.append(set_mat(qd_pin, m_steel))

    # Inner rear sight body + window frame
    inner = box_m('inner', -1.78, -0.10, 0.50, 2.52, -0.92, 0.92)
    bevel(inner, 0.08, 2)
    win_cut = box_m('win_cut', -1.95, 0.10, 1.15, 2.24, -0.68, 0.68)
    boolean(inner, win_cut, 'DIFFERENCE')
    objs.append(set_mat(inner, m_ano2))

    # Viewing glass inside window
    glass = box_m('glass', -1.02, -0.88, 1.17, 2.22, -0.66, 0.66)
    objs.append(set_mat(glass, m_lens))

    # Iconic outer protective aluminum hood (2.30" wide, 2.90" tall)
    hood_outer = prism('hood', rounded_poly([
        (-1.85, 0.50), (0.35, 0.50), (0.35, 1.48), (0.12, 2.90), (-1.70, 2.90), (-1.85, 2.55)
    ], [0.05, 0.05, 0.12, 0.22, 0.22, 0.10], 5), -1.15, 1.15)
    hood_cut = box_m('hood_cut', -2.05, 0.55, 0.68, 2.66, -0.96, 0.96)
    boolean(hood_outer, hood_cut, 'DIFFERENCE')
    bevel(hood_outer, 0.03, 2)
    objs.append(set_mat(hood_outer, m_ano))

    # Transverse CR123 battery compartment at front (x=+0.32..+1.90)
    batt_base = prism('batt_base', [(0.25, 0.50), (1.75, 0.50), (1.88, 0.95), (1.75, 1.48), (0.25, 1.48)], -0.98, 0.98)
    bevel(batt_base, 0.08, 2)
    objs.append(set_mat(batt_base, m_ano))
    batt_cyl = cyl_axis('batt_cyl', 'z', -1.06, 1.10, 0.46, 1.25, 1.12, 32)
    bevel(batt_cyl, 0.04, 2)
    objs.append(set_mat(batt_cyl, m_ano))
    batt_cap = cyl_axis('batt_cap', 'z', 1.06, 1.24, 0.38, 1.25, 1.12, 24)
    objs.append(set_mat(batt_cap, m_ano2))

    # Left-side control pad & buttons (EXPS side buttons)
    pad = box_m('btn_pad', -1.62, -0.78, 0.56, 1.18, -1.20, -1.10)
    bevel(pad, 0.02, 2)
    objs.append(set_mat(pad, m_rub))

    # Right-side windage/elevation adjuster dials
    for (bx, by) in [(-0.55, 0.85), (-1.15, 0.85)]:
        d = cyl_axis('dial', 'z', 0.90, 1.04, 0.14, bx, by, 18)
        objs.append(set_mat(d, m_steel))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_exps.glb'), objs)
    print('Built optics_exps.glb')

# ==============================================================================
# 3. Aimpoint Micro T-2 (w/ 39mm LRP QD Mount, optical axis y=1.535)
# ==============================================================================
def build_t2():
    reset()
    m_ano = material('anoBlack', (0.045, 0.046, 0.050), 0.38, 0.40)
    m_ano2 = material('anoBlack2', (0.075, 0.078, 0.084), 0.42, 0.36)
    m_rub = material('rubber', (0.028, 0.029, 0.031), 0.05, 0.80)
    m_lens = material('lensCoat', (0.14, 0.06, 0.05), 0.10, 0.08, clearcoat=1.0)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # LRP QD base (y=0..0.42) + 39mm spacer (y=0.42..0.98)
    base = box_m('lrp_base', -0.82, 0.82, 0.0, 0.42, -0.60, 0.60)
    bevel(base, 0.03, 2)
    objs.append(set_mat(base, m_ano))
    lever = box_m('lrp_lever', -0.58, 0.58, 0.08, 0.36, -0.82, -0.58)
    bevel(lever, 0.03, 2)
    objs.append(set_mat(lever, m_ano2))

    spacer = prism('spacer', [(-0.70, 0.42), (0.70, 0.42), (0.62, 0.98), (-0.62, 0.98)], -0.46, 0.46)
    bevel(spacer, 0.03, 2)
    objs.append(set_mat(spacer, m_ano2))

    # Micro T-2 optic body centered at y=1.535, L=3.1" (-1.55..+1.55)
    body = lathe_x_at('t2_body', [
        (-1.42, 0.58), (-1.42, 0.46), (-1.30, 0.46), (-1.30, 0.56),
        (-1.10, 0.58), (-0.95, 0.55), (0.85, 0.55), (1.05, 0.62),
        (1.42, 0.62), (1.42, 0.48), (1.28, 0.48), (1.28, 0.58)
    ], y0=1.535, z0=0.0, segs=36)
    objs.append(set_mat(body, m_ano))

    # Lower saddle connecting body to spacer
    saddle = box_m('saddle', -0.78, 0.78, 0.96, 1.30, -0.48, 0.48)
    bevel(saddle, 0.03, 2)
    objs.append(set_mat(saddle, m_ano))

    # Distinctive T-2 turret protection ridges (top + right)
    top_r1 = box_m('top_ridge_f', 0.36, 0.54, 1.98, 2.28, -0.28, 0.28)
    top_r2 = box_m('top_ridge_r', -0.22, -0.04, 1.98, 2.28, -0.28, 0.28)
    for o in (top_r1, top_r2):
        bevel(o, 0.02, 2); objs.append(set_mat(o, m_ano))
    top_turret = cyl_axis('top_turret', 'y', 2.02, 2.26, 0.19, 0.15, 0.0, 20)
    objs.append(set_mat(top_turret, m_ano2))

    # Right-side windage turret & protection ridges
    rt_r1 = box_m('rt_ridge_f', 0.36, 0.54, 1.28, 1.78, 0.48, 0.78)
    rt_r2 = box_m('rt_ridge_r', -0.22, -0.04, 1.28, 1.78, 0.48, 0.78)
    for o in (rt_r1, rt_r2):
        bevel(o, 0.02, 2); objs.append(set_mat(o, m_ano))
    rt_turret = cyl_axis('rt_turret', 'z', 0.50, 0.76, 0.19, 0.15, 1.535, 20)
    objs.append(set_mat(rt_turret, m_ano2))

    # Right-rear 12-position rotary rheostat dial
    rheo = cyl_axis('rheo', 'z', 0.42, 0.90, 0.34, -0.68, 1.66, 24)
    bevel(rheo, 0.03, 2)
    objs.append(set_mat(rheo, m_ano2))

    # Front & rear hollow rubber flip-up cover rings + recessed lenses
    for x in (-1.44, 1.44):
        ring = lathe_x_at('cov_ring', [
            (x - 0.12, 0.65), (x + 0.12, 0.65), (x + 0.12, 0.50), (x - 0.12, 0.50)
        ], y0=1.535, z0=0.0, segs=32)
        objs.append(set_mat(ring, m_rub))
    f_lens = cyl_axis('f_lens', 'x', 1.24, 1.32, 0.47, 1.535, 0.0, 28)
    r_lens = cyl_axis('r_lens', 'x', -1.32, -1.24, 0.45, 1.535, 0.0, 28)
    objs.append(set_mat(f_lens, m_lens))
    objs.append(set_mat(r_lens, m_lens))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_t2.glb'), objs)
    print('Built optics_t2.glb')

# ==============================================================================
# 4. Trijicon ACOG TA31F 4x32 (w/ TA51 Flattop Mount, L=5.8", axis y=1.535)
# ==============================================================================
def build_acog():
    reset()
    m_ano = material('anoBlack', (0.042, 0.044, 0.048), 0.35, 0.44)
    m_ano2 = material('anoBlack2', (0.072, 0.074, 0.080), 0.40, 0.38)
    m_ember = material('ember', (0.85, 0.14, 0.04), 0.05, 0.18, clearcoat=1.0)
    m_lens = material('lensCoat', (0.05, 0.15, 0.22), 0.10, 0.08, clearcoat=1.0)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # TA51 Flattop Picatinny Mount (y=0..0.78)
    ta51 = prism('ta51', [(-1.45, 0.0), (1.15, 0.0), (1.15, 0.48), (0.85, 0.78), (-1.15, 0.78), (-1.45, 0.48)], -0.58, 0.58)
    bevel(ta51, 0.03, 2)
    objs.append(set_mat(ta51, m_ano2))
    # Twin left-side thumbscrews
    for tx in (-0.88, 0.58):
        ts = cyl_axis('thumbscrew', 'z', -0.92, -0.56, 0.25, tx, 0.24, 20)
        bevel(ts, 0.02, 2)
        objs.append(set_mat(ts, m_ano))

    # Main forged ACOG tube/bells centered at y=1.535, L=5.8" (-2.90..+2.90)
    body = lathe_x_at('acog_body', [
        (-2.90, 0.72), (-2.90, 0.56), (-2.75, 0.56), (-2.75, 0.72),
        (-2.35, 0.74), (-1.70, 0.58), (-1.20, 0.56), (0.65, 0.58),
        (1.40, 0.68), (2.35, 0.80), (2.90, 0.80), (2.90, 0.64), (2.68, 0.64), (2.68, 0.76)
    ], y0=1.535, z0=0.0, segs=40)
    objs.append(set_mat(body, m_ano))

    # Forged central prism housing boss & mount lug
    prism_core = prism('prism_core', [
        (-1.25, 0.76), (0.85, 0.76), (0.95, 1.98), (0.45, 2.24), (-0.95, 2.24), (-1.35, 1.92)
    ], -0.62, 0.62)
    bevel(prism_core, 0.06, 2)
    objs.append(set_mat(prism_core, m_ano))

    # Signature top fiber-optic light collector tube + protective ears
    fo_tube = cyl_axis('fo_tube', 'x', 0.05, 2.20, 0.13, 2.34, 0.0, 20)
    objs.append(set_mat(fo_tube, m_ember))
    fo_rear = box_m('fo_rear', -0.15, 0.12, 2.10, 2.52, -0.22, 0.22)
    fo_front = box_m('fo_front', 2.12, 2.35, 2.22, 2.50, -0.22, 0.22)
    for o in (fo_rear, fo_front):
        bevel(o, 0.02, 2); objs.append(set_mat(o, m_ano))

    # Top & right capped turrets
    t_top = cyl_axis('turret_top', 'y', 2.15, 2.52, 0.24, -0.58, 0.0, 22)
    t_rt = cyl_axis('turret_rt', 'z', 0.56, 0.96, 0.24, -0.58, 1.535, 22)
    objs.append(set_mat(t_top, m_ano2))
    objs.append(set_mat(t_rt, m_ano2))

    # Objective & ocular lenses
    f_lens = cyl_axis('f_lens', 'x', 2.62, 2.72, 0.63, 1.535, 0.0, 32)
    r_lens = cyl_axis('r_lens', 'x', -2.80, -2.70, 0.55, 1.535, 0.0, 32)
    objs.append(set_mat(f_lens, m_lens))
    objs.append(set_mat(r_lens, m_lens))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_acog_ta31.glb'), objs)
    print('Built optics_acog_ta31.glb')

# ==============================================================================
# 5. Sig Sauer ROMEO5 (1x20mm, 2 MOA, w/ 1.41" Skeletonized M1913 Riser)
# ==============================================================================
def build_romeo5():
    reset()
    m_ano = material('anoBlack', (0.045, 0.046, 0.050), 0.35, 0.42)
    m_ano2 = material('anoBlack2', (0.078, 0.080, 0.086), 0.42, 0.36)
    m_rub = material('rubber', (0.028, 0.029, 0.031), 0.05, 0.80)
    m_lens = material('lensCoat', (0.14, 0.05, 0.04), 0.10, 0.08, clearcoat=1.0)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # Skeletonized angled M1913 riser (y=0..0.88)
    riser = prism('riser', [(-0.80, 0.0), (0.80, 0.0), (0.68, 0.88), (-0.68, 0.88)], -0.52, 0.52)
    riser_cut = prism('riser_cut', [(-0.44, 0.26), (0.44, 0.26), (0.32, 0.72), (-0.32, 0.72)], -0.65, 0.65)
    boolean(riser, riser_cut, 'DIFFERENCE')
    bevel(riser, 0.025, 2)
    objs.append(set_mat(riser, m_ano2))

    # Clamp cross-bolt on right side
    bolt = cyl_axis('bolt', 'z', 0.48, 0.68, 0.14, 0.0, 0.16, 16)
    objs.append(set_mat(bolt, m_steel))

    # Compact cylindrical 20mm body at y=1.41, L=2.47" (-1.235..+1.235)
    body = lathe_x_at('r5_body', [
        (-1.235, 0.59), (-1.235, 0.45), (-1.12, 0.45), (-1.12, 0.56),
        (-0.95, 0.58), (-0.82, 0.54), (0.82, 0.54), (0.98, 0.60),
        (1.235, 0.60), (1.235, 0.47), (1.12, 0.47), (1.12, 0.57)
    ], y0=1.41, z0=0.0, segs=36)
    objs.append(set_mat(body, m_ano))

    # Lower saddle
    saddle = box_m('r5_saddle', -0.64, 0.64, 0.86, 1.18, -0.44, 0.44)
    bevel(saddle, 0.025, 2)
    objs.append(set_mat(saddle, m_ano))

    # Top rubberized +/- button pad
    pad = box_m('r5_pad', -0.34, 0.34, 1.92, 2.06, -0.24, 0.24)
    bevel(pad, 0.02, 2)
    objs.append(set_mat(pad, m_rub))

    # Right-side CR2032 battery cap
    bcap = cyl_axis('r5_bcap', 'z', 0.44, 0.78, 0.34, 0.22, 1.41, 24)
    bevel(bcap, 0.025, 2)
    objs.append(set_mat(bcap, m_ano2))

    # Low-profile recessed turrets
    t_top = cyl_axis('t_top', 'y', 1.90, 2.04, 0.14, 0.58, 0.0, 18)
    t_rt = cyl_axis('t_rt', 'z', 0.48, 0.64, 0.14, -0.52, 1.41, 18)
    objs.append(set_mat(t_top, m_ano2))
    objs.append(set_mat(t_rt, m_ano2))

    # Lenses
    objs.append(set_mat(cyl_axis('fl', 'x', 1.08, 1.15, 0.46, 1.41, 0.0, 28), m_lens))
    objs.append(set_mat(cyl_axis('rl', 'x', -1.15, -1.08, 0.44, 1.41, 0.0, 28), m_lens))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'optics_romeo5.glb'), objs)
    print('Built optics_romeo5.glb')

# ==============================================================================
# 6. B5 Systems Enhanced SOPMOD Stock (L=7.43", front x=-2.55, top y=+0.714)
# ==============================================================================
def build_b5_sopmod():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.054), 0.04, 0.62)
    m_rub = material('rubber', (0.026, 0.027, 0.029), 0.02, 0.85)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # Main stock side silhouette (x=-2.55..-9.56, y=+0.714..-4.40)
    body = prism('sopmod_body', rounded_poly([
        (-2.55, 0.56), (-2.68, 0.714), (-9.56, 0.714), (-9.56, -4.38),
        (-9.15, -4.38), (-5.20, -1.78), (-3.15, -1.62), (-2.55, -0.82)
    ], [0.06, 0.08, 0.04, 0.04, 0.14, 0.22, 0.12, 0.08], 5), -0.68, 0.68)

    # Cut buffer tube bore + lower sling slot
    bore = cyl_axis('bore', 'x', -2.40, -9.20, 0.59, 0.0, 0.0, 32)
    sling_cut = box_m('sling_cut', -8.65, -7.15, -3.55, -3.05, -0.90, 0.90)
    latch_rec = box_m('latch_rec', -4.95, -3.35, -1.55, -1.05, -0.85, 0.85)
    boolean(body, [bore, sling_cut, latch_rec], 'DIFFERENCE')
    bevel(body, 0.05, 2)
    objs.append(set_mat(body, m_poly))

    # Recessed adjustment latch lever
    latch = prism('latch', [(-4.85, -1.10), (-3.45, -1.10), (-3.45, -1.50), (-4.70, -1.50)], -0.42, 0.42)
    bevel(latch, 0.03, 2)
    objs.append(set_mat(latch, m_poly))

    # Signature twin angled waterproof battery storage tubes (max width ~2.25")
    for s in (-1, 1):
        tube = lathe_x_at('batt_tube', [
            (-9.42, 0.36), (-9.42, 0.38), (-3.65, 0.38), (-3.10, 0.22), (-3.10, 0.05)
        ], y0=-0.42, z0=s * 0.76, segs=24)
        objs.append(set_mat(tube, m_poly))
        plug = cyl_axis('plug', 'x', -9.56, -9.38, 0.34, -0.42, s * 0.76, 20)
        objs.append(set_mat(plug, m_rub))
        # Upper cheek-weld fairing blending tube into top spine
        fair = prism('cheek_fair', [(-3.20, 0.52), (-9.45, 0.52), (-9.45, -0.42), (-3.45, -0.42)],
                     0.0 if s > 0 else -0.96, 0.96 if s > 0 else 0.0, draft=-0.22 if s > 0 else 0.22, yref=0.52)
        # Keep simple clean wedge prism for Stage 1
        bpy.data.objects.remove(fair)
        cheek = hull('cheek_' + ('r' if s > 0 else 'l'), [
            (-3.25, 0.62, s * 0.58), (-9.48, 0.62, s * 0.58),
            (-3.50, -0.15, s * 1.08), (-9.48, -0.15, s * 1.08),
            (-3.50, -0.68, s * 0.95), (-9.48, -0.68, s * 0.95),
            (-3.25, 0.62, s * 0.25), (-9.48, 0.62, s * 0.25),
        ])
        objs.append(set_mat(cheek, m_poly))

    # Vertical cushioned rubber buttpad (x=-9.56..-9.98)
    pad = prism('buttpad', rounded_poly([
        (-9.55, 0.70), (-9.98, 0.64), (-9.98, -4.34), (-9.55, -4.40)
    ], [0.02, 0.10, 0.14, 0.02], 5), -0.76, 0.76)
    bevel(pad, 0.04, 2)
    objs.append(set_mat(pad, m_rub))

    # Anti-rotation QD sling socket
    qd = cyl_axis('qd', 'z', -0.74, 0.74, 0.22, -7.85, -1.55, 20)
    objs.append(set_mat(qd, m_steel))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'stocks_b5_sopmod.glb'), objs)
    print('Built stocks_b5_sopmod.glb')

# ==============================================================================
# 7. B5 Systems Bravo Stock (L=7.20", front x=-2.55, top y=+0.714)
# ==============================================================================
def build_b5_bravo():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.054), 0.04, 0.62)
    m_rub = material('rubber', (0.026, 0.027, 0.029), 0.02, 0.85)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # Slimmer SOPMOD-slope silhouette with angled buttpad (rear top -9.35, bottom -8.98)
    body = prism('bravo_body', rounded_poly([
        (-2.55, 0.56), (-2.68, 0.714), (-9.36, 0.714), (-8.96, -4.28),
        (-8.55, -4.28), (-5.05, -1.72), (-3.10, -1.56), (-2.55, -0.82)
    ], [0.06, 0.08, 0.04, 0.04, 0.14, 0.22, 0.12, 0.08], 5), -0.64, 0.64)

    bore = cyl_axis('bore', 'x', -2.40, -9.05, 0.59, 0.0, 0.0, 32)
    sling_cut = box_m('sling_cut', -8.15, -6.75, -3.45, -2.95, -0.85, 0.85)
    latch_rec = box_m('latch_rec', -4.85, -3.30, -1.50, -1.02, -0.80, 0.80)
    boolean(body, [bore, sling_cut, latch_rec], 'DIFFERENCE')
    bevel(body, 0.05, 2)
    objs.append(set_mat(body, m_poly))

    # Recessed latch
    latch = prism('latch', [(-4.75, -1.06), (-3.40, -1.06), (-3.40, -1.45), (-4.60, -1.45)], -0.40, 0.40)
    bevel(latch, 0.03, 2)
    objs.append(set_mat(latch, m_poly))

    # Slimmer sloped cheek-weld flare (max width ~1.82", no battery tubes)
    for s in (-1, 1):
        cheek = hull('cheek_' + ('r' if s > 0 else 'l'), [
            (-3.10, 0.64, s * 0.54), (-9.28, 0.64, s * 0.54),
            (-3.35, -0.18, s * 0.91), (-9.15, -0.18, s * 0.91),
            (-3.35, -0.62, s * 0.72), (-9.10, -0.62, s * 0.72),
            (-3.10, 0.64, s * 0.25), (-9.28, 0.64, s * 0.25),
        ])
        objs.append(set_mat(cheek, m_poly))

    # Angled cushioned rubber buttpad (overall L=7.20" to x=-9.75)
    pad = prism('buttpad', rounded_poly([
        (-9.34, 0.70), (-9.75, 0.64), (-9.34, -4.22), (-8.94, -4.28)
    ], [0.02, 0.10, 0.14, 0.02], 5), -0.72, 0.72)
    bevel(pad, 0.04, 2)
    objs.append(set_mat(pad, m_rub))

    # Steel QD socket
    qd = cyl_axis('qd', 'z', -0.70, 0.70, 0.22, -7.60, -1.48, 20)
    objs.append(set_mat(qd, m_steel))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'stocks_b5_bravo.glb'), objs)
    print('Built stocks_b5_bravo.glb')

# ==============================================================================
# 8. B5 Systems Type 23 P-Grip (13 deg steep angle, extended beavertail, y=0 pad)
# ==============================================================================
def build_b5_p23():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.054), 0.04, 0.62)
    m_tex = material('gripTex', (0.036, 0.038, 0.041), 0.03, 0.85)

    objs = []
    # 13 deg grip angle: tan(13 deg) = 0.231 per inch of drop
    # Top pad at y=0, front x<=0.38 (behind trigger guard ears)
    # Extended beavertail tang sweeping up to (-1.52, +0.62)
    grip_poly = rounded_poly([
        (0.36, 0.0), (0.38, -0.35), (0.26, -0.95),
        (-0.34, -3.88), (-1.52, -3.98), (-1.42, -3.35),
        (-1.12, -1.75), (-1.04, -0.55), (-1.52, 0.42), (-1.42, 0.62),
        (-0.82, 0.02)
    ], [0.04, 0.10, 0.16, 0.14, 0.12, 0.18, 0.30, 0.25, 0.16, 0.08, 0.08], 5)

    # Lower main grip body (1.14" wide)
    body = prism('p23_body', grip_poly, -0.57, 0.57)
    # Narrow top slice (y > -0.25) to <= 0.96" wide so it seats cleanly inside lower
    top_trim_l = box_m('tt_l', -1.80, 0.60, -0.18, 0.80, -0.80, -0.47)
    top_trim_r = box_m('tt_r', -1.80, 0.60, -0.18, 0.80, 0.47, 0.80)
    boolean(body, [top_trim_l, top_trim_r], 'DIFFERENCE')
    bevel(body, 0.10, 3)
    objs.append(set_mat(body, m_poly))

    # Side stippled texture panels
    tex_poly = rounded_poly([
        (0.14, -1.10), (-0.32, -3.55), (-1.18, -3.62), (-0.88, -1.05)
    ], [0.10, 0.10, 0.10, 0.10], 4)
    tex = prism('p23_tex', tex_poly, -0.59, 0.59)
    objs.append(set_mat(tex, m_tex))

    finish_all(objs)
    export_glb(os.path.join(OUT_DIR, 'grips_b5_p23.glb'), objs)
    print('Built grips_b5_p23.glb')

# ==============================================================================
# 9. SB Tactical SBA3 Pistol Stabilizing Brace (L=6.75", front x=-2.55, top y=+0.714)
# ==============================================================================
def build_sba3():
    reset()
    m_poly = material('polymer', (0.048, 0.050, 0.054), 0.04, 0.60)
    m_rub = material('rubber', (0.032, 0.033, 0.036), 0.02, 0.84)
    m_strap = material('polyMatte', (0.022, 0.023, 0.025), 0.02, 0.90)
    m_steel = material('steel', (0.28, 0.29, 0.31), 0.80, 0.32)

    objs = []
    # Rigid upper polymer sleeve over buffer tube (x=-2.55..-7.60)