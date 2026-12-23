"""Wave 2 (v43) STAGE 1 ROUGH 3D SHAPES — Pass 2 refined silhouettes — 6 parts:
  1. lights_rein3.glb    (Cloud Defensive REIN 3.0 — 6.17" L, 1.30" bezel)
  2. lights_plhv2.glb    (Modlite PLHv2-18650 — 5.375" L, 1.1875" bezel)
  3. lights_m340dft.glb  (SureFire M340DFT-PRO — 4.80" L, 1.258" bezel)
  4. lasers_iris3.glb    (Holosun IRIS-3 / IRIS-GR3 — 3.20" L x 1.97" W x 1.34" H)
  5. mags_duramag.glb    (Duramag Speed 30rd 5.56 Aluminum — ~7.25" H, 2.42" D, 0.89" W)
  6. mags_surefeed.glb   (Okay Industries SureFeed E2 30rd 5.56 Aluminum — ~7.25" H, 2.42" D, 0.89" W)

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
    reset(); MATS.clear()
    L = 4.80
    parts = []
    prof = [
        (0.06, 0.000), (0.06, 0.300), (0.00, 0.315), (0.00, 0.440),
        (0.04, 0.477), (0.50, 0.477),                                # ZE68 shrouded tailcap
        (0.55, 0.445), (0.63, 0.395), (0.69, 0.375), (1.05, 0.375),  # knurled neck
        (1.06, 0.432), (1.36, 0.432), (1.38, 0.408), (1.42, 0.408),  # rear body ring
        (1.44, 0.428), (2.42, 0.428),                                # compact 18350 body tube
        (2.44, 0.525), (2.78, 0.525), (2.84, 0.548), (3.26, 0.548),  # stepped Turbo head collar
        (3.28, 0.520), (3.35, 0.520), (3.38, 0.555),                 # joint groove
        (3.88, 0.629),                                                # flared Turbo bell
        (L - 0.04, 0.629), (L, 0.598), (L, 0.558),                   # thick cylindrical 1.258" Turbo bezel
        (L - 0.24, 0.558), (L - 0.24, 0.000)
    ]
    body = lathe_x_at('body', prof, segs=48)
    boolean(body, box('n1', -0.05, 0.16, -0.6, 0.6, -0.08, 0.08))
    boolean(body, cyl('lh', (0.31, 0.0, 0.0), 'y', 0.055, 1.2, 16))
    boolean(body, flats_cutter(3.40, 3.86, 0.585, 8))
    parts.append(prep(body, 'body'))

    parts.append(prep(cyl('tneck', (0.87, 0, 0), 'x', 0.392, 0.34, 36), 'knurl'))

    # Integral SureFire Pro LPM hinge boss on -z side (x=1.18..2.26)
    lpm_saddle = box('lpm_sad', 1.18, 2.26, -0.26, 0.26, -0.56, -0.34)
    lpm_ear1 = box('lpm_e1', 1.20, 1.48, -0.24, 0.24, -0.68, -0.46)
    lpm_ear2 = box('lpm_e2', 1.96, 2.24, -0.24, 0.24, -0.68, -0.46)
    lpm_pin = cyl('lpm_pin', (1.72, 0.0, -0.58), 'x', 0.11, 1.08, 20)
    parts.append(prep(join([lpm_saddle, lpm_ear1, lpm_ear2, lpm_pin]), 'body', bev=0.02, segs=1))

    parts.append(prep(cyl('btn', (0.07, 0, 0), 'x', 0.27, 0.05, 28), 'rubber'))
    gx = L - 0.24
    refl = lathe_x_at('refl', [(gx + 0.01, 0.12), (gx + 0.18, 0.548), (gx + 0.18, 0.538), (gx + 0.02, 0.12)], segs=40)
    parts.append(prep(refl, 'reflector'))
    parts.append(prep(cyl('lens', (L - 0.055, 0, 0), 'x', 0.550, 0.025, 40), 'glass'))
    save_parts(parts, 'lights_m340dft.glb')


# ==============================================================================
# 4. Holosun IRIS-3 / IRIS-GR3 (lasers_iris3.glb)
#    Published: 3.20" L x 1.97" W x 1.34" H (Holosun official)
#    Refined: flush FIRE button, inner-side battery tether lug, crisper battery
#    cap rim, prominent left-side Picatinny cross-bolt thumbscrew.
# ==============================================================================
def build_iris3():
    reset(); MATS.clear()
    parts = []
    side_poly = [
        (-1.46, 0.14), (-1.52, 0.28), (-1.52, 1.04), (-1.34, 1.20),
        ( 0.96, 1.20), ( 1.16, 1.06), ( 1.16, 0.26), ( 1.00, 0.14),
        ( 0.72, 0.08), (-1.10, 0.08)
    ]
    core = prism('core', side_poly, -0.88, 0.88)
    cheek_poly = [
        (-1.32, 0.24), (-1.32, 0.92), (-1.10, 1.08),
        ( 0.76, 1.08), ( 0.94, 0.92), ( 0.94, 0.28), ( 0.74, 0.18), (-1.12, 0.18)
    ]
    cheek_r = prism('cheek_r', cheek_poly, 0.82, 0.97)
    cheek_l = prism('cheek_l', cheek_poly, -0.97, -0.82)
    housing = join([core, cheek_r, cheek_l])

    boolean(housing, box('sl_ch', -0.10, 1.22, 1.02, 1.32, -0.22, 0.22))
    boolean(housing, box('fb_pk', -1.24, -0.36, 1.14, 1.32, -0.40, 0.40))
    parts.append(prep(housing, 'body', bev=0.035, segs=2, ang=32))

    # Shooter's RIGHT (+z = +0.44, y = 0.62): Triple-Emitter Bezel + Lens + Folded Flip-Cap
    ey, ez = 0.62, 0.44
    em_prof = [
        (0.85, 0.43), (1.16, 0.43), (1.20, 0.46), (1.44, 0.46),
        (1.48, 0.44), (1.60, 0.44), (1.60, 0.36), (1.26, 0.36), (1.26, 0.00)
    ]
    parts.append(prep(lathe_x_at('emitter_bezel', em_prof, ey, ez, segs=44), 'body'))
    parts.append(prep(cyl('em_lens', (1.29, ey, ez), 'x', 0.355, 0.03, 36), 'lens'))
    cap_hinge = box('cap_hinge', 1.18, 1.44, ey - 0.12, ey + 0.14, ez + 0.36, ez + 0.56)
    cap_disc = cyl('cap_disc', (1.06, ey - 0.02, 1.03), 'z', 0.40, 0.12, 32)
    parts.append(prep(join([cap_hinge, cap_disc]), 'rubber', bev=0.025, segs=2))

    # Shooter's LEFT (-z = -0.46, y = 0.62): CR123A Battery Tube + Stepped Knurled Cap + Inner Tether Tab
    by, bz = 0.62, -0.46
    bat_ridge = cyl('bat_ridge', (0.25, by + 0.14, bz), 'x', 0.42, 1.85, 36)
    parts.append(prep(bat_ridge, 'body'))
    bat_cap = lathe_x_at('bat_cap', [
        (1.06, 0.41), (1.12, 0.46), (1.36, 0.46), (1.38, 0.43),
        (1.52, 0.43), (1.55, 0.39), (1.55, 0.00)
    ], by, bz, segs=36)
    parts.append(prep(bat_cap, 'knurl'))
    # Rubber tether tab sits between the battery cap and emitter bezel (matching iris3_1 & iris3_2!)
    tether = cyl('tether', (1.46, by - 0.16, bz + 0.42), 'x', 0.14, 0.12, 20)
    parts.append(prep(tether, 'rubber', bev=0.02, segs=1))

    # Top Deck: Flush centered FIRE button + Front IR Focus Slider + Elevation Turret
    fire_btn = box('fire_btn', -1.18, -0.42, 1.12, 1.22, -0.34, 0.34)
    parts.append(prep(fire_btn, 'rubber', bev=0.025, segs=2))
    slider_base = box('sl_base', 0.05, 0.92, 1.00, 1.12, -0.17, 0.17)
    slider_tab = box('sl_tab', 0.24, 0.64, 1.10, 1.29, -0.15, 0.15)
    parts.append(prep(join([slider_base, slider_tab]), 'knurl', bev=0.022, segs=2))
    parts.append(prep(cyl('elev_t', (-0.26, 1.21, 0.46), 'y', 0.21, 0.14, 28), 'dark', bev=0.02, segs=1))
    parts.append(prep(cyl('wind_t', (-0.28, 0.62, 0.96), 'z', 0.21, 0.14, 28), 'dark', bev=0.02, segs=1))

    # Rear Face: Twin rotary wing selector switches + Crane port
    for sz in (-0.36, 0.16):
        dial = cyl('rdial', (-1.54, 0.64, sz), 'x', 0.20, 0.10, 24)
        wing = box('rwing', -1.64, -1.52, 0.64 - 0.16, 0.64 + 0.16, sz - 0.045, sz + 0.045)
        parts.append(prep(join([dial, wing]), 'dark', bev=0.015, segs=1))
    crane = cyl('crane', (-1.56, 0.46, 0.66), 'x', 0.15, 0.12, 20)
    plug = box('cplug', -1.62, -1.52, 0.18, 0.46, 0.56, 0.76)
    parts.append(prep(join([crane, plug]), 'rubber', bev=0.02, segs=1))

    # Integral Low-Profile Picatinny M1913 Rail Clamp + Prominent Left-Side Cross-Bolt Thumbscrew
    clamp = box('clamp', -1.04, 0.82, -0.16, 0.14, -0.48, 0.48)
    boolean(clamp, box('rslot', -1.10, 0.88, -0.22, -0.02, -0.34, 0.34))
    lug = box('rlug', -0.20, 0.02, -0.12, 0.04, -0.38, 0.38)
    parts.append(prep(join([clamp, lug]), 'mount', bev=0.02, segs=1))
    parts.append(prep(cyl('bolt', (-0.10, -0.02, -0.60), 'z', 0.17, 0.26, 24), 'screw', bev=0.02, segs=1))

    save_parts(parts, 'lasers_iris3.glb')


# ==============================================================================
# 5 & 6. USGI 30rd 5.56 Aluminum Magazines: Duramag Speed vs Okay SureFeed E2
#    Refined gentler authentic USGI curve (k=0.045 -> ~0.73" forward sweep),
#    deep crisp stamped side channels, clean flat upper walls (no shading glitch),
#    bold SureFeed E2 raised circular grip dimples, distinct floorplates & followers.
# ==============================================================================
def usgi_curve(y):
    D = 2.42
    Y_CUT = -2.40
    if y >= Y_CUT:
        return (-D / 2.0, D / 2.0, 0.0, 0.0)
    dy = Y_CUT - y
    k = 0.045   # authentic USGI 30rd aluminum curve (~0.72" forward sweep over 4.0" lower body)
    xc = k * dy * dy
    dx_dy = -2.0 * k * dy
    ang = math.atan(-dx_dy)
    half_x = (D / 2.0) / math.cos(ang)
    return (xc - half_x, xc + half_x, xc, dx_dy)

def build_usgi_mag_base(variant):
    reset(); MATS.clear()
    W = 0.89
    TOP = 0.36
    Y_CUT = -2.40
    Y_BOT = -6.42
    parts = []

    xr_b, xf_b, xc_b, sl_b = usgi_curve(Y_BOT)
    ang_b = math.atan(-sl_b)
    y_bot_rear  = Y_BOT - (2.42 / 2.0) * math.sin(ang_b)
    y_bot_front = Y_BOT + (2.42 / 2.0) * math.sin(ang_b)

    front_pts = [(1.21, TOP - 0.12), (1.21, Y_CUT)]
    rear_pts  = [(-1.21, TOP), (-1.21, Y_CUT)]
    n_seg = 22
    for i in range(1, n_seg + 1):
        yf = Y_CUT + (y_bot_front - Y_CUT) * i / n_seg
        yr = Y_CUT + (y_bot_rear  - Y_CUT) * i / n_seg
        _, xf, _, _ = usgi_curve(yf)
        xr, _, _, _ = usgi_curve(yr)
        front_pts.append((xf, yf))
        rear_pts.append((xr, yr))

    top_pts = [(-1.21, TOP), (0.62, TOP), (0.90, TOP - 0.12), (1.21, TOP - 0.12)]
    body_poly = top_pts + front_pts[1:] + rear_pts[::-1][:-1]

    body = prism('mag_body', body_poly, -W / 2.0, W / 2.0)

    # Open stamped feed-lip channel at top
    boolean(body, box('lip_cut', -1.06, 0.90, TOP - 0.24, TOP + 0.40, -0.28, 0.28))
    # Left-side (-z) mag-catch slot
    boolean(body, box('catch', -0.88, -0.34, -0.98, -0.73, -W / 2.0 - 0.15, -W / 2.0 + 0.14))

    def curved_channel(u0, u1, y_start, y_end, depth, side_z):
        f_pts, r_pts = [], []
        steps = 16
        for i in range(steps + 1):
            t = i / steps
            ym = y_start + (y_end - y_start) * t
            xr, xf, xc, _ = usgi_curve(ym)
            span = xf - xr
            y_off0 = (u0 - 0.5) * span * math.sin(ang_b) * t
            y_off1 = (u1 - 0.5) * span * math.sin(ang_b) * t
            r_pts.append((xr + u0 * span, ym + y_off0))
            f_pts.append((xr + u1 * span, ym + y_off1))
        poly = r_pts + f_pts[::-1]
        z0 = side_z * (W / 2.0 - depth)
        z1 = side_z * (W / 2.0 + 0.15)
        return prism('ch', poly, min(z0, z1), max(z0, z1))

    if variant == 'duramag':
        # DURAMAG SPEED: Bold deep smooth parallel recessed channels (0.068" deep) leaving a wide smooth center flat
        for sz in (-1, 1):
            boolean(body, curved_channel(0.14, 0.28, Y_CUT - 0.06, Y_BOT + 0.24, 0.068, sz))
            boolean(body, curved_channel(0.72, 0.86, Y_CUT - 0.06, Y_BOT + 0.24, 0.068, sz))
            boolean(body, curved_channel(0.73, 0.85, -0.35, Y_CUT + 0.06, 0.042, sz))
    else:
        # SUREFEED E2: Distinct rib spacing (channels at u=0.25..0.36 and u=0.64..0.75, 0.062" deep)
        # leaving wider front & rear grip panels for the signature E2 raised circular dimples!
        for sz in (-1, 1):
            boolean(body, curved_channel(0.25, 0.36, Y_CUT - 0.06, Y_BOT + 0.24, 0.062, sz))
            boolean(body, curved_channel(0.64, 0.75, Y_CUT - 0.06, Y_BOT + 0.24, 0.062, sz))
            boolean(body, curved_channel(0.66, 0.77, -0.32, Y_CUT + 0.06, 0.040, sz))
            if sz == 1:
                boolean(body, curved_channel(0.23, 0.34, -0.32, Y_CUT + 0.06, 0.040, sz))

    # Use flat shading on crisp stamped sheet-metal faces + edge normals (no bevel after boolean -> zero shading artifacts!)
    parts.append(prep(body, 'alu_grey', smooth=True))

    # SureFeed E2 signature raised circular grip dimples (bold & readable on phone!)
    if variant == 'surefeed':
        dimples = []
        n_rows = 13
        for sz in (-1, 1):
            for u_col in (0.12, 0.88):
                for i in range(n_rows):
                    t = (i + 0.5) / n_rows
                    ym = (Y_CUT - 0.18) + ((Y_BOT + 0.36) - (Y_CUT - 0.18)) * t
                    xr, xf, _, _ = usgi_curve(ym)
                    span = xf - xr
                    xd = xr + u_col * span
                    yd = ym + (u_col - 0.5) * span * math.sin(ang_b) * t
                    d = cyl('dmp', (xd, yd, sz * (W / 2.0 + 0.014)), 'z', 0.056, 0.048, 12)
                    dimples.append(d)
        parts.append(prep(join(dimples), 'alu_dark'))  # slightly deeper contrast so dimples read crisply

    # Anti-tilt follower (Orange for Duramag, Blue for SureFeed E2)
    f_poly = [(-0.98, TOP - 0.22), (0.76, TOP - 0.22), (0.70, TOP - 0.05), (-0.90, TOP - 0.02)]
    foll = prism('follower', f_poly, -0.26, 0.26)
    fstep = box('fstep', -0.86, 0.64, TOP - 0.07, TOP + 0.01, -0.24, 0.02)
    f_mat = 'follower_orange' if variant == 'duramag' else 'follower_blue'
    parts.append(prep(join([foll, fstep]), f_mat, bev=0.012, segs=1))

    # Distinct USGI aluminum floorplates
    if variant == 'duramag':
        fp = box('fp', -1.24, 1.26, -0.12, 0.04, -W / 2.0 - 0.038, W / 2.0 + 0.038)
        tab_f = box('tf', 1.18, 1.28, -0.10, 0.12, -W / 2.0 - 0.042, W / 2.0 + 0.042)
        tab_r = box('tr', -1.26, -1.16, -0.10, 0.10, -W / 2.0 - 0.042, W / 2.0 + 0.042)
        fp_ob = join([fp, tab_f, tab_r])
    else:
        fp = box('fp', -1.26, 1.23, -0.10, 0.03, -W / 2.0 - 0.025, W / 2.0 + 0.025)
        lip_r = box('lr', -1.29, -1.18, -0.10, -0.02, -W / 2.0 - 0.030, W / 2.0 + 0.030)
        fp_ob = join([fp, lip_r])

    fp_ob.rotation_euler = (0.0, -ang_b, 0.0)
    fp_ob.location = V(xc_b, Y_BOT, 0.0)
    apply_all(fp_ob)
    parts.append(prep(fp_ob, 'alu_dark', bev=0.015, segs=1))

    save_parts(parts, f'mags_{variant}.glb')


BUILDERS = {
    'lights_rein3':   build_rein3,
    'lights_plhv2':   build_plhv2,
    'lights_m340dft': build_m340dft,
    'lasers_iris3':   build_iris3,
    'mags_duramag':   lambda: build_usgi_mag_base('duramag'),
    'mags_surefeed':  lambda: build_usgi_mag_base('surefeed'),
}

for name, fn in BUILDERS.items():
    if ONLY is None or name in ONLY:
        fn()
print("DONE!")
