"""Wave 2 (v43) STAGE 1 ROUGH 3D SHAPES — Pass 2 (second rough pass, rebuilt mags / IRIS-3 / M340DFT / REIN 3.0) — 6 parts:
  1. lights_rein3.glb    (Cloud Defensive REIN 3.0 — 6.17" L, 1.30" bezel)
  2. lights_plhv2.glb    (Modlite PLHv2-18650 — 5.375" L, 1.1875" bezel)
  3. lights_m340dft.glb  (SureFire M340DFT-PRO — 4.80" L, 1.258" bezel)
  4. lasers_iris3.glb    (Holosun IRIS-3 / IRIS-GR3 — 3.20" L x 1.97" W x 1.34" H)
  5. mags_duramag.glb    (Duramag Speed 30rd 5.56 Aluminum — ~7.25" H, 2.42" D, 0.89" W)
  6. mags_surefeed.glb   (Okay Industries SureFeed 30rd 5.56 Aluminum, standard OK483-BLK-P — ~7.25" H, 2.42" D, 0.89" W)

Coordinate frames match BMG app conventions:
- Lights: +x muzzle (x=0 tail .. x=L bezel), y=0 & z=0 on light axis, -z toward handguard/mount.
- Laser:  +x muzzle (x centered), y=0 at Picatinny rail top (clamp jaws below y=0), +z shooter's right.
- Mags:   +x front (muzzle), +y up (feed-lip top at y=+0.36, magwell mouth ~y=-2.42), +z right.

Silhouette-traced from real studio reference photos. No brand logos or trademark text.
Usage: blender -b --python blender/wave2_lights_mags_rough_v43.py -- <out_dir> [part_name ...]
"""
import sys, os, math, bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *
from bmg import _obj

argv = sys.argv[sys.argv.index('--') + 1:]
OUT_DIR = argv[0]
ONLY = set(argv[1:]) if len(argv) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)

PALETTE = {
    'body':            ((0.048, 0.050, 0.055), 0.70, 0.40),
    'knurl':           ((0.036, 0.038, 0.042), 0.68, 0.54),
    'dark':            ((0.028, 0.030, 0.034), 0.62, 0.50),
    'mount':           ((0.042, 0.044, 0.048), 0.68, 0.44),
    'screw':           ((0.026, 0.028, 0.032), 0.78, 0.36),
    'rubber':          ((0.024, 0.025, 0.028), 0.04, 0.88),
    'glass':           ((0.12,  0.18,  0.22 ), 0.15, 0.06),
    'lens':            ((0.08,  0.12,  0.44 ), 0.25, 0.08),
    'reflector':       ((0.72,  0.74,  0.76 ), 0.90, 0.16),
    'alu_grey':        ((0.20,  0.21,  0.225), 0.62, 0.48),
    'alu_dark':        ((0.11,  0.115, 0.125), 0.64, 0.50),
    'follower_orange': ((0.82,  0.24,  0.03 ), 0.04, 0.55),
    'follower_blue':   ((0.06,  0.34,  0.74 ), 0.04, 0.55),
    'follower_black':  ((0.030, 0.030, 0.032), 0.02, 0.70),
    'follower_olive':  ((0.30,  0.31,  0.19 ), 0.02, 0.62),
    'alu_black':       ((0.075, 0.076, 0.082), 0.45, 0.46),
    'alu_black_dk':    ((0.040, 0.041, 0.045), 0.45, 0.50),
}

MATS = {}
def M(name):
    if name not in MATS:
        rgb, met, rough = PALETTE[name]
        cc = 0.8 if name in ('glass', 'lens') else 0.0
        MATS[name] = material(name, rgb, met, rough, clearcoat=cc)
    return MATS[name]

def set_mat(ob, name):
    ob.data.materials.clear()
    ob.data.materials.append(M(name))
    return ob

