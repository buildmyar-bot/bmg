"""Wave 2 (v43) STAGE 2 DETAIL PASS — Primary Arms SLx 1x & 3x MicroPrisms.
  - optics_slx1x.glb (SKU 710034, Straight Spacer, 1.535" centerline)
  - optics_slx3x.glb (SKU 710036, Cantilever High Spacer, 1.64" centerline)

Starts from the approved Stage 1 shapes in blender/wave2_prisms_v43.py (loaded as a library, main() stripped)
and adds only detail the Primary Arms gallery photos show:
  - 1x: saddle plate under the sight narrowed to the spacer width (z +/-0.40) so plate and spacer are flush
  - 1x: chamfered saddle lower edges + chamfered nose forming the real shadow groove
  - block-tooth scallops (rectangular lugs, U gaps) on the illumination dial / battery cap and diopter ring
  - 6-lobe Torx recesses in the right-side clamp bolt heads; hex sockets in the left nut caps
  - recessed rounded-rectangle label panels flanking the elevation turret (no lettering) and a shallow
    circular shoulder relief (no logo)
  - 3x cantilever pocket rebuilt as a rounded-end slot that follows the ramp
  - small bevels, blue-coated objective glass, finish separation (body / mount / knobs)
No brand logos or trademark text on any mesh. BMG inch frame, same origins as Stage 1.
Usage: blender -b --python blender/wave2_prisms_detail_v43.py -- <out_dir> [part_names...]
"""
import sys, os, math, bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv[sys.argv.index('--') + 1:]
OUT_DIR = _argv[0]  # set before library exec (library resets its own OUT_DIR)
DETAIL_TARGETS = set(_argv[1:]) if len(_argv) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
OUT_DIR_DETAIL = _argv[0]

_src = open(os.path.join(HERE, 'wave2_prisms_v43.py')).read()
_src = _src[:_src.rindex('def main():')]
_src = _src.replace("argv = sys.argv[sys.argv.index('--') + 1:]", "argv = ['/tmp/pd_unused']")
exec(compile(_src, 'wave2_prisms_v43', 'exec'))
OUT_DIR = OUT_DIR_DETAIL

# ---------------------------------------------------------------- materials
DETAIL_RGB = {
    'anoBlack':   ((0.013, 0.0135, 0.015), 0.25, 0.50),  # optic body, near-black satin (darkened in Stage 2)
    'anoBlack2':  ((0.020, 0.021, 0.023), 0.22, 0.55),   # mount / spacer, near-black, slightly lighter
    'knurlBlack': ((0.012, 0.0125, 0.014), 0.20, 0.58),  # knobs, bolt heads
    'serrBlack':  ((0.013, 0.0135, 0.015), 0.22, 0.55),
    'hole':       ((0.006, 0.006, 0.007), 0.05, 0.95),
    'lensCoat':   ((0.035, 0.150, 0.330), 0.20, 0.04),   # blue AR-coated glass
    'steel':      ((0.30, 0.31, 0.34), 0.85, 0.30),
    'nutMetal':   ((0.165, 0.167, 0.172), 0.70, 0.32),   # clamp nuts, slightly lighter metal-looking
}
def make_mats():
    ms = {}
    for name, (rgb, met, rough) in DETAIL_RGB.items():
        ms[name] = material(name, rgb, met, rough, clearcoat=1.0 if name == 'lensCoat' else 0.0)
    return ms

# ---------------------------------------------------------------- helpers
def axis_pt(axis, c, along, u, v):
    """Point with coordinate 'along' on model axis, (u, v) in the perpendicular plane."""
    if axis == 'x': return V(c + along, u, v)
    if axis == 'y': return V(u, c + along, v)
    return V(u, v, c + along)

