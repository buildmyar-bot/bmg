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
import sys, os, math, bpy, bmesh, json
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
        (1.48, 0.432), (1.62, 0.432), (1.64, 0.452), (2.30, 0.452),   # tube segment 1 (slightly raised), approx
        (2.32, 0.432), (2.62, 0.432), (2.64, 0.449), (3.30, 0.449),   # tube segment 2, approx
        (3.32, 0.432), (3.82, 0.432),                                # tube to shoulder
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
        (3.22, 0.500), (3.44, 0.500), (3.46, 0.575),                  # stepped collar (short step, not a cone), approx
        (L - 0.05, 0.560), (L, 0.528), (L, 0.480),                    # near-straight head, slightly narrower
        (L - 0.22, 0.502), (L - 0.22, 0.000)
    ]
    body = lathe_x_at('body', prof, segs=48)
    # 6 clean longitudinal round-ended flutes along the PLHv2 head
    for i in range(6):
        a = 2 * math.pi * i / 6
        fl = box('fl', 3.74, 4.92, -0.082, 0.082, 0.515, 0.78)
        e1 = cyl('e1', (3.74, 0, 0.645), 'z', 0.082, 0.24, 16)
        e2 = cyl('e2', (4.92, 0, 0.645), 'z', 0.082, 0.24, 16)
        for f in (fl, e1, e2):
            f.rotation_euler = (a, 0, 0); apply_all(f)
            boolean(body, f)
    parts.append(prep(body, 'body'))

    # Two signature Modlite Scout mounting lugs — protruding ONLY on -z side (flush on +z side like plhv2_1.png!)
    for x0, x1 in ((1.18, 1.50), (2.06, 2.38)):
        collar = octo_x(0.47, x0 - 0.03, x1 + 0.03, n=6, rot=math.pi / 6)   # hex clamp ring, taller along axis, approx
        tab = box('tab', x0 + 0.01, x1 - 0.01, -0.25, 0.25, -0.72, -0.28)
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
    # Profile re-traced from _refs/m340_side.jpg top edge (axis row ~499.5, bezel radius ~165.5 px = 0.629 in), approx.
    # Order along x from tail (x=0) to bezel (x=L). Body only, no mount.
    prof = [
        (0.07, 0.000), (0.07, 0.300), (0.00, 0.320), (0.00, 0.440),
        (0.03, 0.485), (0.46, 0.485),                 # tailcap (wider than neck)
        (0.47, 0.440), (0.50, 0.380),
        (0.52, 0.372), (0.98, 0.372),                 # narrow knurled neck
        (1.00, 0.440), (1.04, 0.452),
        (1.05, 0.452), (2.36, 0.452),                 # body tube, nearly constant diameter
        (2.37, 0.500), (2.50, 0.500),                 # stepped ring
        (2.51, 0.522), (2.80, 0.522),                 # stepped ring
        (2.81, 0.545), (3.10, 0.545),                 # stepped ring
        (3.11, 0.520), (3.30, 0.522),                 # groove
        (3.31, 0.540), (3.62, 0.540),                 # faceted section behind bezel (round core)
        (3.63, 0.629), (L, 0.629),                    # bezel
        (L, 0.560), (L - 0.22, 0.560), (L - 0.22, 0.000)
    ]
    body = lathe_x_at('body', prof, segs=64)
    # tailcap cutouts (scallops) around the tail rim, and lanyard hole
    for k in range(6):
        a_ = 2 * math.pi * k / 6 + math.pi / 6
        cc = cyl('cut', (0.10, 0, 0), 'x', 0.075, 0.30, 12)
        cc.location = (0, -0.50 * math.sin(a_), 0.50 * math.cos(a_))
        bpy.context.view_layer.update()
        cc.data.transform(cc.matrix_world); cc.matrix_world.identity()
        boolean(body, cc)
    # round side holes through the tailcap wall (m340_rear.png), approx
    for k in range(4):
        a_ = 2 * math.pi * k / 4 + math.pi / 4
        hh = cyl('hole', (0.27, 0, 0), (0, math.sin(a_), math.cos(a_)), 0.06, 1.3, 12)
        boolean(body, hh)
    boolean(body, cyl('lh', (0.30, 0.0, 0.0), 'z', 0.045, 1.4, 12))
    parts.append(prep(body, 'body'))
    # faceted section: 8 flat facets, tapering rearward from the bezel (traced from m340_side.jpg), approx
    bm = bmesh.new()
    rings = []
    for xx, rr in ((3.31, 0.585), (3.625, 0.612)):
        rings.append([bm.verts.new(V(xx, rr * math.sin(2 * math.pi * (k + 0.5) / 8), rr * math.cos(2 * math.pi * (k + 0.5) / 8))) for k in range(8)])
    for k in range(8):
        j = (k + 1) % 8
        bm.faces.new([rings[0][k], rings[0][j], rings[1][j], rings[1][k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts.append(prep(_obj('fac', bm), 'body', smooth=False))
    # knurl: narrow neck with axial ridges
    kn = cyl('knurl', (0.75, 0, 0), 'x', 0.376, 0.44, 40)
    ko = [kn]
    for k in range(28):
        a_ = 2 * math.pi * k / 28
        rb = box('kr', 0.54, 0.96, -0.012, 0.012, 0.36, 0.392)
        rb.rotation_euler = (a_, 0, 0)
        bpy.context.view_layer.update()
        rb.data.transform(rb.matrix_world); rb.matrix_world.identity()
        ko.append(rb)
    parts.append(prep(join(ko), 'knurl', smooth=False))
    parts.append(prep(cyl('btn', (0.075, 0, 0), 'x', 0.27, 0.05, 28), 'rubber'))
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
    """Stage 1 rough, pass 4. Housing rebuilt as one chamfered slab-sided block (not two tubes).
    Published 3.20 L x 1.97 W x 1.34 H. All feature positions/sizes below are traced from
    iris3_1/2/4/5 and are approx. Frame: +x muzzle, y=0 rail top, +z shooter's right.
    Front view (iris3_2): blue illuminator on image left (= +z), ribbed battery cap on image right (= -z).
    iris3_4/3/5 show the -z (battery) flank: small slotted dial near the rear, badge strip, and the
    open illuminator flip cap swung forward/outboard at the front."""
    reset(); MATS.clear()
    parts = []
    XR, XF = -1.58, 0.98          # housing rear / front faces (approx)
    HW = 0.90                    # housing half width (approx)
    YB, YT = 0.12, 1.20          # housing bottom / top (approx)
    CT, CB = 0.17, 0.09          # top / bottom edge chamfers (approx)
    def vchamfer(ob, sx, sz, c):
        # vertical edge at (sx, sz*HW): cut with a box rotated 45 deg about the vertical (model y = blender z)
        w = box('chv', -0.2, 0.2, YB - 0.2, YT + 0.2, -0.2, 0.2)
        w.rotation_euler = (0, 0, math.radians(45)); apply_all(w)
        # shift so the cut removes a corner of size c: move outward along the diagonal
        d = 0.2 * math.sqrt(2) - c / math.sqrt(2)
        ox = (1 if sx > 0 else -1); oz = sz
        w.location = (sx + ox * d, -oz * (HW + d), 0); apply_all(w)
        boolean(ob, w)
    # pass 7: body from masses - battery bay (-z, chamfered top), rounded emitter tube (+z), lower valley between
    # front/middle cross-section (z, y), approx, traced from iris3_1 / iris3_5
    sec = [(-HW + CB, YB), (HW - 0.06, YB), (HW, YB + 0.10),
           (HW, 0.70)]
    # rounded emitter tube on +z: arc from (HW, 0.70) over the top to the valley
    import math as _m
    cz, cy, rr = 0.47, 0.70, 0.49
    for k in range(1, 13):
        t = _m.radians(0 + 150 * k / 12)
        sec.append((cz + rr * _m.cos(t), cy + rr * _m.sin(t)))
    sec += [(0.10, 0.95), (-0.22, 0.95),                         # valley floor
            (-0.30, 1.06), (-0.36, YT),                           # step up to battery bay top
            (-HW + CT, YT), (-HW, YT - CT), (-HW, YB + CB)]
    core = xprism('core', sec, -0.78, XF)
    # taller full-width rear section
    RT = YT + 0.08
    rsec = [(-HW + CB, YB - 0.02), (HW - CB, YB - 0.02), (HW, YB + CB), (HW, RT - CT), (HW - CT, RT),
            (-HW + CT, RT), (-HW, RT - CT), (-HW, YB + CB)]
    rear = xprism('rear', rsec, XR, -0.70)
    for sz in (-1, 1):
        vchamfer(rear, XR, sz, 0.30)
        vchamfer(rear, -0.70, sz, 0.10)
    for sx in (XF,):
        for sz in (-1, 1):
            vchamfer(core, sx, sz, 0.10)
    w = box('chr', -0.12, 0.12, -0.12, 0.12, -1.2, 1.2)
    w.rotation_euler = (0, math.radians(45), 0); apply_all(w)
    d = 0.12 * math.sqrt(2) - 0.18 / math.sqrt(2)
    w.location = (XR - d, 0, RT + d); apply_all(w)
    boolean(rear, w)
    # shallow arch cut out of the bottom edge of the rear section (across z), approx
    bevel(rear, 0.11, 5, 30)   # detail pass: rounded rear shoulders
    core = join([core, rear])
    parts.append(prep(core, 'body', bev=0.008, segs=1, ang=30))

    # stepped angular side panels (shallow raised plates with angled ends), both flanks
    pan_l = [(-1.36, 0.36), (-1.24, 0.26), (0.22, 0.26), (0.36, 0.38), (0.36, 0.86),
             (0.22, 0.98), (-1.22, 0.98), (-1.36, 0.86)]
    parts.append(prep(prism('panel_l', pan_l, -HW - 0.06, -HW + 0.01), 'body', bev=0.008, segs=1))
    pan_r = [(-1.36, 0.36), (-1.24, 0.26), (0.50, 0.26), (0.64, 0.38), (0.64, 0.86),
             (0.50, 0.98), (-1.22, 0.98), (-1.36, 0.86)]
    parts.append(prep(prism('panel_r', pan_r, HW - 0.01, HW + 0.06), 'body', bev=0.008, segs=1))
    # raised rounded badge strip on the -z panel
    parts.append(prep(box('badge', -0.62, 0.02, 0.50, 0.68, HW + 0.03, HW + 0.06), 'knurl', bev=0.015, segs=2))
    # small slotted dial on the -z flank, rear half
    # pass 8: large R turret set into the -z flank: raised outer ring, recessed dial face, coin slot, two index dots (approx)
    DT = (-0.97, 0.62)
    parts.append(prep(cyl('dring', (DT[0], DT[1], HW + 0.075), 'z', 0.285, 0.07, 36), 'body', bev=0.01, segs=1))
    parts.append(prep(cyl('dial', (DT[0], DT[1], HW + 0.105), 'z', 0.215, 0.05, 32), 'dark', bev=0.008, segs=1))
    parts.append(prep(box('dialslot', DT[0] - 0.15, DT[0] + 0.15, DT[1] - 0.022, DT[1] + 0.022, HW + 0.12, HW + 0.14), 'screw'))
    for a in (150, 30):
        aa = math.radians(a)
        parts.append(prep(cyl('ddot', (DT[0] + 0.25 * math.cos(aa), DT[1] + 0.25 * math.sin(aa), HW + 0.111), 'z', 0.018, 0.012, 10), 'screw'))

    # front stubs
    iy, iz = 0.64, 0.46          # illuminator axis (+z)
    by, bz = 0.64, -0.46         # battery axis (-z)
    parts.append(prep(lathe_x_at('illum', [(0.90, 0.0), (0.90, 0.40), (1.12, 0.40), (1.12, 0.0)], iy, iz, segs=40), 'body'))
    parts.append(prep(lobed_ring_x('focus', 1.10, 1.46, 0.43, iy, iz, lobes=12, depth=0.035), 'knurl'))
    parts.append(prep(lathe_x_at('illbezel', [(1.46, 0.0), (1.46, 0.39), (1.55, 0.39), (1.58, 0.35),
                                             (1.58, 0.32), (1.48, 0.32), (1.48, 0.0)], iy, iz, segs=40), 'body'))
    parts.append(prep(cyl('ill_lens', (1.49, iy, iz), 'x', 0.32, 0.02, 36), 'lens'))
    # detail pass: cluster of lenses behind the blue glass (iris3_2): one large lens toward the battery side,
    # two smaller ones on the outer side, each a dark ring with a domed blue centre. approx positions.
    ring_m_done = False
    for (dy, dz, rr) in ((-0.02, -0.11, 0.125), (0.10, 0.13, 0.072), (-0.11, 0.12, 0.060)):
        ring = cyl('lensring', (1.503, iy + dy, iz + dz), 'x', rr + 0.018, 0.012, 28)
        parts.append(prep(ring, 'dark'))
        dome = cyl('lensdome', (1.510, iy + dy, iz + dz), 'x', rr, 0.012, 28)
        parts.append(prep(dome, 'lens'))
    # front ring knurling: radial teeth around the illuminator bezel (iris3_2), approx
    for i in range(18):
        an = 2 * math.pi * i / 18
        tb = box('ftooth', 1.465, 1.545, -0.022, 0.022, 0.385, 0.425)
        tb.rotation_euler = (an, 0, 0)
        bpy.context.view_layer.update()
        tb.data.transform(tb.matrix_world); tb.matrix_world.identity()
        for v in tb.data.vertices:
            v.co.y -= iz; v.co.z += iy
        parts.append(prep(tb, 'knurl', smooth=False))
    # flip-open illuminator lens cap swung open around to the battery (-z) flank at the front, face pointing
    # outboard toward -z, so it reads face-on in the battery-flank side views (iris3_4 / iris3_5), approx
    ccx, ccy, ccz = 0.72, 0.48, 1.00     # cap centre (approx)
    cap = cyl('cap', (ccx, ccy, ccz), 'z', 0.54, 0.10, 48)
    # raised outer rim ring on the cap face (iris3_4 shows a rim around the flip cap), approx
    rim = cyl('caprim', (ccx, ccy, ccz - 0.055), 'z', 0.535, 0.035, 48)
    boolean(rim, cyl('rimhole', (ccx, ccy, ccz - 0.055), 'z', 0.455, 0.08, 48))
    caprim = rim
    caprim2 = cyl('caprim2', (ccx, ccy, ccz + 0.055), 'z', 0.50, 0.02, 48)
    # hinge barrel on the lower front of the battery stub, arm running out to the cap edge
    hinge = cyl('hinge', (1.02, 0.16, 0.86), 'x', 0.11, 0.46, 18)
    arm = box('cap_arm', 0.86, 1.16, 0.12, 0.36, 0.70, 1.02)
    knuck = cyl('knuckle', (1.02, 0.20, 1.00), 'x', 0.07, 0.16, 16)
    parts.append(prep(join([hinge, arm, knuck, cap]), 'rubber', bev=0.012, segs=1))
    parts.append(prep(caprim, 'dark', bev=0.006, segs=1))
    parts.append(prep(caprim2, 'dark', bev=0.006, segs=1))
    # small round button on top of the illuminator near the front
    parts.append(prep(cyl('illbtn', (1.25, iy + 0.40, iz + 0.02), 'y', 0.12, 0.06, 24), 'rubber', bev=0.008, segs=1))

    # battery stub with ribbed round cap
    parts.append(prep(lathe_x_at('batt', [(0.90, 0.0), (0.90, 0.40), (1.14, 0.40), (1.14, 0.0)], by, bz, segs=40), 'body'))
    parts.append(prep(lobed_ring_x('batcap', 1.12, 1.52, 0.43, by, bz, lobes=14, depth=0.03), 'knurl'))
    parts.append(prep(lathe_x_at('batcapf', [(1.52, 0.0), (1.52, 0.40), (1.60, 0.36), (1.60, 0.0)], by, bz, segs=36), 'body'))

    # top deck (iris3_2/3/5): big round FIRE pad with raised rim (rear, -z), ringed U turret with coin slot (rear, +z),
    # recessed centre channel with a stepped ribbed slider between the tubes, small front button (approx)
    FX, FZ = -1.02, -0.30
    parts.append(prep(cyl('firerim', (FX, RT + 0.015, FZ), 'y', 0.31, 0.035, 36), 'body', bev=0.006, segs=1))
    parts.append(prep(cyl('fire', (FX, RT + 0.035, FZ), 'y', 0.255, 0.05, 32), 'rubber', bev=0.012, segs=1))
    UX, UZ = -1.00, 0.37
    parts.append(prep(cyl('utrim', (UX, RT + 0.012, UZ), 'y', 0.25, 0.03, 36), 'body', bev=0.006, segs=1))
    parts.append(prep(cyl('mode', (UX, RT + 0.035, UZ), 'y', 0.20, 0.05, 28), 'dark', bev=0.008, segs=1))
    parts.append(prep(box('modeslot', UX - 0.14, UX + 0.14, RT + 0.055, RT + 0.075, UZ - 0.02, UZ + 0.02), 'screw'))
    # recessed centre channel: shallow dark floor strip, with a stepped slider block
    parts.append(prep(box('chan', -0.72, 0.42, 0.92, 0.955, -0.22, 0.24), 'dark', bev=0.004, segs=1))
    parts.append(prep(box('cblock', -0.60, 0.30, 0.95, 1.09, -0.20, 0.22), 'knurl', bev=0.015, segs=1))
    parts.append(prep(box('cstep', -0.50, 0.20, 1.09, 1.115, -0.15, 0.17), 'dark', bev=0.006, segs=1))
    parts.append(prep(cyl('btn2', (0.58, YT + 0.02, -0.30), 'y', 0.12, 0.06, 24), 'rubber', bev=0.008, segs=1))
    # rear face (fix round): rounded housing, two round selector bosses, longer paddle levers that stay
    # within the side outline (they lie along the rear face, angled like iris3_5), approx
    # detail pass: rear selectors like iris3_5 - round hub on the rear face, flat lever blade angled up and
    # outward, rounded tip. Kept thin so nothing sticks out past the rear face. approx
    import mathutils
    for sz, ang in ((-0.32, -30), (0.30, -30)):
        boss = cyl('rboss', (XR - 0.012, 0.66, sz), 'x', 0.25, 0.024, 32)
        parts.append(prep(boss, 'body', bev=0.006, segs=1))
        hub = cyl('rhub', (XR - 0.004, 0.66, sz), 'x', 0.15, 0.030, 28)
        # blade: rounded-end lever in the rear plane, from hub upward
        bl = []
        wdt = 0.075
        L0, L1 = -0.02, 0.40
        for k in range(9):
            t = math.pi * k / 8
            bl.append((wdt * math.cos(t), L1 + wdt * math.sin(t)))
        for k in range(9):
            t = math.pi + math.pi * k / 8
            bl.append((wdt * 0.8 * math.cos(t), L0 + wdt * 0.8 * math.sin(t)))
        pad = prism('paddle', bl, 0, 1)   # prism: polygon in (x, y) extruded z0..z1 -> remap below
        # prism gives model x = poly x, model y = poly y, model z = extrusion. Want: poly x -> model z, poly y -> model y, extrusion -> model x
        for v in pad.data.vertices:
            bx, by, bz = v.co.x, v.co.y, v.co.z   # blender coords = (mx, -mz, my)
            mx, my, mz = bx, bz, -by
            # reinterpret: original poly (px, py) -> mx=px, my=py ; extrusion -> mz
            px, py, ex = mx, my, mz
            nmx, nmy, nmz = XR - 0.030 + ex * 0.024, 0.66 + py, sz + px
            v.co = V(nmx, nmy, nmz)
        piv = V(XR - 0.05, 0.66, sz)
        Rm = mathutils.Matrix.Rotation(math.radians(ang), 4, 'X')
        pad.data.transform(mathutils.Matrix.Translation(piv) @ Rm @ mathutils.Matrix.Translation(-piv))
        slot = box('pslot', XR - 0.026, XR - 0.020, 0.66 - 0.016, 0.66 + 0.016, sz - 0.08, sz + 0.08)
        parts.append(prep(join([hub, pad]), 'dark', bev=0.006, segs=1))
        parts.append(prep(slot, 'screw'))
    # rear underside: two rounded lower lobes with a shallow scallop between them (iris3_5), approx
    for sz in (-0.62, 0.62):
        lobe = cyl('lobe', (XR + 0.16, 0.10, sz), 'x', 0.17, 0.30, 24)
        parts.append(prep(lobe, 'body', bev=0.01, segs=1))
    web = box('web', XR, XR + 0.31, 0.02, 0.14, -0.62, 0.62)
    parts.append(prep(web, 'body', bev=0.01, segs=1))
    # corner screws on the rear face
    for sx_, sy_ in ((-0.72, 1.10), (0.72, 1.10), (-0.74, 0.30), (0.74, 0.30)):
        parts.append(prep(cyl('rsc', (XR - 0.006, sy_, sx_), 'x', 0.045, 0.014, 14), 'screw'))
        parts.append(prep(box('rscs', XR - 0.016, XR - 0.008, sy_ - 0.008, sy_ + 0.008, sx_ - 0.036, sx_ + 0.036), 'dark'))

    # low Picatinny clamp, mostly tucked under the body (iris3_4): short jaw block, small round cross-bolt
    # head showing on the battery flank just below the body, near mid-body (approx)
    clamp = box('clamp', -0.70, 0.30, -0.12, 0.13, -0.40, 0.40)
    boolean(clamp, box('rslot', -0.75, 0.35, -0.18, -0.01, -0.30, 0.30))
    parts.append(prep(clamp, 'mount', bev=0.012, segs=1))
    parts.append(prep(cyl('bolt', (-0.20, 0.02, 0.50), 'z', 0.105, 0.12, 20), 'screw', bev=0.008, segs=1))
    parts.append(prep(cyl('boltpost', (-0.20, 0.02, 0.42), 'z', 0.06, 0.08, 14), 'screw'))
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


# ===== pass 3 mags (from traced sf_upright.png) =====
OUT = OUT_DIR
S = 555 / 2.42           # px per inch, uniform
Y_TOP = 150.0            # image row of the front feed-lip top
X_REAR = 1143.0          # image column of the upper rear edge
TOP = 0.36
W = 0.89                 # body width, approx

# traced edges (image row, front col, rear col) from sf_upright.png
TR = [[150, 589, 1123], [170, 586, 1123], [190, 587, 1126], [210, 587, 1144], [230, 588, 1143], [250, 588, 1145], [270, 589, 1144], [290, 589, 1143], [310, 589, 1143], [330, 590, 1143], [350, 590, 1143], [370, 590, 1143], [390, 591, 1143], [410, 591, 1144], [430, 592, 1143], [450, 592, 1144], [470, 592, 1143], [490, 593, 1143], [510, 593, 1144], [530, 593, 1143], [550, 594, 1144], [570, 594, 1143], [590, 594, 1143], [610, 595, 1143], [630, 595, 1143], [650, 596, 1143], [670, 596, 1143], [690, 596, 1142], [710, 595, 1142], [730, 595, 1141], [750, 594, 1139], [770, 593, 1138], [790, 592, 1137], [810, 590, 1135], [830, 589, 1134], [850, 587, 1132], [870, 585, 1130], [890, 583, 1128], [910, 580, 1125], [930, 577, 1123], [950, 575, 1120], [970, 571, 1117], [990, 568, 1114], [1010, 564, 1111], [1030, 560, 1107], [1050, 556, 1104], [1070, 552, 1100], [1090, 547, 1096], [1110, 542, 1091], [1130, 537, 1087], [1150, 532, 1082], [1170, 526, 1078], [1190, 521, 1073], [1210, 515, 1068], [1230, 509, 1062], [1250, 503, 1057], [1270, 498, 1051], [1290, 492, 1045], [1310, 486, 1039], [1330, 480, 1033], [1350, 474, 1027], [1370, 469, 1021], [1390, 463, 1014], [1410, 457, 1008], [1430, 451, 1002]]
ys = np.array([t[0] for t in TR], float)
fxs = np.array([t[1] for t in TR], float)
rxs = np.array([t[2] for t in TR], float)
# straighten the slight photo drift: upper rear is vertical; upper front drifts ~7px over 500 rows -> flatten

def to_model(yimg, ximg):
    return (X_REAR - ximg) / S - 1.21, TOP - (yimg - Y_TOP) / S

def edges_at_y(yimg):
    if yimg > 1430:   # extrapolate straight lower section (photo bottom edge is floorplate)
        f = float(np.interp(1430, ys, fxs)) - 0.29 * (yimg - 1430)
        r = float(np.interp(1430, ys, rxs)) - 0.28 * (yimg - 1430)
    else:
        f = float(np.interp(yimg, ys, fxs)); r = float(np.interp(yimg, ys, rxs))
    if yimg < 210: r = 1143.0
    fx, _ = to_model(yimg, f); rx, _ = to_model(yimg, r)
    return rx, fx

def ymodel(yimg):
    return TOP - (yimg - Y_TOP) / S

# floor seam: line through front seam corner; perpendicular to lower axis (lean 15.8 deg)
LEAN = math.radians(15.8)
SEAM_F = to_model(1446, 448)     # front corner where body meets floorplate
FLOOR_T = 0.12                  # floorplate thickness along axis, approx
FP_SHIFT = 0.0

def seam_y(x):
    # seam line perpendicular to axis: axis direction going down = (sin LEAN, -cos LEAN); perpendicular slope dy/dx = tan(LEAN)
    return SEAM_F[1] + (x - SEAM_F[0]) * math.tan(LEAN)

VARIANT = 'duramag'
# Rib layouts traced from photos (approx). c = centre fraction of depth from front; w = half width (fraction).
# kind 'g' = pressed-in groove, 'r' = raised rib. depth in inches.
RIBSETS = {
    # broad, softly rounded pressed ribs (fix round 2026-12-29); c = centre fraction from front, hwd = half width fraction
    'duramag':  [(0.17, 0.085, 'r', 0.085), (0.47, 0.100, 'r', 0.090), (0.78, 0.090, 'r', 0.085)],
    'surefeed': [(0.30, 0.062, 'r', 0.080), (0.66, 0.062, 'r', 0.080)],
}
CORNER_R = 0.13     # sheet-metal corner radius, approx
def section(rx, fx, hw_extra=0.0, ribs=True, rib_h=0.10, spine=True):
    """Cross-section (u along depth, z across width). u=-hw rear, +hw front. Rectangular sheet-metal box:
    flat side faces, flat front and rear faces, modest corner radii, pressed ribs per variant."""
    hw = (fx - rx) / 2 + hw_extra
    wz = W / 2 + hw_extra
    rc = CORNER_R
    depth = 2 * hw
    RS = RIBSETS[VARIANT]
    def zof(u):
        z = wz
        ff = (hw - u) / depth          # 0 at front, 1 at rear
        if ribs:
            for c, hwd, kind, dep in RS:
                d = abs(ff - c)
                if d < hwd:
                    t = 0.5 * (1 + math.cos(math.pi * d / hwd))    # smooth rounded profile
                    if VARIANT == 'surefeed':
                        # crisp pressed rib: flat-ish crown, steep shoulders (detail pass)
                        u = d / hwd
                        t = 1.0 if u < 0.45 else 0.5 * (1 + math.cos(math.pi * (u - 0.45) / 0.55))
                    z += (dep if kind == 'r' else -dep) * t
        return z
    side = []
    N = 96
    u0, u1 = -hw + rc, hw - rc
    for i in range(N + 1):
        u = u0 + (u1 - u0) * i / N
        side.append((u, zof(u)))
    zf = wz - rc
    pts = list(side)                                   # rear->front on +z side
    K = 5
    for i in range(1, K + 1):                          # front +z corner
        a = math.pi / 2 - (math.pi / 2) * i / K
        pts.append((hw - rc + rc * math.cos(a), zf + rc * math.sin(a)))
    for i in range(1, K + 1):                          # front -z corner
        a = -(math.pi / 2) * i / K
        pts.append((hw - rc + rc * math.cos(a), -zf + rc * math.sin(a)))
    pts += [(u, -z) for u, z in reversed(side)]         # front->rear on -z side
    for i in range(1, K + 1):                          # rear -z corner
        a = -math.pi / 2 - (math.pi / 2) * i / K
        pts.append((-hw + rc + rc * math.cos(a), -zf + rc * math.sin(a)))
    for i in range(1, K):                              # rear +z corner
        a = math.pi + (math.pi / 2) * i / K
        pts.append((-hw + rc + rc * math.cos(a), zf + rc * math.sin(a)))
    return pts

def ring_at(yimg, extra=0.0, ribs=True):
    rx, fx = edges_at_y(yimg)
    c = (rx + fx) / 2
    # local tangent lean
    d = 12
    r2, f2 = edges_at_y(min(1700, yimg + d)); r1, f1 = edges_at_y(max(150, yimg - d))
    dc = ((r2 + f2) - (r1 + f1)) / 2
    dy = -(min(1700, yimg + d) - max(150, yimg - d)) / S
    th = math.atan2(dc, -dy)
    if HORIZ: th = 0.0
    y = ymodel(yimg)
    out = []
    for u, z in section(rx, fx, extra, ribs=ribs):
        out.append((c + u * math.cos(th), y - u * math.sin(th), z))
    return out, th, c

def loft(name, rings, cap0=True, cap1=True):
    bm = bmesh.new()
    vs = [[bm.verts.new(V(*p)) for p in r] for r in rings]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new([vs[i][j], vs[i][k], vs[i + 1][k], vs[i + 1][j]])
    from mathutils.geometry import tessellate_polygon
    for ring, flip, on in ((vs[0], True, cap0), (vs[-1], False, cap1)):
        if not on: continue
        loop = [v.co.copy() for v in ring]
        for tri in tessellate_polygon([loop]):
            f = [ring[i] for i in tri]
            bm.faces.new(f[::-1] if flip else f)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

MATS3 = {}
HORIZ = True
def M3(name, rgb, met, rough):
    if name not in MATS3: MATS3[name] = material(name, rgb, met, rough)
    return MATS3[name]

def setm(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(m); return ob

def build_mag3(variant):
    global VARIANT
    VARIANT = variant
    reset(); MATS3.clear()
    body_m = M3('alu_black', (0.016, 0.016, 0.018), 0.22, 0.36)
    floor_m = M3('alu_black_dk', (0.022, 0.023, 0.025), 0.5, 0.48)
    if variant == 'duramag':
        fol_m = M3('follower_orange', (0.80, 0.13, 0.005), 0.0, 0.55)
    else:
        fol_m = M3('follower_olive', (0.30, 0.31, 0.19), 0.0, 0.6)
    parts = []
    # stations: image rows, plus the seam
    rows = [150, 156, 170, 190, 210, 240, 320, 420, 520, 620, 700, 760, 820, 880, 940, 1000, 1060, 1120, 1180, 1240, 1300, 1360, 1420, 1460, 1520, 1600, 1680]
    RIB_END_ROW = 1390
    rows = sorted(set(rows + [RIB_END_ROW, RIB_END_ROW + 14]))
    rings = []
    for r in rows:
        ring, th, c = ring_at(r, ribs=(175 <= r <= RIB_END_ROW))
        rings.append(ring)
    # last ring: on the seam plane. build ring from edges at the seam height per edge
    body = loft('body', rings)
    # cut everything below the seam plane
    big = box('cut', -4, 5, -12, 0, -2, 2)
    # seam plane: rotate big box so its top face lies on seam
    # box top at y=0; rotate about z(model)? easier: build prism
    bpy.data.objects.remove(big)
    cutter = prism('seamcut', [(-4, -12), (5, -12), (5, seam_y(5)), (-4, seam_y(-4))], -2, 2)
    bpy.data.objects.remove(cutter)
    # bisect instead of boolean (boolean wiped the lofted body)
    bm = bmesh.new(); bm.from_mesh(body.data)
    p0 = V(0, seam_y(0), 0)
    n = V(math.sin(LEAN), -math.cos(LEAN), 0)   # points down along axis
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=p0, plane_no=n, clear_outer=True, clear_inner=False)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(body.data); bm.free()
    cutter = None
    _vs=[v.co for v in body.data.vertices]
    print('PRE', round(min(v.z for v in _vs),3), round(max(v.z for v in _vs),3), 'seam rear', round(seam_y(-1.2),3), 'seam front', round(seam_y(1.8),3))
    if cutter is not None: boolean(body, cutter)
    print('AFTERBOOL', len(body.data.vertices), len(body.data.polygons))
    _vs=[v.co for v in body.data.vertices]
    print('POST', round(min(v.z for v in _vs),3), len(_vs))
    # ---- open mouth and feed lips
    rx, fx = edges_at_y(200)
    wall = 0.075
    mouth = box('mouth', rx + 0.17, fx - 0.17, TOP - 0.75, TOP + 0.5, -0.325, 0.325)   # open top
    boolean(body, mouth)
    # front lip lower than rear lip: cut front part of top down
    boolean(body, box('fcut', 0.55, fx + 0.6, TOP - 0.0, TOP + 0.6, -W, W))
    # fix round: drop the flat top rim of the body walls so the rounded rolled lips form the top edge
    boolean(body, box('rimcut', rx - 0.3, fx + 0.3, TOP - 0.07, TOP + 0.6, -W - 0.3, W + 0.3))
    # feed lips (detail pass): thin sheet-metal lips. Outer wall continues the body, the sheet rolls over a
    # rounded crown and hooks inward and down over the follower. Rear ~62% tall; front section lower; front open. approx
    hwz = W / 2
    def curl_profile(sz, drop, reach):
        t = 0.024
        zo = hwz + 0.004
        zi = zo - t
        yb = TOP - 0.46
        Rc = 0.040
        cy = TOP - 0.030 - drop
        cz = zo - Rc
        P = [(zi, yb), (zo, yb), (zo, cy)]
        # roll over the crown and keep turning inward-down: arc from 0 to 150 deg
        for k in range(1, 11):
            an = math.radians(150 * k / 10)
            P.append((cz + Rc * math.cos(an), cy + Rc * math.sin(an)))
        # end of outer arc
        ex, ey = cz + Rc * math.cos(math.radians(150)), cy + Rc * math.sin(math.radians(150))
        # hook continues inward and down to the tip
        tip_z = cz - reach
        tip_y = ey - 0.11
        P += [(ex - reach * 0.45, ey - 0.045), (tip_z, tip_y), (tip_z + 0.012, tip_y - 0.012)]
        # inner surface back up and out to the inner wall
        ri = Rc - t
        P += [(tip_z + t + 0.01, tip_y + 0.02), (ex - reach * 0.45 + 0.01, ey - 0.045 + t), (ex + t * 0.5, ey + t * 0.85)]
        for k in range(9, -1, -1):
            an = math.radians(150 * k / 10)
            if an < 80: continue
            P.append((cz + ri * math.cos(an), cy + ri * math.sin(an)))
        P.append((zi, cy))
        return [(z * sz, y) for z, y in P]
    x_rear0 = rx + 0.05
    x_step = rx + 0.62 * (fx - rx)
    x_front1 = fx - 0.06
    for sz in (-1, 1):
        body = join([body, xprism('lip_rear', curl_profile(sz, 0.0, 0.19), x_rear0, x_step)])
        body = join([body, xprism('lip_front', curl_profile(sz, 0.13, 0.14), x_step - 0.005, x_front1)])
    # rear lip bridge across the back, curled forward over the follower
    rb = [(TOP - 0.02, rx + 0.02), (TOP + 0.012, rx + 0.02), (TOP + 0.012, rx + 0.10), (TOP - 0.03, rx + 0.20),
          (TOP - 0.09, rx + 0.21), (TOP - 0.07, rx + 0.12), (TOP - 0.02, rx + 0.08)]
    # prism in side plane (x, y): polygon list is (x, y)
    body = join([body, prism('lip_back', [(x, y) for y, x in rb], -hwz + 0.06, hwz - 0.06)])
    # mag-catch slot on left side (-z), upper body, toward the rear (photo: slot right of centre)
    # catch hole near top front (photo: right side), cut through the wall
    fr0_, ff0_ = edges_at_y(300)
    # both mags: slot on -z, toward the rear (detail pass: DuraMag slot moved back to the SureFeed side)
    SL0, SL1 = fr0_ + 0.30, fr0_ + 0.62
    zs = -1
    za, zb = sorted((zs * (W / 2 + 0.2), zs * (W / 2 - 0.26)))
    slot = box('slot', SL0, SL1, TOP - 0.95, TOP - 0.62, za, zb)   # through the wall
    boolean(body, slot)
    ia, ib = sorted((zs * (W / 2 - 0.012), zs * (W / 2 - 0.045)))   # dark backing just inside the outer wall (detail pass)
    ins = box('slotdark', SL0 + 0.005, SL1 - 0.005, TOP - 0.945, TOP - 0.625, ia, ib)
    clean(ins); setm(ins, M3('slot_dark', (0.004, 0.004, 0.005), 0.0, 0.9))
    parts.append(ins)
    if variant == 'duramag':
        dim = cyl('dimple', ((SL0 + SL1) / 2 + 0.02, TOP - 1.12, -(W / 2 + 0.035)), 'z', 0.06, 0.05, 16)   # shallow dimple beside the slot, -z
        boolean(body, dim)
    clean(body); finish_normals(body, 40); setm(body, body_m)
    parts.append(body)

    # ---- follower (detail pass): held up under the curled lips.
    # DuraMag: raised rear block, long centre ridge with transverse notch, lower side ledges (duramag_1178_orange), approx.
    # SureFeed: light olive follower, gently crowned, approx.
    fr0, ff0 = rx + 0.13, fx - 0.13
    if variant == 'duramag':
        fol = prism('fol', [(fr0, TOP - 0.75), (ff0, TOP - 0.75), (ff0, TOP - 0.20), (fr0, TOP - 0.18)], -0.35, 0.35)
        # side ledges: flat strips along each side, a little above the platform, ending before the rear block
        for z0, z1 in ((-0.35, -0.15), (0.15, 0.35)):
            fol = join([fol, prism('ledge', [(fr0 + 0.62, TOP - 0.19), (ff0 - 0.02, TOP - 0.19), (ff0 - 0.02, TOP - 0.10),
                                            (fr0 + 0.62, TOP - 0.10)], z0, z1)])
        # raised rear block across the back of the follower
        rbk = prism('rearblk', [(fr0 + 0.02, TOP - 0.19), (fr0 + 0.50, TOP - 0.19), (fr0 + 0.50, TOP + 0.07),
                                (fr0 + 0.06, TOP + 0.07)], -0.30, 0.30)
        bevel(rbk, 0.02, 2)
        fol = join([fol, rbk])
        # centre ridge running forward from the rear block, with a transverse notch
        ridge = prism('ridge', [(fr0 + 0.46, TOP - 0.18), (ff0 - 0.10, TOP - 0.18), (ff0 - 0.10, TOP - 0.02),
                                (ff0 - 0.34, TOP + 0.05), (fr0 + 0.46, TOP + 0.05)], -0.15, 0.15)
        notch = box('notch', fr0 + 0.95, fr0 + 1.12, TOP - 0.03, TOP + 0.3, -0.2, 0.2)
        boolean(ridge, notch)
        bevel(ridge, 0.015, 2)
        fol = join([fol, ridge])
    else:
        fol = prism('fol', [(fr0, TOP - 0.75), (ff0, TOP - 0.75), (ff0, TOP - 0.18), (fr0, TOP - 0.16)], -0.35, 0.35)
        ridge = prism('ridge', [(fr0 + 0.12, TOP - 0.17), (ff0 - 0.08, TOP - 0.17), (ff0 - 0.08, TOP - 0.04),
                                (ff0 - 0.35, TOP + 0.03), (fr0 + 0.45, TOP + 0.01), (fr0 + 0.12, TOP - 0.06)], -0.17, 0.17)
        bevel(ridge, 0.02, 2)
        fol = join([fol, ridge])
    for v in fol.data.vertices:
        v.co.z -= 0.02   # blender z = model up: follower sits just under the lip crowns
    clean(fol); finish_normals(fol, 40); setm(fol, fol_m)
    parts.append(fol)

    # ---- floorplate: section at seam, expanded, extruded down along the lower axis
    ring, th, c = ring_at(1430, extra=0.022, ribs=False)
    ax = (math.sin(LEAN), -math.cos(LEAN))
    top_ring = []; bot_ring = []
    for x, y, z in ring:
        # shift onto seam plane: move along axis until on seam
        # point's seam y
        dyv = seam_y(x) - y
        # move along axis by dyv / ax[1]
        t = dyv / (ax[1] - ax[0] * math.tan(LEAN))
        x2, y2 = x + ax[0] * t, y + ax[1] * t
        top_ring.append((x2 + ax[0] * FP_SHIFT, y2 + ax[1] * FP_SHIFT, z))
        bot_ring.append((x2 + ax[0] * (FLOOR_T + FP_SHIFT), y2 + ax[1] * (FLOOR_T + FP_SHIFT), z))
    fp = loft('floor', [top_ring, bot_ring])
    clean(fp); setm(fp, floor_m)
    parts.append(fp)

    if variant == 'surefeed':
        # raised U-shaped rib/boss around the mag-catch slot (sf_upright): two arms beside the slot joined by a rounded bottom
        zf_ = -W / 2
        sx0, sx1 = SL0, SL1
        sy0, sy1 = TOP - 0.95, TOP - 0.62
        cx_ = (sx0 + sx1) / 2
        arm_w = 0.06
        for xa, xb in ((sx0 - arm_w - 0.015, sx0 - 0.015), (sx1 + 0.015, sx1 + arm_w + 0.015)):
            u = box('uarm', xa, xb, sy0 - 0.20, TOP - 0.34, zf_ - 0.075, zf_ + 0.02)
            bevel(u, 0.022, 3)
            clean(u); setm(u, body_m); parts.append(u)
        # rounded bottom of the U
        ub = cyl('ubot', (cx_, sy0 - 0.20, zf_ - 0.027), 'z', (sx1 - sx0) / 2 + arm_w + 0.015, 0.095, 36)
        # keep only lower half
        bm = bmesh.new(); bm.from_mesh(ub.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=V(cx_, sy0 - 0.20, 0), plane_no=V(0, 0, 1), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bm.to_mesh(ub.data); bm.free()
        clean(ub); setm(ub, body_m); parts.append(ub)
    if variant == 'duramag':
        # witness holes down the FRONT face (duramag_1178_orange shows ~6), shallow dark discs, approx
        hole_m = M3('hole_dark', (0.006, 0.006, 0.007), 0.0, 0.9)
        for yy in (1320, 1150, 960, 760, 560, 380, 250):
            rxh, fxh = edges_at_y(yy)
            yh = ymodel(yy)
            h = cyl('witness', (fxh + 0.004, yh, 0.0), 'x', 0.055, 0.012, 16)   # front face (detail pass)
            clean(h); setm(h, hole_m); parts.append(h)

    # export
    VSCALE = 1.147
    for o in parts:
        for v in o.data.vertices:
            v.co.z = TOP + (v.co.z - TOP) * VSCALE
    path = os.path.join(OUT, f'mags_{variant}.glb')
    export_glb(path, parts)
    pts = [o.matrix_world @ Vector(cn) for o in parts for cn in o.bound_box]
    print('BUILT', path, 'X', round(min(p.x for p in pts), 3), round(max(p.x for p in pts), 3),
          'Zup', round(min(p.z for p in pts), 3), round(max(p.z for p in pts), 3),
          'tris', sum(len(o.data.polygons) for o in parts))



BUILDERS = {
    'lights_rein3':   build_rein3,
    'lights_plhv2':   build_plhv2,
    'lights_m340dft': build_m340dft,
    'lasers_iris3':   build_iris3,
    'mags_duramag':   lambda: build_mag3('duramag'),
    'mags_surefeed':  lambda: build_mag3('surefeed'),
}

for name, fn in BUILDERS.items():
    if ONLY is None or name in ONLY:
        fn()
print("DONE!")