def prep(ob, mat_name, smooth=True, bev=0.0, segs=2, ang=35):
    clean(ob)
    if bev > 0:
        bevel(ob, bev, segs, ang)
    if smooth:
        finish_normals(ob)
    else:
        for p in ob.data.polygons:
            p.use_smooth = False
    set_mat(ob, mat_name)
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
        for j in range(n - 1):
            bm.faces.new([a[j], a[j + 1], b[j + 1], b[j]])
    if prof[0][1] > 1e-5:
        bm.faces.new([rings[i][0] for i in range(segs)][::-1])
    if prof[-1][1] > 1e-5:
        bm.faces.new([rings[i][-1] for i in range(segs)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def octo_x(r_flat, x0, x1, n=8, rot=0.0):
    r_c = r_flat / math.cos(math.pi / n)
    sec = [(r_c * math.cos(rot + 2 * math.pi * (i + 0.5) / n),
            r_c * math.sin(rot + 2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    return xprism('oct', sec, x0, x1)

def flats_cutter(x0, x1, r_flat, n=8, rot=0.0):
    big = cyl('big', ((x0 + x1) / 2, 0, 0), 'x', 1.1, x1 - x0, 48)
    boolean(big, octo_x(r_flat, x0 - 0.02, x1 + 0.02, n, rot))
    return big

def save_parts(parts, filename):
    total_tris = 0
    pts = []
    for ob in parts:
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='EAR_CLIP')
        bm.to_mesh(ob.data); bm.free()
        ob.data.validate(verbose=False)
        total_tris += len(ob.data.polygons)
        pts.extend(ob.matrix_world @ Vector(c) for c in ob.bound_box)
    path = os.path.join(OUT_DIR, filename)
    export_glb(path, parts)
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    ax = (min(xs), max(xs)); ay = (min(zs), max(zs)); az = (-max(ys), -min(ys))
    print(f"BUILT {filename}: app X=[{ax[0]:.3f},{ax[1]:.3f}] ({ax[1]-ax[0]:.3f} in) "
          f"Y=[{ay[0]:.3f},{ay[1]:.3f}] ({ay[1]-ay[0]:.3f} in) "
          f"Z=[{az[0]:.3f},{az[1]:.3f}] ({az[1]-az[0]:.3f} in) parts={len(parts)} tris={total_tris}")


# ==============================================================================
# 1. Cloud Defensive REIN 3.0 (lights_rein3.glb)
#    Published: Length 6.17 in, Bezel Diameter 1.30 in (r=0.65 in)
#    Clean smooth 18650 body, sleek tailcap + cable lug, bold 2.0" long 1.30" head
# ==============================================================================
def build_rein3():
    reset(); MATS.clear()
    L = 6.17
    parts = []
    prof = [
        (0.08, 0.000), (0.08, 0.300), (0.00, 0.320), (0.00, 0.435),
        (0.04, 0.480), (0.48, 0.480),                                # sleek rear tailcap
        (0.50, 0.460), (0.54, 0.460), (0.56, 0.485),                 # tailcap groove
        (0.98, 0.485), (1.02, 0.465), (1.42, 0.465),                 # dual-switch tailcap body
        (1.48, 0.432), (3.82, 0.432),                                # clean smooth 18650 tube (0.864" dia)
        (3.88, 0.465), (4.16, 0.648),                                # crisp tapered REIN 3.0 shoulder
        (4.20, 0.650), (4.94, 0.650),                                # rear head barrel (1.30" dia)
        (4.96, 0.625), (5.02, 0.625), (5.05, 0.650),                 # head-to-bezel joint groove
        (L - 0.04, 0.650), (L, 0.618), (L, 0.560),                   # chamfered front bezel face
        (L - 0.24, 0.560), (L - 0.24, 0.000)                         # deep reflector pocket
    ]
    body = lathe_x_at('body', prof, segs=48)
    # 6 shallow front bezel scallops (subtle REIN 3.0 bezel profile)
    for i in range(6):
        a = 2 * math.pi * i / 6
        boolean(body, cyl('sc', (L + 0.04, 0.665 * math.cos(a), 0.665 * math.sin(a)), 'x', 0.09, 0.16, 16))
    parts.append(prep(body, 'body'))

    # Low-profile cable-exit boss on underside (-y) of tailcap collar (visible in rein3_3.jpg)
    cable_boss = box('cboss', 0.56, 0.96, -0.54, -0.40, -0.14, 0.14)
    parts.append(prep(cable_boss, 'body', bev=0.025, segs=2))

    # Reduced-height Scout mounting lugs on -z side
    for x0, x1 in ((1.82, 2.18), (2.78, 3.14)):
        lug = box('lug', x0, x1, -0.21, 0.21, -0.54, -0.34)
        parts.append(prep(lug, 'body', bev=0.022, segs=2))
    rail_spine = box('spine', 1.88, 3.08, -0.14, 0.14, -0.50, -0.36)
    parts.append(prep(rail_spine, 'body', bev=0.018, segs=1))

    # Subtle grip bands (tailcap + bezel ring)
    for x0, x1, r in ((0.09, 0.45, 0.488), (5.08, 5.56, 0.656)):
        band = cyl('band', ((x0 + x1) / 2, 0, 0), 'x', r, x1 - x0, 44)
        parts.append(prep(band, 'knurl'))

    # Recessed rubber tail switch button
    parts.append(prep(cyl('btn', (0.09, 0, 0), 'x', 0.27, 0.05, 28), 'rubber'))

    # Reflector + glass lens
    gx = L - 0.24
    refl = lathe_x_at('refl', [(gx + 0.01, 0.11), (gx + 0.18, 0.550), (gx + 0.18, 0.540), (gx + 0.02, 0.11)], segs=40)
    parts.append(prep(refl, 'reflector'))
    parts.append(prep(cyl('lens', (L - 0.055, 0, 0), 'x', 0.552, 0.025, 40), 'glass'))
    save_parts(parts, 'lights_rein3.glb')


# ==============================================================================
# 2. Modlite PLHv2-18650 (lights_plhv2.glb)
#    Published: Length 5.375" (5 3/8" w/ clicky tailcap), Bezel 1.1875" (30.16 mm)
#    Flush right side, two Scout lugs protruding ONLY on -z side (matching plhv2_1.png)
# ==============================================================================
def build_plhv2():
    reset(); MATS.clear()
    L = 5.375
    parts = []
    prof = [
        (0.06, 0.000), (0.06, 0.300), (0.00, 0.320), (0.00, 0.425),
        (0.04, 0.494), (0.48, 0.494),                                # flared clicky tailcap
        (0.58, 0.422),                                                # taper to grooved neck
    ]
    for g in (0.62, 0.75, 0.88):
        prof += [(g, 0.432), (g + 0.072, 0.432), (g + 0.072, 0.382), (g + 0.112, 0.382)]
    prof += [
        (1.04, 0.430), (1.14, 0.430), (1.17, 0.408), (1.20, 0.428),
        (3.18, 0.428),                                                # slim 18650 cylindrical body
        (3.26, 0.485), (3.48, 0.59375),                               # smooth tapered PLHv2 shoulder
        (L - 0.05, 0.59375), (L, 0.558), (L, 0.502),                  # long sleek 1.1875" cylindrical head
        (L - 0.22, 0.502), (L - 0.22, 0.000)
    ]
    body = lathe_x_at('body', prof, segs=48)
    # 6 clean longitudinal round-ended flutes along the PLHv2 head
    for i in range(6):
        a = 2 * math.pi * i / 6
        fl = box('fl', 3.74, 4.92, -0.082, 0.082, 0.545, 0.78)
        e1 = cyl('e1', (3.74, 0, 0.66), 'z', 0.082, 0.24, 16)
        e2 = cyl('e2', (4.92, 0, 0.66), 'z', 0.082, 0.24, 16)
        for f in (fl, e1, e2):
            f.rotation_euler = (a, 0, 0); apply_all(f)
            boolean(body, f)
    parts.append(prep(body, 'body'))

    # Two signature Modlite Scout mounting lugs — protruding ONLY on -z side (flush on +z side like plhv2_1.png!)
    for x0, x1 in ((1.18, 1.50), (2.06, 2.38)):
        collar = cyl('col', ((x0 + x1) / 2, 0, 0), 'x', 0.442, x1 - x0, 36)
        tab = box('tab', x0 + 0.01, x1 - 0.01, -0.22, 0.22, -0.60, -0.28)
        parts.append(prep(join([collar, tab]), 'body', bev=0.018, segs=1))

    parts.append(prep(cyl('btn', (0.07, 0, 0), 'x', 0.27, 0.05, 28), 'rubber'))
    gx = L - 0.22
    refl = lathe_x_at('refl', [(gx + 0.01, 0.10), (gx + 0.16, 0.492), (gx + 0.16, 0.482), (gx + 0.02, 0.10)], segs=40)
    parts.append(prep(refl, 'reflector'))
    parts.append(prep(cyl('lens', (L - 0.055, 0, 0), 'x', 0.494, 0.025, 40), 'glass'))
    save_parts(parts, 'lights_plhv2.glb')


# ==============================================================================
# 3. SureFire M340DFT-PRO (lights_m340dft.glb)
#    Published: Length 4.80 in, Bezel Diameter 1.258 in (r=0.629 in)
# ==============================================================================
def build_m340dft():
    """Stage 1 rough, pass 2. Profile re-traced from m340_side.jpg (bezel at image left).
    Body only: the hinged LPM clamp foot is NOT in the GLB, matching the existing SureFire
    Scout GLBs (m600df, m640, m300c), whose rail mounts are separate lightmount parts."""
    reset(); MATS.clear()
    L = 4.80
    parts = []
    # (x from tail, radius)  stations measured as fractions of length on the side photo, approx
    prof = [
        (0.07, 0.000), (0.07, 0.300), (0.00, 0.320), (0.00, 0.440),
        (0.03, 0.480), (0.50, 0.480),                 # tailcap
        (0.52, 0.440), (0.60, 0.440),
        (0.62, 0.462), (0.96, 0.462),                 # knurled band before the tailcap
        (0.98, 0.425), (1.06, 0.425),
        (1.08, 0.455), (1.30, 0.455),                 # ring
        (1.31, 0.432), (2.28, 0.432),                 # body tube
        (2.29, 0.505), (2.52, 0.505),                 # step ring 1
        (2.53, 0.530), (2.80, 0.530),                 # step ring 2
        (2.81, 0.548), (3.12, 0.548),                 # step ring 3
        (3.13, 0.520), (3.30, 0.522),                 # groove
        (3.36, 0.590), (3.62, 0.612),                 # flared shoulder
        (3.64, 0.629), (L, 0.629),                    # bezel
        (L, 0.560), (L - 0.22, 0.560), (L - 0.22, 0.000)
    ]
    body = lathe_x_at('body', prof, segs=48)
    boolean(body, box('n1', -0.05, 0.16, -0.6, 0.6, -0.08, 0.08))
    boolean(body, cyl('lh', (0.31, 0.0, 0.0), 'y', 0.055, 1.2, 16))
    parts.append(prep(body, 'body'))
    parts.append(prep(cyl('band', (0.79, 0, 0), 'x', 0.470, 0.34, 40), 'knurl'))
    parts.append(prep(cyl('btn', (0.07, 0, 0), 'x', 0.27, 0.05, 28), 'rubber'))
    gx = L - 0.22
    refl = lathe_x_at('refl', [(gx + 0.01, 0.12), (gx + 0.17, 0.550), (gx + 0.17, 0.540), (gx + 0.02, 0.12)], segs=40)
    parts.append(prep(refl, 'reflector'))
    parts.append(prep(cyl('lens', (L - 0.05, 0, 0), 'x', 0.552, 0.025, 40), 'glass'))
    save_parts(parts, 'lights_m340dft.glb')


# ==============================================================================
# 4. Holosun IRIS-3 / IRIS-GR3 (lasers_iris3.glb)
#    Published: 3.20" L x 1.97" W x 1.34" H (Holosun official)
#    Refined: flush FIRE button, inner-side battery tether lug, crisper battery
#    cap rim, prominent left-side Picatinny cross-bolt thumbscrew.
# ==============================================================================
def lobed_ring_x(name, x0, x1, r, y0, z0, lobes=12, depth=0.035):
    """Cylinder along x with chunky rectangular lobes around it (coarse focus-ring look)."""
    ring = cyl(name, ((x0 + x1) / 2, y0, z0), 'x', r, x1 - x0, 36)
    objs = [ring]
    for i in range(lobes):
        a = 2 * math.pi * i / lobes
        b = box('lb', x0 + 0.02, x1 - 0.02, -depth, depth, r - 0.02, r + depth)
        b.rotation_euler = (a, 0, 0)
        b.location = (0, -z0, y0)
        bpy.context.view_layer.update()
        b.data.transform(b.matrix_world); b.matrix_world.identity()
        objs.append(b)
    return join(objs)

def build_iris3():
    """Stage 1 rough, pass 2. Rebuilt from iris3_1/4/5 photos.
    Layout (front view): illuminator tube on the shooter's right (+z) with lobed focus ring and
    flip-open lens cap; battery tube on the left (-z) with lobed cap; angular housing between and
    behind them with chamfered top edges and stepped side panels; round side cover + small dial on
    the left flank (both real, see iris3_4); top buttons; Picatinny clamp with thumb nut."""
    reset(); MATS.clear()
    parts = []
    # main housing: side profile (x, y), extruded across z
    side_poly = [
        (-1.50, 0.16), (-1.50, 1.02), (-1.36, 1.16),
        ( 0.62, 1.16), ( 0.78, 1.02), ( 0.78, 0.16),
        ( 0.60, 0.06), (-1.34, 0.06)
    ]
    core = prism('core', side_poly, -0.50, 0.50)
    # chamfer the top side edges: cut 45-degree wedges along x at the top corners
    for sgn in (-1, 1):
        w = box('chw', -1.7, 0.95, 0.0, 0.30, 0.0, 0.30)
        w.rotation_euler = (math.radians(45), 0, 0); apply_all(w)
        w.location = (0, -sgn * 0.50, 1.16); apply_all(w)
        boolean(core, w)
    parts.append(prep(core, 'body', bev=0.02, segs=1, ang=32))

    # stepped angular side panels (raised plates with angled ends)
    panel_l = [(-1.30, 0.30), (-1.18, 0.22), (0.10, 0.22), (0.22, 0.34), (0.22, 0.78),
               (0.08, 0.90), (-1.16, 0.90), (-1.30, 0.78)]
    pl = prism('panel_l', panel_l, -0.56, -0.49)
    parts.append(prep(pl, 'body', bev=0.012, segs=1))
    panel_r = [(-1.30, 0.30), (-1.18, 0.22), (0.40, 0.22), (0.52, 0.34), (0.52, 0.80),
               (0.40, 0.90), (-1.16, 0.90), (-1.30, 0.78)]
    pr = prism('panel_r', panel_r, 0.49, 0.56)
    parts.append(prep(pr, 'body', bev=0.012, segs=1))
    # raised rounded badge strip on the left panel
    parts.append(prep(box('badge', -0.70, 0.02, 0.46, 0.66, -0.585, -0.555), 'knurl', bev=0.02, segs=2))

    # big round side cover on the left flank, front end (real)
    parts.append(prep(cyl('sidecover', (0.36, 0.62, -0.86), 'z', 0.47, 0.12, 40), 'body', bev=0.02, segs=1))
    # small slotted dial on the left flank, rear half (real)
    parts.append(prep(cyl('dial', (-0.92, 0.60, -0.60), 'z', 0.19, 0.08, 28), 'dark', bev=0.01, segs=1))

    # illuminator tube (right, +z)
    iy, iz = 0.60, 0.47
    ill = lathe_x_at('illum', [(-0.95, 0.0), (-0.95, 0.40), (0.70, 0.40), (0.70, 0.0)], iy, iz, segs=40)
    parts.append(prep(ill, 'body'))
    parts.append(prep(lobed_ring_x('focus', 0.70, 1.22, 0.43, iy, iz, lobes=10, depth=0.055), 'knurl'))
    parts.append(prep(lathe_x_at('illbezel', [(1.22, 0.0), (1.22, 0.40), (1.36, 0.40), (1.40, 0.36),
                                             (1.40, 0.33), (1.24, 0.33), (1.24, 0.0)], iy, iz, segs=40), 'body'))
    parts.append(prep(cyl('ill_lens', (1.25, iy, iz), 'x', 0.33, 0.02, 36), 'lens'))
    # flip-open lens cap, swung open to the outside (+z)
    cap_arm = box('cap_arm', 1.22, 1.40, iy - 0.10, iy + 0.10, iz + 0.36, iz + 0.52)
    cap = cyl('cap', (1.31, iy, iz + 0.52), 'z', 0.42, 0.10, 36)
    parts.append(prep(join([cap_arm, cap]), 'rubber', bev=0.02, segs=1))

    # battery tube (left, -z) with lobed cap
    by, bz = 0.60, -0.47
    bat = lathe_x_at('batt', [(-1.25, 0.0), (-1.25, 0.40), (0.92, 0.40), (0.92, 0.0)], by, bz, segs=40)
    parts.append(prep(bat, 'body'))
    parts.append(prep(lobed_ring_x('batcap', 0.92, 1.34, 0.44, by, bz, lobes=10, depth=0.055), 'knurl'))
    parts.append(prep(lathe_x_at('batcapf', [(1.34, 0.0), (1.34, 0.41), (1.46, 0.38), (1.50, 0.30), (1.50, 0.0)], by, bz, segs=36), 'body'))

    # top deck buttons
    parts.append(prep(cyl('fire', (-0.62, 1.18, -0.20), 'y', 0.25, 0.08, 32), 'rubber', bev=0.015, segs=1))
    parts.append(prep(cyl('mode', (-1.02, 1.18, 0.22), 'y', 0.24, 0.07, 32), 'dark', bev=0.015, segs=1))
    parts.append(prep(box('slider', -0.10, 0.42, 1.14, 1.27, -0.16, 0.16), 'knurl', bev=0.02, segs=1))
    parts.append(prep(cyl('turret', (-0.30, 1.18, 0.30), 'y', 0.17, 0.08, 28), 'dark', bev=0.01, segs=1))

    # rear face: two rotary selector levers
    for sz in (-0.30, 0.22):
        d = cyl('rd', (-1.53, 0.62, sz), 'x', 0.17, 0.07, 24)
        lv = box('lv', -1.60, -1.52, 0.58, 0.66, sz - 0.04, sz + 0.30)
        parts.append(prep(join([d, lv]), 'dark', bev=0.012, segs=1))

    # Picatinny clamp under the body, thumb nut on the left
    clamp = box('clamp', -1.00, 0.55, -0.20, 0.08, -0.46, 0.46)
    boolean(clamp, box('rslot', -1.06, 0.61, -0.26, -0.03, -0.33, 0.33))
    parts.append(prep(clamp, 'mount', bev=0.015, segs=1))
    nut = cyl('nut', (-0.22, -0.06, -0.56), 'z', 0.17, 0.20, 12)
    parts.append(prep(nut, 'screw', bev=0.012, segs=1))
    parts.append(prep(cyl('nutpost', (-0.22, -0.06, -0.46), 'z', 0.09, 0.08, 16), 'screw'))
    save_parts(parts, 'lasers_iris3.glb')


# ==============================================================================
# 5 & 6. USGI 30rd 5.56 Aluminum Magazines — second rough pass
#   Side outline traced from the upright SureFeed OK483-BLK-P side photo
#   (w2lm_refs/sf_upright.png, scaled so the body depth = 2.42 in, approx) and the
#   Duramag 3/4 photo. Lofted cross-sections: rounded front/rear edges, 2 deep
#   pressed ribs per side, open top with feed lips and the follower between them.
#   Dimensions ~7.3 in tall, 2.42 in deep, 0.89 in wide: approx (USGI envelope).
# ==============================================================================
import numpy as np

# traced (pixel) side edges of the upright SureFeed photo, lip top y=143 .. floor y=1470,
# front = image left. Fractions of height from the lip top.
_TR = [  # f, x_front, x_rear
 (0.000, 587, 1123), (0.062, 587, 1123), (0.125, 589, 1144), (0.188, 590, 1143),
 (0.250, 592, 1143), (0.312, 594, 1143), (0.375, 596, 1143), (0.438, 594, 1140),
 (0.479, 590, 1136), (0.521, 585, 1130), (0.562, 577, 1122), (0.604, 567, 1113),
 (0.646, 554, 1101), (0.688, 539, 1089), (0.729, 522, 1074), (0.771, 504, 1057),
 (0.812, 485, 1038), (0.854, 467, 1019), (0.896, 449, 1000), (0.940, 440, 991),
 (1.000, 436, 987)]
_F = np.array([t[0] for t in _TR]); _XF = np.array([t[1] for t in _TR], float); _XR = np.array([t[2] for t in _TR], float)
_D0 = 1123 - 587

MAG_TOP = 0.36
MAG_H = 7.30          # lip top to floorplate bottom, approx
MAG_D = 2.42
MAG_W = 0.89
LIP_DROP = 0.16       # front lip is lower than the rear lip (approx, from photos)
FLOOR_T = 0.11        # floorplate thickness, approx

def mag_edges(f, sweep=1.0):
    """front/rear x of the side outline at height fraction f (0 = lip top, 1 = floor)."""
    xf = float(np.interp(f, _F, _XF)); xr = float(np.interp(f, _F, _XR))
    s = MAG_D / _D0
    front = (1123 - xf) * s * sweep + 1.21 * (1 - sweep) * 0 + 0.0
    rear = (1123 - xr) * s * sweep
    # front is positive x; image x grows to the rear, so front_x = (const - xf)
    fx = 1.21 - (xf - 587) * s * sweep
    rx = 1.21 - (xr - 587) * s * sweep
    return rx, fx

def mag_y(f):
    return MAG_TOP - f * (MAG_H - FLOOR_T)

def mag_frame(f, sweep=1.0):
    rx, fx = mag_edges(f, sweep)
    c = (rx + fx) / 2.0
    # local tangent lean: d(center)/d(y)
    df = 0.01
    r2, f2 = mag_edges(min(1.0, f + df), sweep); r1, f1 = mag_edges(max(0.0, f - df), sweep)
    dc = ((r2 + f2) - (r1 + f1)) / 2.0
    dy = -(min(1.0, f + df) - max(0.0, f - df)) * (MAG_H - FLOOR_T)
    th = math.atan2(dc, -dy)  # lean angle, positive = leaning forward going down
    return rx, fx, c, th

def mag_section(hw, w_half, rc=0.15, grooves=(), gdepth=0.10, gw=0.15, zbump=0.0):
    """Cross-section polygon in (u = front/back, z) : rounded-rectangle with rounded grooves on both sides."""
    rc = min(rc, w_half * 0.95)
    zu = w_half + zbump
    pts_top = []  # +z side, rear -> front
    pts_top.append((-hw + rc, zu))
    for gc, kind in grooves:
        a, b = gc - gw, gc + gw
        pts_top += [(a - 0.015, zu), (a + 0.03, zu - gdepth),
                    (b - 0.03, zu - gdepth), (b + 0.015, zu)]
    pts_top.append((hw - rc, zu))
    pts = list(pts_top)
    # front rounded edge (+u)
    for i in range(1, 7):
        a = math.pi / 2 - math.pi * i / 6
        pts.append((hw - rc + rc * math.cos(a), zu - rc + rc * math.sin(a)))
    # -z side, front -> rear
    bot = [(u, -z) for u, z in reversed(pts_top)]
    pts += bot
    # rear rounded edge (-u)
    for i in range(1, 7):
        a = -math.pi / 2 - math.pi * i / 6
        pts.append((-hw + rc + rc * math.cos(a), -(zu - rc) + rc * math.sin(a)))
    return pts

def loft_sections(name, rings):
    bm = bmesh.new()
    vs = [[bm.verts.new(V(*p)) for p in ring] for ring in rings]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new([vs[i][j], vs[i][k], vs[i + 1][k], vs[i + 1][j]])
    from mathutils.geometry import tessellate_polygon
    for ring, flip in ((vs[0], True), (vs[-1], False)):
        loop = [v.co.copy() for v in ring]
        tris = tessellate_polygon([loop])
        for tri in tris:
            f = [ring[i] for i in tri]
            bm.faces.new(f[::-1] if flip else f)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def build_usgi_mag(variant):
    reset(); MATS.clear()
    parts = []
    if variant == 'duramag':
        body_mat, dark_mat, fol_mat = 'alu_black', 'alu_black_dk', 'follower_orange'  # 3023001178CPD black / orange follower
        grooves = ((-0.56, 'g'), (0.30, 'g'))
        sweep = 0.92
    else:
        body_mat, dark_mat, fol_mat = 'alu_black', 'alu_black_dk', 'follower_olive'
        grooves = ((-0.50, 'g'), (0.36, 'g'))
        sweep = 1.0

    # stations from the lip-top plane down to the floor line
    fs = [0.0, 0.012, 0.03, 0.06, 0.074, 0.076, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.39, 0.43, 0.47, 0.51,
          0.55, 0.59, 0.63, 0.67, 0.71, 0.75, 0.79, 0.83, 0.87, 0.91, 0.95, 0.98, 1.0]
    rings = []
    for f in fs:
        rx, fx, c, th = mag_frame(f, sweep)
        hw = (fx - rx) / 2.0
        y = mag_y(f)
        # front lip step: front top corner lower
        sec = mag_section(hw, MAG_W / 2.0, grooves=grooves, gw=0.17, gdepth=(0.13 if f >= 0.075 else 0.0))
        ring = []
        for u, z in sec:
            # section plane tilted to stay square to the body axis
            ring.append((c + u * math.cos(th), y - u * math.sin(th), z))
        rings.append(ring)
    body = loft_sections('mag_body', rings)
    # open top: cut the mouth between the feed lips
    rx, fx, c, th = mag_frame(0.0, sweep)
    mouth = box('mouth', rx + 0.13, fx - 0.13, MAG_TOP - 0.62, MAG_TOP + 0.6, -MAG_W / 2.0 + 0.085, MAG_W / 2.0 - 0.085)
    boolean(body, mouth)
    # front lip is lower: cut the front portion of the top down by LIP_DROP
    boolean(body, box('fstep', 0.62, fx + 0.5, MAG_TOP - LIP_DROP, MAG_TOP + 0.6, -MAG_W, MAG_W))
    # mag-catch window on the left side (-z), upper body toward the front
    boolean(body, box('catch', 0.30, 0.72, -1.02, -0.66, -MAG_W / 2.0 - 0.2, -MAG_W / 2.0 + 0.16))
    parts.append(prep(body, body_mat, smooth=True))

    # follower: sits down between the lips (visible in the mouth, not a lid), with the raised
    # anti-tilt ridge along its length and a sloped nose toward the front
    frx, ffx = rx + 0.17, fx - 0.17
    fy0 = MAG_TOP - 0.62
    fol_poly = [(frx, fy0), (ffx, fy0), (ffx, MAG_TOP - LIP_DROP - 0.30),
                (ffx - 0.40, MAG_TOP - LIP_DROP - 0.25), (frx + 0.30, MAG_TOP - 0.24), (frx, MAG_TOP - 0.28)]
    fol = prism('follower', fol_poly, -MAG_W / 2.0 + 0.10, MAG_W / 2.0 - 0.10)
    ridge = box('ridge', frx + 0.55, ffx - 0.30, MAG_TOP - 0.30, MAG_TOP - 0.12, -0.11, 0.11)
    fol = join([fol, ridge])
    parts.append(prep(fol, fol_mat, bev=0.012, segs=1))

    # floorplate: the last loft ring (model coords), expanded slightly, extruded straight down
    rx_, fx_, c_, th_ = mag_frame(1.0, sweep)
    hw_ = (fx_ - rx_) / 2.0
    y_ = mag_y(1.0)
    last = [(c_ + u * math.cos(th_), y_ - u * math.sin(th_), z) for u, z in mag_section(hw_, MAG_W / 2.0)]
    cx = sum(p[0] for p in last) / len(last); cz = sum(p[2] for p in last) / len(last)
    def grow(p, d):
        dx, dz = p[0] - cx, p[2] - cz; L = math.hypot(dx, dz) or 1.0
        return (p[0] + dx / L * d, p[1], p[2] + dz / L * d)
    top = [grow(p, 0.02) for p in last]
    ytop = max(p[1] for p in last) + 0.01
    ybot = min(p[1] for p in last) - FLOOR_T
    bm = bmesh.new()
    vt = [bm.verts.new(V(p[0], ytop, p[2])) for p in top]
    vb = [bm.verts.new(V(p[0], ybot, p[2])) for p in top]
    n = len(top)
    for k in range(n):
        q = (k + 1) % n
        bm.faces.new([vt[k], vt[q], vb[q], vb[k]])
    from mathutils.geometry import tessellate_polygon
    for ring_, flip in ((vt, False), (vb, True)):
        loop = [v.co.copy() for v in ring_]
        for tri in tessellate_polygon([loop]):
            f = [ring_[t] for t in tri]
            bm.faces.new(f[::-1] if flip else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fp = _obj('floor', bm)
    parts.append(prep(fp, dark_mat, bev=0.008, segs=1))
    save_parts(parts, f'mags_{variant}.glb')


BUILDERS = {
    'lights_rein3':   build_rein3,
    'lights_plhv2':   build_plhv2,
    'lights_m340dft': build_m340dft,
    'lasers_iris3':   build_iris3,
    'mags_duramag':   lambda: build_usgi_mag('duramag'),
    'mags_surefeed':  lambda: build_usgi_mag('surefeed'),
}

for name, fn in BUILDERS.items():
    if ONLY is None or name in ONLY:
        fn()
print("DONE!")