def profile_prism(name, axis, c_axis, prof_uv, a0, a1):
    """Extrude a closed polygon given in the plane perpendicular to 'axis' from a0 to a1 along axis."""
    bm = bmesh.new()
    lo = [bm.verts.new(axis_pt(axis, c_axis, a0, u, v)) for u, v in prof_uv]
    hi = [bm.verts.new(axis_pt(axis, c_axis, a1, u, v)) for u, v in prof_uv]
    n = len(prof_uv)
    bm.faces.new(lo); bm.faces.new(list(reversed(hi)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def block_ring_axis(name, center, axis, r_outer, depth, length, n_flutes=16, bevel_w=0.012,
                    land=0.50, ramp=0.10):
    """Cylinder with rectangular block-tooth scallops: flat-topped lugs separated by flat-bottomed
    gaps with short ramps (the real MicroPrism dial / diopter grip teeth), chamfered rims."""
    cx, cy, cz = center
    seq = []  # (phase, radius factor kind)
    pts = []
    for k in range(n_flutes):
        base = k / n_flutes
        w = 1.0 / n_flutes
        g0 = land * 0.5
        for ph, kind in ((0.0, 'o'), (land, 'o'), (land + ramp, 'i'), (1.0 - ramp, 'i')):
            pts.append((base + ph * w, kind))
    radii = [(p, r_outer if kind == 'o' else r_outer - depth) for p, kind in pts]
    total = len(radii)
    h = length * 0.5
    bw = min(bevel_w, length * 0.22)
    levels = [(-h, 1.0 - bw / r_outer), (-h + bw, 1.0), (h - bw, 1.0), (h, 1.0 - bw / r_outer)]
    bm = bmesh.new(); rings = []
    cu = {'x': (cx, cy, cz)}
    for zl, sc in levels:
        ring = []
        for p, r in radii:
            a = 2 * math.pi * p
            u, v = r * sc * math.cos(a), r * sc * math.sin(a)
            if axis == 'z': pt = V(cx + u, cy + v, cz + zl)
            elif axis == 'x': pt = V(cx + zl, cy + u, cz + v)
            else: pt = V(cx + u, cy + zl, cz + v)
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(total):
            j = (i + 1) % total
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def torx_profile(r_out, r_in, n=6, per=6, rot=0.0):
    pts = []
    N = n * per
    for i in range(N):
        a = 2 * math.pi * i / N
        t = 0.5 * (1 + math.cos(n * a))
        t = t ** 0.8
        r = r_in + (r_out - r_in) * t
        pts.append((r * math.cos(a + rot), r * math.sin(a + rot)))
    return pts

def hex_profile(r, rot=0.0):
    return [(r * math.cos(math.pi / 3 * i + rot), r * math.sin(math.pi / 3 * i + rot)) for i in range(6)]

def rrect_profile(cu, cv, hu, hv, rad, n=3):
    pts = []
    for su, sv, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cc_u = cu + su * (hu - rad); cc_v = cv + sv * (hv - rad)
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cc_u + rad * math.cos(a), cc_v + rad * math.sin(a)))
    return pts

def stadium_xz(x0, x1, half_w, n=6):
    """Rounded-end slot outline in the (x, z) plane; end radius = half_w."""
    r = half_w
    xa, xb = x0 + r, x1 - r
    pts = []
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n
        pts.append((xb + r * math.cos(a), r * math.sin(a)))
    for k in range(n + 1):
        a = math.pi / 2 + math.pi * k / n
        pts.append((xa + r * math.cos(a), r * math.sin(a)))
    return pts

