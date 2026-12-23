"""Wave 2 (v43) STAGE 1 ROUGH 3D SHAPES — 9 Optics:
  Sheet 1: optics_g33, optics_g45, optics_aems, optics_romeo4t
  Sheet 2: optics_slx1x, optics_slx3x
  Sheet 3: optics_credo16, optics_nx8, optics_atacr18

Frame: BMG inch frame (+x muzzle, +y up, +z right).
- Mounted optics (g33, g45, aems, romeo4t, slx1x, slx3x): origin (0,0,0) = rail top under mount center.
- LPVOs (credo16, nx8, atacr18): NO scope mount; optical axis at y=0, x=0 at scope midpoint (-L/2 rear, +L/2 front).
No brand logos or trademark text on any mesh.
Usage: blender -b --python blender/wave2_optics_rough_v43.py -- <out_dir> [part_names...]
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

def lathe_x_at(name, prof, y0=0.0, z0=0.0, segs=40):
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

def chamfer_oct_sec(hw, hh, ch, yc=0.0, zc=0.0):
    return [
        (zc + hw - ch, yc + hh), (zc + hw, yc + hh - ch),
        (zc + hw, yc - hh + ch), (zc + hw - ch, yc - hh),
        (zc - hw + ch, yc - hh), (zc - hw, yc - hh + ch),
        (zc - hw, yc + hh - ch), (zc - hw + ch, yc + hh),
    ]

def hex_prism_z(name, cx, cy, z0, z1, r):
    pts = [(cx + r * math.cos(math.radians(60 * i + 30)), cy + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    return prism(name, pts, z0, z1)

def save_part(filename, parts):
    p = os.path.join(OUT_DIR, filename)
    export_glb(p, parts)
    print(f'Built {filename} ({sum(tris(o) for o in parts)} tris)')


# ==============================================================================
# SHARED EOTECH STS FLIP-TO-SIDE MOUNT (used by G33 & G45)
# Aligned under front objective block (x = -0.35 .. +0.95), rail top y = 0.0
# Optical centerline y = 1.69" (lower-1/3 EXPS height with 7mm spacer)
# ==============================================================================
def build_sts_mount(ms, x0=-0.25, x1=1.08, y_top=1.08):
    out = []
    xc = 0.5 * (x0 + x1)
    # 1. Lower Picatinny QD base block (y=-0.16..+0.44)
    base_poly = [
        (x0, -0.16), (x1, -0.16), (x1, 0.38), (x1 - 0.08, 0.44),
        (x0 + 0.08, 0.44), (x0, 0.38)
    ]
    out.append(fin(prism('sts_base', base_poly, -0.48, 0.48), ms['anoBlack'], 0.02, 1))
    # Right-side clamp jaw
    out.append(fin(box('sts_jaw', x0 + 0.04, x1 - 0.04, -0.14, 0.24, 0.42, 0.56), ms['anoBlack2'], 0.02, 1))
    # Rear-extending QD throw lever on left side (x0-0.95 .. x0+0.65)
    lev_poly = [
        (x0 + 0.65, 0.02), (x0 + 0.65, 0.34), (x0 + 0.10, 0.32),
        (x0 - 0.88, 0.28), (x0 - 0.94, 0.22), (x0 - 0.94, 0.06), (x0 - 0.84, 0.02)
    ]
    out.append(fin(prism('sts_qd_lever', lev_poly, -0.60, -0.42), ms['anoBlack2'], 0.02, 1))
    out.append(fin(cyl('sts_qd_pin', (x0 + 0.52, 0.18, -0.52), 'y', 0.10, 0.34, 16), ms['steel'], 0.01, 1))

    # 2. Articulated flip-to-side hinge block (visible gap at front/rear, pivot on right +z)
    out.append(fin(box('sts_hinge_lo', x0 + 0.06, x1 - 0.06, 0.44, 0.62, -0.44, 0.46), ms['anoBlack2'], 0.02, 1))
    out.append(fin(cyl('sts_hinge_cyl', (xc, 0.60, 0.48), 'x', 0.16, (x1 - x0) - 0.10, 20), ms['anoBlack'], 0.02, 1))

    # 3. 7mm riser spacer (y=0.64..0.90) + upper magnifier cradle (y=0.90..y_top)
    out.append(fin(box('sts_spacer', x0 + 0.08, x1 - 0.08, 0.64, 0.90, -0.42, 0.42), ms['anoBlack2'], 0.02, 1))
    out.append(fin(box('sts_cradle', x0 - 0.02, x1 + 0.04, 0.90, y_top, -0.46, 0.46), ms['anoBlack'], 0.02, 1))
    return out


# ==============================================================================
# 1. EOTECH G33 3x Magnifier on STS Mount (optics_g33.glb)
# Published: 4.0" L x 2.2" W x 3.3" H; centerline y=1.69"
# Traced directly from g33_1.webp: front at x=+1.16, rear at x=-2.84 (total 4.00")
# STS mount directly under front objective (x=-0.16..+1.14)!
# ==============================================================================
def build_g33():
    reset(); ms = make_mats(); parts = []
    yc = 1.69

    # STS mount aligned flush under front objective block
    parts += build_sts_mount(ms, x0=-0.16, x1=1.14, y_top=1.10)

    # 1. Main cylindrical hollow optical body (lathe along X from front x=+1.16 to rear x=-2.84 = 4.00" L)
    # Front objective bore hollow to x=+0.92, rear ocular bore hollow to x=-2.62
    body_prof = [
        # Front hollow bore
        (0.92, 0.0), (0.92, 0.46), (1.16, 0.46), (1.16, 0.60), (1.10, 0.64),
        # Front objective cylinder (sits inside front flat-sided shroud)
        (0.05, 0.64),
        # Central turret collar step-up (widest part, D ≈ 1.48")
        (-0.04, 0.74), (-0.78, 0.74),
        # Slight step down to mid-rear armored barrel
        (-0.88, 0.70), (-1.94, 0.70),
        # Rear step down to narrower ocular neck & ribbed diopter focus ring
        (-2.02, 0.60), (-2.24, 0.60),
        (-2.28, 0.64), (-2.64, 0.64),
        (-2.72, 0.58), (-2.84, 0.55),
        # Rear hollow bore
        (-2.84, 0.46), (-2.62, 0.46), (-2.62, 0.0)
    ]
    parts.append(fin(lathe_x_at('g33_barrel', body_prof, yc, 0.0, 40), ms['rubber']))

    # Front & rear lenses clearly visible inside hollow bores
    parts.append(fin(cyl('g33_obj_lens', (0.94, yc, 0.0), 'x', 0.45, 0.03, 28), ms['lensCoat']))
    parts.append(fin(cyl('g33_ocu_lens', (-2.64, yc, 0.0), 'x', 0.45, 0.03, 28), ms['glass']))

    # 2. Front flat-sided objective mounting shroud (iconic boxy front block right over STS mount!)
    # Hollowed around the cylinder by using side/bottom cheek blocks so front circular lens stays open!
    shroud = box('g33_front_shroud', -0.06, 1.12, yc - 0.68, yc + 0.56, -0.66, 0.66)
    boolean(shroud, cyl('g33_shroud_bore', (0.55, yc, 0.0), 'x', 0.52, 1.50, 32), 'DIFFERENCE')
    parts.append(fin(shroud, ms['anoBlack'], 0.04, 1))

    # 3. Signature G33 horizontal rubber armor ribs on mid-rear barrel (x=-1.92..-0.86)
    for sgn in (-1, 1):
        for dy in (-0.28, 0.28):
            parts.append(fin(box(f'g33_rib_{sgn}_{dy}', -1.90, -0.88, yc + dy - 0.08, yc + dy + 0.08,
                                 sgn * 0.64, sgn * 0.74), ms['rubber'], 0.025, 1))

    # 4. Prominent top elevation turret & right-side windage turret (at x=-0.36, middle of turret collar)
    parts.append(fin(cyl('g33_el_boss', (-0.36, yc + 0.72, 0.0), 'y', 0.30, 0.22, 24), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('g33_el_cap',  (-0.36, yc + 0.90, 0.0), 'y', 0.28, 0.16, 24), ms['knurlBlack'], 0.025, 1))
    parts.append(fin(cyl('g33_wd_boss', (-0.36, yc, 0.72), 'z', 0.30, 0.22, 24), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('g33_wd_cap',  (-0.36, yc, 0.90), 'z', 0.28, 0.16, 24), ms['knurlBlack'], 0.025, 1))

    # Diopter ring grip collar accent
    diop_prof = [(-2.26, 0.62), (-2.28, 0.67), (-2.62, 0.67), (-2.64, 0.62)]
    parts.append(fin(lathe_x_at('g33_diop', diop_prof, yc, 0.0, 32), ms['serrBlack']))

    save_part('optics_g33.glb', parts)


# ==============================================================================
# 2. EOTECH G45 5x Magnifier on STS Mount (optics_g45.glb)
# Published: 3.9" L x 2.3" W x 3.3" H; centerline y=1.69"
# Traced directly from g45_1.webp: front at x=+1.15, rear at x=-2.75 (total 3.90")
# Chunkier rear barrel, recessed elevation turret further back, stubby wide diopter ring!
# ==============================================================================
def build_g45():
    reset(); ms = make_mats(); parts = []
    yc = 1.69

    # STS mount aligned flush under front objective block
    parts += build_sts_mount(ms, x0=-0.15, x1=1.12, y_top=1.06)

    # 1. Main hollow cylindrical optical body (x=+1.15 front to x=-2.75 rear = 3.90" L)
    # Notice vs G33: G45 flares LARGER toward the rear (r=0.80" vs G33's 0.70") and ends in a stubby wide diopter!
    body_prof = [
        # Front hollow bore
        (0.90, 0.0), (0.90, 0.46), (1.15, 0.46), (1.15, 0.64), (1.08, 0.68),
        # Front objective section
        (0.18, 0.68),
        # Stepped shoulder up to chunky mid/rear G45 body
        (0.06, 0.77), (-0.42, 0.77),
        (-0.52, 0.81), (-2.30, 0.81),
        # Stubby wide rear diopter ring (signature G45 rear!)
        (-2.36, 0.75), (-2.44, 0.75),
        (-2.46, 0.78), (-2.70, 0.78), (-2.75, 0.72),
        # Rear hollow bore
        (-2.75, 0.52), (-2.56, 0.52), (-2.56, 0.0)
    ]
    parts.append(fin(lathe_x_at('g45_barrel', body_prof, yc, 0.0, 40), ms['rubber']))

    # Front & rear lenses
    parts.append(fin(cyl('g45_obj_lens', (0.92, yc, 0.0), 'x', 0.45, 0.03, 28), ms['lensCoat']))
    parts.append(fin(cyl('g45_ocu_lens', (-2.58, yc, 0.0), 'x', 0.51, 0.03, 28), ms['glass']))

    # 2. Front flat-sided objective mounting shroud (hollowed around objective bore)
    shroud = box('g45_front_shroud', 0.06, 1.10, yc - 0.72, yc + 0.60, -0.70, 0.70)
    boolean(shroud, cyl('g45_shroud_bore', (0.58, yc, 0.0), 'x', 0.54, 1.40, 32), 'DIFFERENCE')
    parts.append(fin(shroud, ms['anoBlack'], 0.04, 1))

    # Subtle faceted side armor panels on chunky rear body (gives G45 its sleek flat-cheeked look)
    for sgn in (-1, 1):
        parts.append(fin(box(f'g45_cheek_{sgn}', -2.22, -0.58, yc - 0.42, yc + 0.42,
                             sgn * 0.76, sgn * 0.84), ms['rubber'], 0.03, 1))

    # 3. Low-profile elevation & windage dials (set further back at x=-1.18, matching g45_1.webp!)
    parts.append(fin(cyl('g45_el_boss', (-1.18, yc + 0.80, 0.0), 'y', 0.30, 0.14, 24), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('g45_el_cap',  (-1.18, yc + 0.91, 0.0), 'y', 0.28, 0.12, 24), ms['knurlBlack'], 0.02, 1))
    parts.append(fin(cyl('g45_wd_boss', (-1.18, yc, 0.80), 'z', 0.30, 0.14, 24), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('g45_wd_cap',  (-1.18, yc, 0.91), 'z', 0.28, 0.12, 24), ms['knurlBlack'], 0.02, 1))

    # Stubby serrated rear diopter accent ring
    diop_prof = [(-2.45, 0.75), (-2.47, 0.80), (-2.69, 0.80), (-2.71, 0.75)]
    parts.append(fin(lathe_x_at('g45_diop', diop_prof, yc, 0.0, 32), ms['serrBlack']))

    save_part('optics_g45.glb', parts)


# ==============================================================================
# 3. HOLOSUN AEMS on Lower-1/3 Skeletonized Mount (optics_aems.glb)
# Published: Housing 2.20" L x 1.54" W x 1.70" H, window 0.9" x 1.1", centerline 1.63"
# ==============================================================================
def build_aems():
    reset(); ms = make_mats(); parts = []
    yc = 1.63  # published lower-1/3 dot height

    # 1. Main rectangular beveled housing (L=2.20" -> x=-1.10..+1.10, W=1.54" -> z=±0.77, H=1.56" -> y=0.85..2.41)
    outer_st = [
        (1.06,  chamfer_oct_sec(0.74, 0.75, 0.14, yc)),
        (0.96,  chamfer_oct_sec(0.77, 0.78, 0.15, yc)),
        (-0.96, chamfer_oct_sec(0.77, 0.78, 0.15, yc)),
        (-1.06, chamfer_oct_sec(0.74, 0.75, 0.14, yc)),
    ]
    body = loft_x('aems_body', outer_st)
    # Cut rectangular viewing window tunnel through X (0.92" H x 1.12" W)
    boolean(body, box('aems_win_cut', -1.20, 1.20, yc - 0.46, yc + 0.46, -0.56, 0.56), 'DIFFERENCE')
    parts.append(fin(body, ms['anoBlack'], 0.0, 1))

    # Stepped front & rear flip-down clear lens-cover bezel frames (adds signature AEMS silhouette!)
    for x_end, nm in [(1.08, 'f'), (-1.08, 'r')]:
        bez = box(f'aems_bez_{nm}', x_end - 0.04, x_end + 0.04, yc - 0.64, yc + 0.64, -0.68, 0.68)
        boolean(bez, box(f'aems_bez_c_{nm}', x_end - 0.08, x_end + 0.08, yc - 0.48, yc + 0.48, -0.56, 0.56), 'DIFFERENCE')
        parts.append(fin(bez, ms['anoBlack2'], 0.015, 1))
        # Top hinge knuckle for flip-down cover
        parts.append(fin(cyl(f'aems_hinge_{nm}', (x_end, yc + 0.73, 0.0), 'z', 0.07, 0.90, 14), ms['anoBlack2'], 0.01, 1))

    # Recessed dark-tinted reflective front & rear glass
    parts.append(fin(box('aems_glass_f', 0.86, 0.90, yc - 0.45, yc + 0.45, -0.55, 0.55), ms['amberLens']))
    parts.append(fin(box('aems_glass_r', -0.90, -0.86, yc - 0.45, yc + 0.45, -0.55, 0.55), ms['glass']))

    # Lower housing chin / recessed electronics bay (y=0.72..0.92, gives AEMS its stepped lower profile)
    parts.append(fin(box('aems_chin', -0.96, 0.96, 0.74, 0.94, -0.68, 0.68), ms['anoBlack2'], 0.025, 1))

    # Top recessed solar panel + protective side rails
    parts.append(fin(box('aems_solar', -0.56, 0.56, yc + 0.75, yc + 0.80, -0.40, 0.40), ms['solar'], 0.01, 1))
    for sgn in (-1, 1):
        parts.append(fin(box(f'aems_top_rail_{sgn}', -0.78, 0.78, yc + 0.74, yc + 0.82,
                             sgn * 0.44, sgn * 0.60), ms['anoBlack2'], 0.015, 1))

    # Side sculpted details: left +/- rubber pad (z<0), right battery tray + flush windage turret (z>0)
    parts.append(fin(box('aems_btn_pad', -0.42, 0.42, yc - 0.16, yc + 0.16, -0.81, -0.74), ms['rubber'], 0.02, 1))
    parts.append(fin(box('aems_batt_tray', -0.14, 0.58, yc - 0.42, yc + 0.10, 0.73, 0.80), ms['anoBlack2'], 0.015, 1))
    parts.append(fin(cyl('aems_wd_dial', (-0.58, yc - 0.20, 0.76), 'z', 0.15, 0.08, 20), ms['anoBlack2'], 0.01, 1))

    # 2. Factory Lower-1/3 Skeletonized Mount (taller open A-frame legs, y=-0.16..+0.78, x=-0.88..+0.88)
    mnt_poly = [
        (-0.88, -0.16), (0.88, -0.16), (0.88, 0.18), (0.76, 0.26),
        (0.68, 0.78), (-0.68, 0.78), (-0.76, 0.26), (-0.88, 0.18)
    ]
    mnt = prism('aems_mount', mnt_poly, -0.52, 0.52)
    # Large open trapezoidal see-through cutout (slimmer legs matching aems_1.jpg!)
    cut_poly = [(-0.50, 0.14), (0.50, 0.14), (0.38, 0.66), (-0.38, 0.66)]
    boolean(mnt, prism('aems_mnt_cut', cut_poly, -0.70, 0.70), 'DIFFERENCE')
    parts.append(fin(mnt, ms['anoBlack'], 0.02, 1))

    # Rail clamp bar & cross-bolt
    parts.append(fin(box('aems_clamp', -0.84, 0.84, -0.14, 0.16, -0.60, -0.48), ms['anoBlack2'], 0.02, 1))
    parts.append(fin(cyl('aems_xbolt', (0.0, 0.02, -0.58), 'z', 0.10, 0.14, 16), ms['anoBlack2'], 0.01, 1))

    save_part('optics_aems.glb', parts)


# ==============================================================================
# 4. SIG SAUER ROMEO4T-PRO 1x20mm on 1/2" Hex Mount (optics_romeo4t.glb)
# Published: 67.5mm L (2.66"), 50mm W (1.97"), 62.5mm H (2.46"), 20mm obj
# Optical centerline: y=1.41" (1/2" hex mount)
# ==============================================================================
def build_romeo4t():
    reset(); ms = make_mats(); parts = []
    yc = 1.41

    # 1. Hollow cylindrical micro-dot tube (x=-1.33..+1.33, L=2.66")
    # Hollow front & rear bores so lenses are recessed and clearly visible!
    tube_prof = [
        # Front hollow bore
        (1.06, 0.0), (1.06, 0.42), (1.33, 0.42), (1.33, 0.56), (1.14, 0.58), (1.06, 0.54),
        # Center tube body
        (0.76, 0.54), (0.68, 0.58), (-0.68, 0.58), (-0.76, 0.54),
        # Rear ocular collar + hollow bore
        (-1.06, 0.54), (-1.14, 0.58), (-1.33, 0.56), (-1.33, 0.42), (-1.06, 0.42), (-1.06, 0.0)
    ]
    parts.append(fin(lathe_x_at('r4t_tube', tube_prof, yc, 0.0, 36), ms['anoBlack']))
    parts.append(fin(cyl('r4t_obj_lens', (1.08, yc, 0.0), 'x', 0.41, 0.03, 28), ms['amberLens']))
    parts.append(fin(cyl('r4t_ocu_lens', (-1.08, yc, 0.0), 'x', 0.41, 0.03, 28), ms['glass']))

    # 2. Sleek sculpted top shroud hugging the round tube (lower & more tapered than v1!)
    # Matches romeo4t_eo1.jpg: gently sloped front ramp, flat top with recessed +/-/NV buttons, steeper rear slope
    shroud_poly = [
        (-0.88, yc + 0.30), (0.94, yc + 0.30), (0.86, yc + 0.56),
        (0.32, yc + 0.78), (-0.62, yc + 0.78), (-0.86, yc + 0.56)
    ]
    shroud = prism('r4t_shroud', shroud_poly, -0.50, 0.50)
    boolean(shroud, box('r4t_btn_trough', -0.46, 0.30, yc + 0.64, yc + 0.86, -0.30, 0.30), 'DIFFERENCE')
    parts.append(fin(shroud, ms['anoBlack'], 0.025, 1))

    # Top-mounted rubberized buttons (+, -, NV)
    for bx in (-0.30, -0.06, 0.16):
        parts.append(fin(box(f'r4t_btn_{bx}', bx - 0.09, bx + 0.09, yc + 0.62, yc + 0.72, -0.18, 0.18), ms['rubber'], 0.02, 1))

    # Compact lower saddle block under the tube connecting to the mount (leaves round tube clearly visible!)
    parts.append(fin(box('r4t_saddle', -0.82, 0.82, yc - 0.62, yc - 0.24, -0.52, 0.52), ms['anoBlack'], 0.025, 1))

    # 3. Right-side (+z) CR2032 battery compartment boss + recessed turrets
    parts.append(fin(cyl('r4t_batt_boss', (0.04, yc + 0.02, 0.60), 'z', 0.38, 0.30, 28), ms['anoBlack2'], 0.025, 1))
    parts.append(fin(cyl('r4t_batt_cap',  (0.04, yc + 0.02, 0.77), 'z', 0.35, 0.09, 28), ms['knurlBlack'], 0.02, 1))
    parts.append(fin(cyl('r4t_wd_cap', (-0.60, yc - 0.04, 0.62), 'z', 0.17, 0.14, 20), ms['knurlBlack'], 0.02, 1))
    parts.append(fin(cyl('r4t_el_cap', (-0.62, yc + 0.66, 0.0), 'y', 0.17, 0.12, 20), ms['knurlBlack'], 0.02, 1))

    # 4. Factory 1/2" Hex Cross-Bolt Skeletonized Riser Mount (y=-0.16..+0.82, x=-0.92..+0.92)
    mnt_poly = [
        (-0.92, -0.16), (0.92, -0.16), (0.92, 0.28), (0.78, 0.36),
        (0.76, 0.82), (-0.76, 0.82), (-0.78, 0.36), (-0.92, 0.28)
    ]
    mnt = prism('r4t_mount', mnt_poly, -0.50, 0.50)
    cut_poly = [(-0.44, 0.22), (0.44, 0.22), (0.38, 0.66), (-0.38, 0.66)]
    boolean(mnt, prism('r4t_mnt_cut', cut_poly, -0.68, 0.68), 'DIFFERENCE')
    parts.append(fin(mnt, ms['anoBlack'], 0.025, 1))

    # Left-side clamp bar + dark anodized 1/2" HEX cross-bolt nut (near rear on left side, matching romeo4t_eo1.jpg!)
    parts.append(fin(box('r4t_clamp', -0.88, 0.88, -0.14, 0.24, -0.58, -0.46), ms['anoBlack2'], 0.02, 1))
    parts.append(fin(hex_prism_z('r4t_hex_nut', -0.44, 0.08, -0.78, -0.54, 0.24), ms['anoBlack2'], 0.02, 1))

    save_part('optics_romeo4t.glb', parts)



# ==============================================================================
# 5. PRIMARY ARMS SLx 1x MicroPrism (optics_slx1x.glb)
# Published: Optic Length 2.48", 17mm obj, 15.6mm exit pupil, ruggedized riser mount
# Optical centerline: y = 1.64" (standard lower-1/3 straight riser shown in slx1x_k1/k2/k3)
# ==============================================================================
def build_slx1x():
    reset(); ms = make_mats(); parts = []
    yc = 1.64  # lower-1/3 centerline with tall straight riser

    # 1. Compact hollow cylindrical prism body (L = 2.48", x = -1.24 .. +1.24)
    # Slightly trimmer diameter (r=0.58-0.61") so the tall narrow riser proportions match slx1x_k1.webp!
    body_prof = [
        (0.96, 0.0), (0.96, 0.40), (1.24, 0.40), (1.24, 0.53), (1.16, 0.58),
        (0.54, 0.58), (0.42, 0.61), (-0.42, 0.61), (-0.54, 0.58),
        (-0.84, 0.59), (-0.90, 0.62), (-1.18, 0.62), (-1.24, 0.56),
        (-1.24, 0.44), (-0.98, 0.44), (-0.98, 0.0)
    ]
    parts.append(fin(lathe_x_at('slx1x_body', body_prof, yc, 0.0, 40), ms['anoBlack']))
    parts.append(fin(cyl('slx1x_obj_lens', (0.98, yc, 0.0), 'x', 0.39, 0.03, 28), ms['lensCoat']))
    parts.append(fin(cyl('slx1x_ocu_lens', (-1.00, yc, 0.0), 'x', 0.43, 0.03, 28), ms['glass']))

    # 2. Integrated underside saddle block
    parts.append(fin(box('slx1x_saddle', -0.50, 0.50, yc - 0.66, yc - 0.24, -0.40, 0.40), ms['anoBlack'], 0.03, 1))

    # 3. Large prominent knurled illumination dial on LEFT side (-z), set slightly rearward (matching slx1x_k1!)
    parts.append(fin(cyl('slx1x_il_neck', (-0.28, yc + 0.02, -0.60), 'z', 0.36, 0.22, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('slx1x_il_dial', (-0.28, yc + 0.02, -0.78), 'z', 0.43, 0.22, 28), ms['knurlBlack'], 0.03, 1))

    # 4. Low-profile flush elevation (top) & windage (right +z) turret bosses
    parts.append(fin(cyl('slx1x_el_boss', (0.04, yc + 0.60, 0.0), 'y', 0.24, 0.12, 24), ms['anoBlack2'], 0.02, 1))
    parts.append(fin(cyl('slx1x_wd_boss', (0.04, yc, 0.60), 'z', 0.24, 0.12, 24), ms['anoBlack2'], 0.02, 1))

    # 5. Primary Arms Ruggedized Tall Slim Riser Mount (y=-0.16..+1.02)
    mnt_poly = [
        (-0.76, -0.16), (0.76, -0.16), (0.76, 0.18), (0.56, 0.28),
        (0.42, 0.94), (0.54, 1.02), (-0.54, 1.02), (-0.42, 0.94),
        (-0.50, 0.28), (-0.76, 0.18)
    ]
    mnt = prism('slx1x_mount', mnt_poly, -0.38, 0.38)
    cut_poly = [(-0.22, 0.26), (0.24, 0.26), (0.18, 0.84), (-0.18, 0.84)]
    boolean(mnt, prism('slx1x_mnt_cut', cut_poly, -0.58, 0.58), 'DIFFERENCE')
    parts.append(fin(mnt, ms['anoBlack'], 0.025, 1))

    # Rail clamp bar & dual dark anodized hex cross-bolts on left side (-z)
    parts.append(fin(box('slx1x_clamp', -0.72, 0.72, -0.14, 0.16, -0.46, -0.34), ms['anoBlack2'], 0.02, 1))
    for bx in (-0.44, 0.44):
        parts.append(fin(hex_prism_z(f'slx1x_bolt_{bx}', bx, 0.02, -0.54, -0.40, 0.12), ms['anoBlack2'], 0.015, 1))

    save_part('optics_slx1x.glb', parts)


# ==============================================================================
# 6. PRIMARY ARMS SLx 3x MicroPrism (optics_slx3x.glb)
# Published: Optic Length 2.95", 23mm obj (0.91"), 7.4mm exit pupil
# Mounted on ruggedized rearward cantilever riser (matching slx3x_k3.webp!)
# Rail clamp centered near x=0 (x=-0.50..+1.05), optic body offset rearward (x=-2.10..+0.85, L=2.95")
# Optical centerline: y = 1.535" (lower-1/3 AR height on cantilever spacer)
# ==============================================================================
def build_slx3x():
    reset(); ms = make_mats(); parts = []
    yc = 1.535

    # 1. Longer stepped 3x prism hollow body (L = 2.95", front x=+0.85 to rear x=-2.10)
    body_prof = [
        (0.56, 0.0), (0.56, 0.48), (0.85, 0.48), (0.85, 0.63), (0.76, 0.68),
        (-0.28, 0.68), (-0.46, 0.64), (-1.02, 0.64),
        (-1.14, 0.54), (-1.78, 0.54),
        (-1.82, 0.58), (-2.04, 0.58), (-2.10, 0.52),
        (-2.10, 0.41), (-1.86, 0.41), (-1.86, 0.0)
    ]
    parts.append(fin(lathe_x_at('slx3x_body', body_prof, yc, 0.0, 40), ms['anoBlack']))
    parts.append(fin(cyl('slx3x_obj_lens', (0.58, yc, 0.0), 'x', 0.47, 0.03, 28), ms['lensCoat']))
    parts.append(fin(cyl('slx3x_ocu_lens', (-1.88, yc, 0.0), 'x', 0.40, 0.03, 28), ms['glass']))
    parts.append(fin(lathe_x_at('slx3x_diop', [(-1.81, 0.55), (-1.83, 0.59), (-2.03, 0.59), (-2.05, 0.55)], yc, 0.0, 32), ms['serrBlack']))

    # 2. Integrated underside saddle block
    parts.append(fin(box('slx3x_saddle', -0.92, 0.36, yc - 0.70, yc - 0.25, -0.42, 0.42), ms['anoBlack'], 0.03, 1))

    # 3. Large knurled illumination dial on LEFT side (-z) near front-middle
    parts.append(fin(cyl('slx3x_il_neck', (0.14, yc - 0.02, -0.66), 'z', 0.36, 0.24, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('slx3x_il_dial', (0.14, yc - 0.02, -0.84), 'z', 0.44, 0.20, 28), ms['knurlBlack'], 0.03, 1))

    # 4. Low-profile flush elevation (top) & windage (right +z) turret bosses
    parts.append(fin(cyl('slx3x_el_boss', (-0.32, yc + 0.67, 0.0), 'y', 0.25, 0.11, 24), ms['anoBlack2'], 0.02, 1))
    parts.append(fin(cyl('slx3x_wd_boss', (-0.32, yc, 0.67), 'z', 0.25, 0.11, 24), ms['anoBlack2'], 0.02, 1))

    # 5. Primary Arms Ruggedized Cantilever Mount (projects forward of objective just like slx3x_k3.webp!)
    mnt_poly = [
        (-0.10, -0.16), (1.58, -0.16), (1.58, 0.18), (1.30, 0.28),
        (0.36, 0.86), (-0.92, 0.86), (-0.92, 0.66), (-0.18, 0.38),
        (-0.10, 0.18)
    ]
    mnt = prism('slx3x_mount', mnt_poly, -0.40, 0.40)
    cut_poly = [(0.36, 0.24), (1.02, 0.24), (0.34, 0.66), (-0.14, 0.66)]
    boolean(mnt, prism('slx3x_mnt_cut', cut_poly, -0.58, 0.58), 'DIFFERENCE')
    parts.append(fin(mnt, ms['anoBlack'], 0.025, 1))

    # Rail clamp bar & dual dark anodized hex cross-bolts
    parts.append(fin(box('slx3x_clamp', -0.06, 1.54, -0.14, 0.16, -0.48, -0.36), ms['anoBlack2'], 0.02, 1))
    for bx in (0.28, 1.18):
        parts.append(fin(hex_prism_z(f'slx3x_bolt_{bx}', bx, 0.02, -0.56, -0.42, 0.12), ms['anoBlack2'], 0.015, 1))

    save_part('optics_slx3x.glb', parts)



# ==============================================================================
# SHARED LPVO HELPER (axis at y=0, z=0; x=0 at midpoint: -L/2 rear, +L/2 front)
# No scope mount included (app mounts LPVOs at spec.height and draws mount separately).
# ==============================================================================
def add_throw_lever(parts, ms, x_pos, r_base, ang_deg, length=0.46, r_shaft=0.075, r_tip=0.095, name='ptl'):
    """Add a cylindrical Power Throw Lever / repositionable fin radiating from (x_pos, 0, 0) at angle ang_deg (0=+y, 90=+z)."""
    a = math.radians(ang_deg)
    dy, dz = math.cos(a), math.sin(a)
    ax = (0.0, dy, dz)
    # Base collar
    c0 = (x_pos, dy * (r_base + 0.04), dz * (r_base + 0.04))
    parts.append(fin(cyl(f'{name}_base', c0, ax, r_shaft * 1.35, 0.14, 16), ms['anoBlack2'], 0.015, 1))
    # Main shaft
    c1 = (x_pos, dy * (r_base + length * 0.5), dz * (r_base + length * 0.5))
    parts.append(fin(cyl(f'{name}_shaft', c1, ax, r_shaft, length, 16), ms['anoBlack'], 0.015, 1))
    # Knurled/flared tip
    c2 = (x_pos, dy * (r_base + length), dz * (r_base + length))
    parts.append(fin(cyl(f'{name}_tip', c2, ax, r_tip, 0.14, 16), ms['knurlBlack'], 0.02, 1))


# ==============================================================================
# 7. TRIJICON CREDO 1-6x24 (optics_credo16.glb — bare LPVO, axis at y=0)
# Published: 10.9" L (-5.45..+5.45), 30mm tube (r=0.591"), 24mm straight obj, 2.8" W, 2.0" H
# ==============================================================================
def build_credo16():
    reset(); ms = make_mats(); parts = []
    L = 10.9; xf = L / 2.0; xr = -L / 2.0
    rT = 30.0 / 25.4 / 2.0   # 0.591"
    rE = 0.87                # ~1.74" ocular OD (approx from credo16_1.jpg)
    xc = 0.75                # turret saddle center

    prof = [
        (xf - 0.36, 0.0), (xf - 0.36, 0.47), (xf, 0.47), (xf, rT + 0.01),
        (xf - 0.08, rT + 0.02), (xf - 0.55, rT + 0.02), (xf - 0.60, rT),
        (-1.82, rT),
        (-2.10, rE - 0.03), (-2.94, rE - 0.03),
        (-3.02, rE - 0.07), (-4.78, rE - 0.07),
        (-4.84, rE - 0.02), (-5.36, rE - 0.02), (xr, rE - 0.08),
        (xr, 0.62), (xr + 0.28, 0.62), (xr + 0.28, 0.0)
    ]
    parts.append(fin(lathe_x_at('credo_body', prof, 0.0, 0.0, 44), ms['anoBlack']))
    parts.append(fin(cyl('credo_obj_lens', (xf - 0.34, 0, 0), 'x', 0.46, 0.03, 28), ms['lensCoat']))
    parts.append(fin(cyl('credo_ocu_lens', (xr + 0.26, 0, 0), 'x', 0.61, 0.03, 28), ms['glass']))

    parts.append(fin(lathe_x_at('credo_mag', [(-2.10, rE - 0.06), (-2.16, rE + 0.02), (-2.90, rE + 0.02), (-2.96, rE - 0.06)], 0, 0, 40), ms['serrBlack']))
    parts.append(fin(lathe_x_at('credo_diop', [(-4.84, rE - 0.06), (-4.88, rE), (-5.34, rE), (-5.38, rE - 0.06)], 0, 0, 40), ms['knurlBlack']))
    add_throw_lever(parts, ms, -2.52, rE, -30.0, length=0.36, r_shaft=0.07, r_tip=0.085, name='credo_ptl')

    # Sleeker rounded turret saddle matching credo16_1.jpg
    saddle = loft_x('credo_saddle', [
        (xc + 0.66, chamfer_oct_sec(rT + 0.03, rT + 0.03, 0.26)),
        (xc + 0.50, chamfer_oct_sec(rT + 0.13, rT + 0.13, 0.26)),
        (xc - 0.50, chamfer_oct_sec(rT + 0.13, rT + 0.13, 0.26)),
        (xc - 0.66, chamfer_oct_sec(rT + 0.03, rT + 0.03, 0.26)),
    ])
    parts.append(fin(saddle, ms['anoBlack'], 0.0, 1))

    # Proportional low-capped turrets standing cleanly proud of the 30mm saddle (matching credo16_1.jpg!)
    parts.append(fin(cyl('credo_el_neck', (xc, rT + 0.18, 0.0), 'y', 0.52, 0.16, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('credo_el_cap',  (xc, rT + 0.42, 0.0), 'y', 0.60, 0.40, 32), ms['knurlBlack'], 0.035, 1))
    parts.append(fin(cyl('credo_wd_neck', (xc, 0.0, rT + 0.18), 'z', 0.52, 0.16, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('credo_wd_cap',  (xc, 0.0, rT + 0.42), 'z', 0.60, 0.40, 32), ms['knurlBlack'], 0.035, 1))
    parts.append(fin(cyl('credo_il_neck', (xc, 0.0, -(rT + 0.22)), 'z', 0.50, 0.22, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('credo_il_cap',  (xc, 0.0, -(rT + 0.46)), 'z', 0.62, 0.28, 32), ms['serrBlack'], 0.035, 1))

    save_part('optics_credo16.glb', parts)


def build_nx8():
    reset(); ms = make_mats(); parts = []
    L = 8.7; xf = L / 2.0; xr = -L / 2.0
    rT = 30.0 / 25.4 / 2.0   # 0.591"
    rE = 0.855               # ~1.71" ocular OD (approx from nx8_1.png)
    xc = 0.68                # turret saddle center

    prof = [
        (xf - 0.34, 0.0), (xf - 0.34, 0.47), (xf, 0.47), (xf, rT + 0.01),
        (xf - 0.06, rT + 0.02), (xf - 0.44, rT + 0.02), (xf - 0.48, rT),
        (-1.60, rT),
        (-1.88, rE - 0.03), (-2.68, rE - 0.03),
        (-2.76, rE - 0.07), (-3.85, rE - 0.07),
        (-3.90, rE - 0.02), (-4.28, rE - 0.02), (xr, rE - 0.08),
        (xr, 0.60), (xr + 0.26, 0.60), (xr + 0.26, 0.0)
    ]
    parts.append(fin(lathe_x_at('nx8_body', prof, 0.0, 0.0, 44), ms['anoBlack']))
    parts.append(fin(cyl('nx8_obj_lens', (xf - 0.32, 0, 0), 'x', 0.46, 0.03, 28), ms['lensCoat']))
    parts.append(fin(cyl('nx8_ocu_lens', (xr + 0.24, 0, 0), 'x', 0.59, 0.03, 28), ms['glass']))

    parts.append(fin(lathe_x_at('nx8_mag', [(-1.88, rE - 0.06), (-1.94, rE + 0.02), (-2.64, rE + 0.02), (-2.70, rE - 0.06)], 0, 0, 40), ms['serrBlack']))
    parts.append(fin(lathe_x_at('nx8_diop', [(-3.90, rE - 0.06), (-3.94, rE + 0.01), (-4.26, rE + 0.01), (-4.30, rE - 0.06)], 0, 0, 40), ms['knurlBlack']))

    # Prominent PTL angled at -125 deg (down-left, visible in nx8_1.png!)
    add_throw_lever(parts, ms, -2.28, rE + 0.01, -125.0, length=0.50, r_shaft=0.08, r_tip=0.105, name='nx8_ptl')

    # Compact chamfered Nightforce turret saddle so tall turrets dominate silhouette
    saddle = loft_x('nx8_saddle', [
        (xc + 0.70, chamfer_oct_sec(rT + 0.04, rT + 0.04, 0.26)),
        (xc + 0.54, chamfer_oct_sec(rT + 0.14, rT + 0.14, 0.26)),
        (xc - 0.54, chamfer_oct_sec(rT + 0.14, rT + 0.14, 0.26)),
        (xc - 0.70, chamfer_oct_sec(rT + 0.04, rT + 0.04, 0.26)),
    ])
    parts.append(fin(saddle, ms['anoBlack'], 0.0, 1))

    # TALL EXPOSED ZeroStop elevation turret (dominant NX8 1-8x24 F1 silhouette!)
    parts.append(fin(cyl('nx8_el_neck', (xc, rT + 0.26, 0.0), 'y', 0.52, 0.24, 32), ms['anoBlack2'], 0.02, 1))
    parts.append(fin(cyl('nx8_el_drum', (xc, rT + 0.68, 0.0), 'y', 0.66, 0.64, 36), ms['knurlBlack'], 0.04, 1))
    parts.append(fin(cyl('nx8_el_top',  (xc, rT + 1.02, 0.0), 'y', 0.54, 0.08, 32), ms['anoBlack2'], 0.02, 1))

    # Right-side windage drum
    parts.append(fin(cyl('nx8_wd_neck', (xc, 0.0, rT + 0.22), 'z', 0.50, 0.20, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('nx8_wd_cap',  (xc, 0.0, rT + 0.50), 'z', 0.62, 0.42, 32), ms['knurlBlack'], 0.035, 1))

    # Prominent left-side illumination dial + stepped NF cap (matching nx8_1.png!)
    parts.append(fin(cyl('nx8_il_neck', (xc, 0.0, -(rT + 0.24)), 'z', 0.52, 0.24, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('nx8_il_dial', (xc, 0.0, -(rT + 0.50)), 'z', 0.66, 0.30, 32), ms['serrBlack'], 0.035, 1))
    parts.append(fin(cyl('nx8_il_cap',  (xc, 0.0, -(rT + 0.68)), 'z', 0.52, 0.12, 28), ms['anoBlack2'], 0.025, 1))

    save_part('optics_nx8.glb', parts)


def build_atacr18():
    reset(); ms = make_mats(); parts = []
    L = 10.1; xf = L / 2.0; xr = -L / 2.0
    rT = 34.0 / 25.4 / 2.0   # 0.669" (34mm stout tube!)
    rE = 0.915               # ~1.83" ocular OD (approx from atacr18_1.png)
    xc = 0.72                # turret saddle center

    prof = [
        (xf - 0.38, 0.0), (xf - 0.38, 0.52), (xf, 0.52), (xf, rT + 0.01),
        (xf - 0.06, rT + 0.02), (xf - 0.48, rT + 0.02), (xf - 0.52, rT),
        (-1.66, rT),
        (-1.96, rE - 0.03), (-2.88, rE - 0.03),
        (-2.96, rE - 0.07), (-4.52, rE - 0.07),
        (-4.58, rE - 0.02), (-4.98, rE - 0.02), (xr, rE - 0.08),
        (xr, 0.64), (xr + 0.28, 0.64), (xr + 0.28, 0.0)
    ]
    parts.append(fin(lathe_x_at('atacr_body', prof, 0.0, 0.0, 44), ms['anoBlack']))
    parts.append(fin(cyl('atacr_obj_lens', (xf - 0.36, 0, 0), 'x', 0.51, 0.03, 28), ms['lensCoat']))
    parts.append(fin(cyl('atacr_ocu_lens', (xr + 0.26, 0, 0), 'x', 0.63, 0.03, 28), ms['glass']))

    parts.append(fin(lathe_x_at('atacr_mag', [(-1.96, rE - 0.06), (-2.02, rE + 0.02), (-2.82, rE + 0.02), (-2.88, rE - 0.06)], 0, 0, 40), ms['serrBlack']))
    parts.append(fin(lathe_x_at('atacr_diop', [(-4.58, rE - 0.05), (-4.62, rE + 0.01), (-4.96, rE + 0.01), (-5.00, rE - 0.05)], 0, 0, 40), ms['knurlBlack']))

    # Integrated PTL angled at -125 deg (down-left, visible in atacr18_1.png!)
    add_throw_lever(parts, ms, -2.42, rE + 0.01, -125.0, length=0.46, r_shaft=0.08, r_tip=0.105, name='atacr_ptl')

    # Heavy 34mm saddle
    saddle = loft_x('atacr_saddle', [
        (xc + 0.78, chamfer_oct_sec(rT + 0.04, rT + 0.04, 0.28)),
        (xc + 0.60, chamfer_oct_sec(rT + 0.16, rT + 0.16, 0.28)),
        (xc - 0.60, chamfer_oct_sec(rT + 0.16, rT + 0.16, 0.28)),
        (xc - 0.78, chamfer_oct_sec(rT + 0.04, rT + 0.04, 0.28)),
    ])
    parts.append(fin(saddle, ms['anoBlack'], 0.0, 1))

    # WIDE HEAVY CAPPED elevation & windage turrets (signature ATACR 1-8 silhouette!)
    parts.append(fin(cyl('atacr_el_neck', (xc, rT + 0.20, 0.0), 'y', 0.64, 0.18, 32), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('atacr_el_cap',  (xc, rT + 0.52, 0.0), 'y', 0.76, 0.48, 36), ms['knurlBlack'], 0.045, 1))

    parts.append(fin(cyl('atacr_wd_neck', (xc, 0.0, rT + 0.20), 'z', 0.64, 0.18, 32), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('atacr_wd_cap',  (xc, 0.0, rT + 0.52), 'z', 0.76, 0.48, 36), ms['knurlBlack'], 0.045, 1))

    # Chunky left-side illumination dial + stepped NF cap (matching atacr18_1.png!)
    parts.append(fin(cyl('atacr_il_neck', (xc, 0.0, -(rT + 0.24)), 'z', 0.58, 0.22, 28), ms['anoBlack'], 0.02, 1))
    parts.append(fin(cyl('atacr_il_dial', (xc, 0.0, -(rT + 0.50)), 'z', 0.72, 0.30, 32), ms['serrBlack'], 0.035, 1))
    parts.append(fin(cyl('atacr_il_cap',  (xc, 0.0, -(rT + 0.68)), 'z', 0.56, 0.12, 28), ms['anoBlack2'], 0.025, 1))

    save_part('optics_atacr18.glb', parts)


BUILDERS = {
    'optics_g33': build_g33,
    'optics_g45': build_g45,
    'optics_aems': build_aems,
    'optics_romeo4t': build_romeo4t,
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