def slot_cutter_ramp(name, x0, x1, half_w, y_top_fn, y_bot_fn):
    outline = stadium_xz(x0, x1, half_w)
    bm = bmesh.new()
    bot = [bm.verts.new(V(x, y_bot_fn(x), z)) for x, z in outline]
    top = [bm.verts.new(V(x, y_top_fn(x), z)) for x, z in outline]
    bm.faces.new(bot); bm.faces.new(list(reversed(top)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

# ---------------------------------------------------------------- overrides of Stage 1 shared builders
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
    parts.append(fin(lathe_x_at(f'{prefix}_obj_hood', prof, y0=y0, segs=20), ms['anoBlack']))
    parts.append(fin(cyl(f'{prefix}_obj_dark', (x_front - 0.42, y0, 0.0), 'x', r_lens + 0.04, 0.04, 18), ms['hole']))
    parts.append(fin(convex_lens_x(f'{prefix}_obj_lens', x_front - 0.36, y0, r_lens, 0.10, facing=1, segs=20), ms['lensCoat']))
    return parts

def build_illum_dial(prefix, ms, cx, cy, z_boss_start, r_dial=0.495):
    parts = []
    parts.append(fin(cyl(f'{prefix}_neck', (cx, cy, z_boss_start - 0.06), 'z', r_dial * 0.89, 0.16, 16), ms['anoBlack'], 0.015, 1))
    parts.append(fin(cyl(f'{prefix}_col', (cx, cy, z_boss_start - 0.135), 'z', r_dial * 0.95, 0.07, 16), ms['anoBlack2'], 0.008, 1))
    # inner brightness ring: rectangular block teeth
    ring1 = block_ring_axis(f'{prefix}_ring1', (cx, cy, z_boss_start - 0.245), 'z',
                            r_outer=r_dial * 0.98, depth=0.050, length=0.16, n_flutes=16, bevel_w=0.014)
    parts.append(fin(ring1, ms['knurlBlack']))
    parts.append(fin(cyl(f'{prefix}_gap', (cx, cy, z_boss_start - 0.34), 'z', r_dial * 0.89, 0.036, 14), ms['hole']))
    cap_z = z_boss_start - 0.455
    cap = block_ring_axis(f'{prefix}_cap', (cx, cy, cap_z), 'z',
                          r_outer=r_dial, depth=0.055, length=0.20, n_flutes=16, bevel_w=0.018)
    face_cut = cyl(f'{prefix}_fcut', (cx, cy, cap_z - 0.100), 'z', r_dial * 0.78, 0.028, 20)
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
    parts.append(fin(lathe_x_at(f'{prefix}_eye_col', c_prof, y0=y0, segs=20), ms['anoBlack']))
    x_d_mid = x_rear + hood_len + diopter_len * 0.5
    diop = block_ring_axis(f'{prefix}_diop', (x_d_mid, y0, 0.0), 'x',
                           r_outer=r_diopter, depth=0.040, length=diopter_len,
                           n_flutes=n_flutes, bevel_w=0.012, land=0.55, ramp=0.12)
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
    parts.append(fin(lathe_x_at(f'{prefix}_eye_hood', h_prof, y0=y0, segs=20), ms['anoBlack']))
    parts.append(fin(cyl(f'{prefix}_eye_dark', (x_h1 + 0.04, y0, 0.0), 'x', r_hood * 0.80, 0.04, 18), ms['hole']))
    parts.append(fin(convex_lens_x(f'{prefix}_eye_lens', x_rear + hood_len * 0.92, y0, r_hood * 0.78, 0.09, facing=-1, segs=20), ms['lensCoat']))
    return parts

def build_pa_clamp(prefix, ms, length=1.90, bolt_x=0.56, front_deck=0.22, rear_deck=0.22, jaw_bot=-0.24):
    parts = []
    hl = length * 0.5
    body_zy = [
        (-0.54, jaw_bot), (-0.58, jaw_bot + 0.08), (-0.58,  0.17), (-0.48,  0.29),
        (-0.40,  0.29),   (-0.40,  0.18),          ( 0.40,  0.18), ( 0.40,  0.29),
        ( 0.48,  0.29),   ( 0.54,  0.18),          ( 0.54, jaw_bot + 0.08), ( 0.48, jaw_bot),
    ]
    base = extrude_x(f'{prefix}_clamp_body', body_zy, -hl, hl)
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

    # Mount fix (Stage 2 round 2): tall octagonal ends, recessed waist with sloped top between them.
    # Sizes traced from slx1x_pa_03 / slx3x_pa_03 / *_pa_04, all approx.
    cy = -0.03
    y_top = 0.30            # boss top, slightly above the 0.29 deck lip (approx)
    y_bot = -0.25            # same bottom as the previous bosses, keeps overall bounds (approx)
    hw = 0.25               # boss half width (approx)
    ch_t = 0.115            # big top chamfers ~45 deg (approx)
    ch_b = 0.075
    y_wt = 0.125            # waist top in the middle (approx)
    xi0, xi1 = -bolt_x + hw, bolt_x - hw      # inner faces of the two bosses
    run = 0.15                                 # slope run from boss inner edge to waist flat

    def top_line(x):
        """Top edge of the side: boss top, sloping down to the waist between the bosses."""
        if xi0 <= x <= xi0 + run:
            return y_top - ch_t - (y_top - ch_t - y_wt) * (x - xi0) / run
        if xi1 - run <= x <= xi1:
            return y_top - ch_t - (y_top - ch_t - y_wt) * (xi1 - x) / run
        if xi0 + run < x < xi1 - run:
            return y_wt
        return None

    # ---- Left side (-z): body side between/around the bosses gets the sloped-top waist, then recessed
    xs = sorted(set([-hl - 0.01, hl + 0.01, xi0, xi0 + run, xi1 - run, xi1]))
    top_poly = [(x, top_line(x) if top_line(x) is not None else 0.60) for x in xs]
    cut_poly = top_poly + [(hl + 0.01, 0.60), (-hl - 0.01, 0.60)]
    boolean(base, prism(f'{prefix}_ltop', cut_poly, -0.64, -0.40), 'DIFFERENCE')
    boolean(base, box(f'{prefix}_waist_l', xi0, xi1, jaw_bot - 0.04, 0.17, -0.66, -0.515), 'DIFFERENCE')

    # front deck gussets: triangular sloped wedges rising from the deck lip into the front boss top
    if front_deck > 0:
        gx0, gx1 = bolt_x - hw + 0.02, bolt_x + hw - ch_t
        for sz in (-1, 1):
            za, zb = sorted((sz * 0.565, sz * 0.395))
            g = hull(f'{prefix}_gusset_{sz}', [
                (gx0, 0.17, za), (gx1, 0.17, za), (gx1, y_top - 0.005, za),
                (gx0, 0.17, zb), (gx1, 0.17, zb), (gx1, 0.285, zb)])
            boolean(base, g, 'UNION')
    parts.append(fin(base, ms['anoBlack2'], 0.010, 1))

    # Left nut bosses: wide tall octagons, part of the clamp, big chamfers
    zf = -0.705          # boss outer face
    for bx in (-bolt_x, bolt_x):
        cx = bx
        oct_pts = [
            (cx - hw + ch_b, y_bot), (cx + hw - ch_b, y_bot),
            (cx + hw, y_bot + ch_b), (cx + hw, y_top - ch_t),
            (cx + hw - ch_t, y_top), (cx - hw + ch_t, y_top),
            (cx - hw, y_top - ch_t), (cx - hw, y_bot + ch_b),
        ]
        boss = prism(f'{prefix}_nutboss_{bx:+.2f}', oct_pts, zf, -0.50)
        # counterbore: narrow gap around the nut
        boolean(boss, cyl(f'{prefix}_nutcb_{bx:+.2f}', (cx, cy, zf + 0.03), 'z', 0.163, 0.12, 20), 'DIFFERENCE')
        parts.append(fin(boss, ms['anoBlack2'], 0.008, 1))
        # nut: round, nearly fills the counterbore, face 0.015 behind the boss face
        nf = zf + 0.015
        nut = cyl(f'{prefix}_nutin_{bx:+.2f}', (cx, cy, nf + 0.035), 'z', 0.153, 0.07, 24)
        boolean(nut, cyl(f'{prefix}_nutsk_{bx:+.2f}', (cx, cy, nf - 0.01), 'z', 0.050, 0.05, 16), 'DIFFERENCE')
        parts.append(fin(nut, ms['nutMetal'], 0.005, 1))
        parts.append(fin(cyl(f'{prefix}_nutpin_{bx:+.2f}', (cx, cy, nf + 0.014), 'z', 0.048, 0.012, 6), ms['hole']))

    # ---- Right side (+z): clamp bar with tall octagonal ends and sloped-top waist
    zr_out = 0.665
    prof = [(-bolt_x - hw, y_bot + ch_b), (-bolt_x - hw + ch_b, y_bot)]
    prof += [(bolt_x + hw - ch_b, y_bot), (bolt_x + hw, y_bot + ch_b), (bolt_x + hw, y_top - ch_t),
             (bolt_x + hw - ch_t, y_top), (bolt_x + hw - ch_t - 0.0, y_top)]
    prof += [(xi1, y_top - ch_t), (xi1 - run, y_wt), (xi0 + run, y_wt), (xi0, y_top - ch_t)]
    prof += [(-bolt_x - hw + ch_t, y_top), (-bolt_x - hw, y_top - ch_t)]
    # dedupe consecutive
    clean = []
    for p in prof:
        if not clean or abs(clean[-1][0] - p[0]) > 1e-6 or abs(clean[-1][1] - p[1]) > 1e-6:
            clean.append(p)
    bar = prism(f'{prefix}_clampbar', clean, 0.44, zr_out)
    parts.append(fin(bar, ms['anoBlack2'], 0.010, 1))

    # Right side: socket-head bolts with 6-lobe Torx recesses
    for bx in (-bolt_x, bolt_x):
        cx = bx
        hd = cyl(f'{prefix}_torx_{bx:+.2f}', (cx, cy, zr_out + 0.045), 'z', 0.18, 0.19, 18)
        tx = profile_prism(f'{prefix}_tx_{bx:+.2f}', 'z', cy,
                           [(cx + u, cy + v) for u, v in torx_profile(0.100, 0.052, per=4, rot=0.26)], zr_out + 0.085, zr_out + 0.19)
        boolean(hd, tx, 'DIFFERENCE')
        parts.append(fin(hd, ms['knurlBlack'], 0.012, 1))

    return parts



# ---------------------------------------------------------------- embossed housing details
def _rot_about_z(ob, cx, cy, ang):
    """Rotate object about the model z axis through model point (cx, cy); ang>0 tilts +y toward +x."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    c = V(cx, cy, 0.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=c, matrix=Matrix.Rotation(ang, 3, 'Y'))
    bm.to_mesh(ob.data); bm.free()
    return ob

def _rot_about_x(ob, cy, cz, ang):
    """Rotate about model x axis through (cy, cz); ang>0 tilts +y toward +z."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    c = V(0.0, cy, cz)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=c, matrix=Matrix.Rotation(ang, 3, 'X'))
    bm.to_mesh(ob.data); bm.free()
    return ob

def panel_cut(body, name, px, py, tilt, hu, hv, depth, out=0.12):
    """Recessed rounded rectangle on a top slope. tilt = slope angle of the surface in the x-y plane."""
    prof = rrect_profile(px, 0.0, hu, hv, min(hu, hv) * 0.35, 2)
    cut = profile_prism(name, 'y', 0.0, prof, py - depth, py + out)
    _rot_about_z(cut, px, py, tilt)
    boolean(body, cut, 'DIFFERENCE')

def relief_cut(body, name, px, py, pz, normal, r, depth, out=0.12):
    """Shallow circular relief on the right (+z) shoulder, cylinder along the local surface normal."""
    n = Vector(normal).normalized()
    mid = (out - depth) * 0.5
    c = cyl(name, (px + n.x * mid, py + n.y * mid, pz + n.z * mid), tuple(n), r, out + depth, 20)
    boolean(body, c, 'DIFFERENCE')

def chamfer_lower_edges(ob, name, hw, y_bot, c, x0, x1):
    """45-degree chamfer on both lower side edges of a z-extruded plate (cuts inward, keeps silhouette elsewhere)."""
    for sz in (-1, 1):
        z_edge = sz * hw
        pts = [(x0, y_bot - 0.05, z_edge + sz * 0.05), (x0, y_bot - 0.05, z_edge - sz * (c + 0.05)),
               (x0, y_bot + c + 0.05, z_edge + sz * 0.05)]
        bm = bmesh.new()
        vs = [bm.verts.new(V(*p)) for p in pts] + [bm.verts.new(V(x1, p[1], p[2])) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        boolean(ob, _obj(f'{name}_ch{sz}', bm), 'DIFFERENCE')
    return ob

# ---------------------------------------------------------------- builds
def build_slx1x(ms):
    parts = []
    y0 = 1.535
    x_shift = -0.32
    x_rear = -1.24 + x_shift
    x_front = 1.24 + x_shift
    x_turret = -0.18 + x_shift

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
        bot_y = y0 - 0.68 if -0.66 <= xr <= 0.86 else None
        stations.append((x, prism_housing_section(r_b, y0, top_b, 0.33, right_b, left_b, bot_y, 0.42, boxy=0.25, n_pts=28)))

    housing = loft_x('slx1x_body', stations, cap_start=True, cap_end=False)
    # recessed label panels on the front/rear slopes of the elevation turret boss (no lettering)
    panel_cut(housing, 'slx1x_panel_f', x_turret + 0.44, 2.232, math.radians(-22), 0.095, 0.180, 0.028)
    panel_cut(housing, 'slx1x_panel_r', x_turret - 0.43, 2.228, math.radians(30), 0.095, 0.180, 0.028)
    # shallow circular shoulder relief on the right shoulder toward the objective (no logo)
    # very shallow circular flat on the right shoulder (depth 0.006; was 0.030, which read as a dark dent)
    relief_cut(housing, 'slx1x_relief', x_turret + 0.70, y0 + 0.60, 0.25, (0.05, 0.93, 0.36), 0.105, 0.006)
    parts.append(fin(housing, ms['anoBlack']))

    y_top_flat = y0 + 0.650 + 0.225 * 0.84
    parts.append(fin(cyl('slx1x_et_boss', (x_turret, y_top_flat - 0.015, 0.0), 'y', 0.33, 0.05, 18), ms['anoBlack'], 0.014, 1))
    parts.extend(build_flush_turret('slx1x_et', ms, (x_turret, y_top_flat + 0.008, 0.0), 'y', r_outer=0.265))

    z_right_face = 0.650 + 0.145
    parts.append(fin(cyl('slx1x_wt_boss', (x_turret, y0, z_right_face - 0.03), 'z', 0.33, 0.095, 18), ms['anoBlack'], 0.016, 1))
    parts.extend(build_flush_turret('slx1x_wt', ms, (x_turret, y0, z_right_face + 0.014), 'z', r_outer=0.265))

    parts.extend(build_illum_dial('slx1x_dial', ms, x_turret + 0.04, y0 - 0.02, z_boss_start=-0.69, r_dial=0.475))
    parts.extend(build_objective_end('slx1x', ms, x_front=x_front, y0=y0, r_outer=0.605, r_lens=0.39))
    parts.extend(build_eyepiece_end('slx1x', ms, x_rear=x_rear, y0=y0,
                                    r_collar=0.595, r_diopter=0.555, r_hood=0.505,
                                    collar_len=0.14, diopter_len=0.18, hood_len=0.16, n_flutes=18))

    # Saddle plate: one continuous block with the Straight Spacer below. Same footprint
    # (x -0.96..0.34, z +/-0.40), flat bottom meeting the spacer top, no lower chamfer,
    # no nose overhang; only the fine seam where the two faces meet.
    lug_poly = [(-0.96, 0.635), (0.34, 0.635), (0.34, 0.94), (-0.96, 0.94)]
    lug = prism('slx1x_lug', lug_poly, -0.40, 0.40)
    spacer = prism('slx1x_spacer', [(-0.96, 0.18), (0.34, 0.18), (0.34, 0.635), (-0.96, 0.635)], -0.40, 0.40)
    # real fine grooves (~0.012 wide and deep) at the plate/spacer seam and the spacer/clamp seam
    gw, gd = 0.012, 0.012
    def seam_groove(name, y):
        outer = box(name + '_o', -0.96 - 0.02, 0.34 + 0.02, y - gw / 2, y + gw / 2, -0.40 - 0.02, 0.40 + 0.02)
        inner = box(name + '_i', -0.96 + gd, 0.34 - gd, y - gw / 2 - 0.01, y + gw / 2 + 0.01, -0.40 + gd, 0.40 - gd)
        boolean(outer, inner, 'DIFFERENCE')
        return outer
    boolean(lug, seam_groove('slx1x_seam_top_a', 0.635), 'DIFFERENCE')
    boolean(spacer, seam_groove('slx1x_seam_top_b', 0.635), 'DIFFERENCE')
    boolean(spacer, seam_groove('slx1x_seam_bot', 0.18 + gw / 2), 'DIFFERENCE')
    parts.append(fin(lug, ms['anoBlack'], 0.0))
    parts.append(fin(spacer, ms['anoBlack2'], 0.0))

    parts.extend(build_pa_clamp('slx1x', ms, length=2.04, bolt_x=0.57, front_deck=0.64, rear_deck=0.06, jaw_bot=-0.23))
    save_part('optics_slx1x.glb', parts)


def build_slx3x(ms):
    parts = []
    y0 = 1.64
    x_front = -0.74
    x_rear = x_front - 2.95
    x_turret = -1.56
    stations = []
    xs = [-3.06, -2.96, -2.82, -2.62, -2.42, -2.22, -2.06, -1.94,
          -1.80, -1.66, -1.52, -1.38, -1.24, -1.12, -1.04]
    for x in xs:
        r_b = 0.675 + 0.065 * smoothstep((x - (-3.06)) / 0.14) if x < -2.92 else 0.740
        dt = abs(x - x_turret)
        top_b = 0.258 * smoothstep(1.0 - max(0.0, (dt - 0.36) / 0.20)) if dt < 0.56 else 0.0
        right_b = 0.14 * smoothstep(1.0 - max(0.0, (dt - 0.20) / 0.28)) if dt < 0.48 else 0.0
        left_b = 0.12 * smoothstep(1.0 - max(0.0, (dt - 0.20) / 0.28)) if dt < 0.48 else 0.0
        bot_y = y0 - 0.81 if -2.62 <= x <= -1.04 else None
        stations.append((x, prism_housing_section(r_b, y0, top_b, 0.36, right_b, left_b, bot_y, 0.45, boxy=0.55, n_pts=28)))
    housing = loft_x('slx3x_body', stations, cap_start=True, cap_end=False)
    panel_cut(housing, 'slx3x_panel_f', x_turret + 0.45, 2.508, math.radians(-38), 0.090, 0.190, 0.028)
    panel_cut(housing, 'slx3x_panel_r', x_turret - 0.44, 2.520, math.radians(36), 0.090, 0.190, 0.028)
    relief_cut(housing, 'slx3x_relief', x_turret + 0.66, y0 + 0.47, 0.50, (0.10, 0.62, 0.78), 0.120, 0.065)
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
    lug_poly = [(-2.58, 0.74), (-0.70, 0.74), (-0.60, 0.84), (-0.74, 0.98), (-2.52, 0.98)]
    parts.append(fin(prism('slx3x_lug', lug_poly, -0.43, 0.43), ms['anoBlack'], 0.015, 1))

    cant_poly = [(-2.50, 0.46), (-1.02, 0.34), (-1.02, 0.18), (0.70, 0.18),
                 (0.70, 0.34), (-0.62, 0.735), (-2.50, 0.735)]
    cant = prism('slx3x_cant', cant_poly, -0.40, 0.40)
    # ramp top line: (-0.62, 0.735) -> (0.70, 0.34); pocket floor 0.10 below ramp (Stage 1 depths)
    def ramp(x): return 0.735 + (x + 0.62) * (0.34 - 0.735) / (0.70 + 0.62)
    # deep, narrow, straight-sided slot running up the ramp, nearly reaching the front lip (x 0.70);
    # thin side walls; square ends. Traced from slx3x_pa_03, approx.
    px0, px1, phw, pdepth = -0.50, 0.60, 0.125, 0.20
    pock = prism('slx3x_cant_pock', [(px0, ramp(px0) - pdepth), (px1, ramp(px1) - pdepth),
                                    (px1, ramp(px1) + 0.30), (px0, ramp(px0) + 0.30)], -phw, phw)
    boolean(cant, pock, 'DIFFERENCE')
    parts.append(fin(cant, ms['anoBlack2'], 0.008, 1))
    # screw hole at the lower (front) end of the slot
    sx = px1 - 0.13
    parts.append(fin(cyl('slx3x_cant_bolt', (sx, ramp(sx) - pdepth + 0.012, 0.0), 'y', 0.075, 0.024, 14), ms['hole']))
    parts.extend(build_pa_clamp('slx3x', ms, length=1.94, bolt_x=0.57, front_deck=0.22, rear_deck=0.06, jaw_bot=-0.24))
    save_part('optics_slx3x.glb', parts)


def main():
    for name, fn in {'optics_slx1x': build_slx1x, 'optics_slx3x': build_slx3x}.items():
        if DETAIL_TARGETS and name not in DETAIL_TARGETS:
            continue
        reset()
        fn(make_mats())

main()
