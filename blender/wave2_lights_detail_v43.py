"""Wave 2 (v43) STAGE 2 DETAIL — REIN 3.0, PLHv2-18650, M340DFT-PRO.
Bodies only (no cable, no separate mount). Approved overall lengths and proportions kept.
All small detail dimensions are approx (photo estimates). No logos or text.
Usage: blender -b --python blender/wave2_lights_detail_v43.py -- <out_dir> [part_name ...]
App frame: +x muzzle, +y up, -z toward handguard.
"""
import sys, os, math, types, bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# Load only the rough script's definitions; its bottom-level loop builds every part.
_src_path = os.path.join(HERE, 'wave2_lights_mags_rough_v43.py')
with open(_src_path) as _f:
    _src = _f.read()
rough = types.ModuleType('wave2_lights_mags_rough_v43')
rough.__file__ = _src_path
exec(compile(_src.split('\nBUILDERS = {')[0], _src_path, 'exec'), rough.__dict__)

from bmg import *
from bmg import _obj

OUT = rough.OUT_DIR
TAU = 2 * math.pi

# Photo-matched near-black anodizing.
rough.PALETTE.update({
    'body': ((0.030, 0.031, 0.034), 0.45, 0.36),
    'knurl': ((0.036, 0.037, 0.040), 0.45, 0.46),
    'rubber': ((0.008, 0.008, 0.009), 0.0, 0.80),
    'glass': ((0.80, 0.86, 0.90), 0.0, 0.05),
    'reflector': ((0.85, 0.86, 0.88), 0.95, 0.18),
})

def mat(name):
    m = rough.M(name)
    if name == 'glass':
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Alpha'].default_value = 0.12
        b.inputs['Coat Weight'].default_value = 0.0
        b.inputs['Specular IOR Level'].default_value = 0.15
        m.diffuse_color = (0.80, 0.86, 0.90, 0.12)
        if hasattr(m, 'surface_render_method'):
            try:
                m.surface_render_method = 'BLENDED'
            except TypeError:
                pass
        if hasattr(m, 'use_backface_culling'):
            m.use_backface_culling = True
    return m

def P(parts, ob, name='body', smooth=True, bev=0.0):
    mat(name)
    parts.append(rough.prep(ob, name, smooth=smooth, bev=bev, segs=1))
    return ob

def lathe(name, prof, segs=48):
    return rough.lathe_x_at(name, prof, segs=segs)

def polar(x, r, a):
    return (x, r * math.cos(a), r * math.sin(a))

def surf(name, xs, radius, segs=48, phase=0.0, cap=True):
    """Closed solid along x. radius(j_index, x, angle) -> outer radius."""
    bm = bmesh.new()
    rings = []
    for j, x in enumerate(xs):
        ring = []
        for i in range(segs):
            a = phase + TAU * i / segs
            ring.append(bm.verts.new(V(*polar(x, radius(j, x, a), a))))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(segs):
            k = (i + 1) % segs
            bm.faces.new((rings[j][i], rings[j][k], rings[j + 1][k], rings[j + 1][i]))
    if cap:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def sleeve(name, profile, segs=48):
    """Closed annular sleeve; profile is a closed loop of (x, r)."""
    return lathe_x(name, profile, segs=segs)

def ring(parts, name, x0, x1, inner, outer, material_name='body', segs=48):
    return P(parts, sleeve(name, [(x0, inner), (x0, outer), (x1, outer), (x1, inner)], segs), material_name)

def diamond_grid(name, x0, x1, r, diamonds=20, rows=3, depth=0.016, rear_dome=False):
    """Diamond knurl as a single closed mesh (cylindrical or domed rear button)."""
    segs = diamonds * 2
    if rear_dome:
        # rear button: rings run inward from the outer button edge to the centre
        bm = bmesh.new()
        rings = []
        nr = 4
        for j in range(nr + 1):
            rr = r * (1 - j / (nr + 0.35))
            base = 0.055 + 0.085 * (rr / r) ** 2
            row = []
            for i in range(segs):
                a = TAU * i / segs
                h = depth if (i + j) % 2 == 0 else -depth * 0.25
                row.append(bm.verts.new(V(*polar(base + h, rr, a))))
            rings.append(row)
        for j in range(nr):
            for i in range(segs):
                k = (i + 1) % segs
                bm.faces.new((rings[j][i], rings[j][k], rings[j + 1][k], rings[j + 1][i]))
        bm.faces.new(rings[-1])
        bm.faces.new(rings[0][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return _obj(name, bm)

    n = rows * 2
    xs = [x0 + (x1 - x0) * j / n for j in range(n + 1)]

    def rad(j, x, a):
        i = int(round(a / TAU * segs)) % segs
        if j == 0 or j == n:
            return r - depth * 0.45
        return r + (depth * 0.45 if (i + j) % 2 == 0 else -depth * 0.55)
    return surf(name, xs, rad, segs=segs)

def radial(ob, a):
    """Rotate an object built around +y (angle 0) to angle a (toward +z)."""
    for v in ob.data.vertices:
        x, y, z = v.co.x, v.co.z, -v.co.y
        v.co = V(x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a))
    ob.data.update()
    return ob

def optics(parts, L, inner, depth):
    back = L - depth
    front = L - 0.075
    # Smooth parabolic reflector, closed thin shell.
    rp = []
    for j in range(7):
        t = j / 6
        rp.append((back + 0.025 + (front - back - 0.050) * (t ** 1.65),
                   0.075 + (inner - 0.085) * t))
    shell = rp + [(x - 0.012, r) for x, r in reversed(rp)]
    P(parts, sleeve('reflector', shell, 48), 'reflector')
    # Dark emitter at the bottom of the reflector.
    P(parts, cyl('emitter', (back + 0.040, 0, 0), 'x', 0.078, 0.035, 20), 'rubber')
    P(parts, box('emitter_chip', back + 0.052, back + 0.063, -0.035, 0.035, -0.035, 0.035), 'rubber')
    # Recessed clear glass, single surface so transparency stays clean.
    bm = bmesh.new()
    vs = [bm.verts.new(V(*polar(front, inner, TAU * i / 48))) for i in range(48)]
    f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.x < 0:
        f.normal_flip()
    mat('glass')
    g = _obj('clear_glass', bm)
    rough.set_mat(g, 'glass')
    parts.append(g)
    # Thin retaining lip around the glass edge.
    ring(parts, 'glass_retainer', front - 0.018, front + 0.012, inner - 0.012, inner + 0.006, 'body')

def front_profile(L, R, inner, depth):
    return [(L - 0.018, R), (L, R - 0.018), (L, inner + 0.006),
            (L - 0.012, inner), (L - depth, inner), (L - depth, 0)]

def build_rein3():
    reset(); rough.MATS.clear()
    L = 6.17
    parts = []
    inner, depth = 0.588, 0.43
    prof = [
        (0.075, 0), (0.075, 0.285), (0.015, 0.305), (0, 0.335),
        (0, 0.440), (0.025, 0.480), (0.47, 0.480),
        (0.485, 0.452), (0.525, 0.452), (0.54, 0.485),
        (0.98, 0.485), (0.995, 0.455), (1.035, 0.455), (1.05, 0.473),
        (1.39, 0.473), (1.41, 0.435), (1.45, 0.432),
        (1.46, 0.449), (2.30, 0.449),
        (2.31, 0.440), (2.66, 0.440),
        (2.67, 0.449), (3.30, 0.449),
        (3.31, 0.432), (3.86, 0.432),
        # Sharp, short shoulder: small retaining lip, then a steep face into the head.
        (3.865, 0.475), (3.895, 0.480), (3.900, 0.462),
        (3.925, 0.462), (4.015, 0.638), (4.030, 0.650),
        (4.945, 0.650), (4.953, 0.620), (4.985, 0.620), (4.993, 0.650),
        (L - 0.018, 0.650),
    ]
    prof += front_profile(L, 0.650, inner, depth)[1:]
    body = lathe('body', prof, 64)
    # REIN head is mostly smooth. Only the real very shallow flats at the front remain;
    # the rear half of the head and the rear bezel section are fully round.
    for i in range(3):
        a = math.radians(90 + 120 * i)
        # Shallow radial cut whose rear end rolls out of the surface.
        pts = []
        for x, h in ((5.40, 0.651), (5.47, 0.632), (L + 0.08, 0.632)):
            for y in (h, 0.95):
                for z in (-0.60, 0.60):
                    pts.append((x, y, z))
        cut = radial(hull('shallow_flat', pts), a)
        boolean(body, cut)
    P(parts, body)

    # Integral cable-exit boss; no cable.
    P(parts, box('cable_boss', 0.67, 0.84, -0.515, -0.40, -0.095, 0.095), bev=0.018)
    # Integral Scout lugs and connecting spine.
    for x0, x1 in ((1.82, 2.18), (2.78, 3.14)):
        P(parts, box('lug', x0, x1, -0.21, 0.21, -0.54, -0.34), bev=0.022)
    P(parts, box('spine', 1.88, 3.08, -0.14, 0.14, -0.50, -0.36), bev=0.018)

    # Rubber side buttons on the tail collar (two opposite oval buttons).
    for a in (math.radians(35), math.radians(180)):
        def oval(name, rx, rz, h0, h1):
            pts = []
            for k in range(20):
                t = TAU * k / 20
                x = 0.75 + rx * math.cos(t)
                z = rz * math.sin(t)
                for h in (h0, h1):
                    pts.append((x, h, z))
            return radial(hull(name, pts), a)
        P(parts, oval('button_rim', 0.145, 0.105, 0.40, 0.491), 'body', bev=0.006)
        P(parts, oval('side_button', 0.120, 0.083, 0.45, 0.505), 'rubber', bev=0.009)
        for dx in (-0.055, 0.0, 0.055):
            rib = box('button_rib', 0.75 + dx - 0.009, 0.75 + dx + 0.009, 0.498, 0.512, -0.052, 0.052)
            P(parts, radial(rib, a), 'rubber')

    # Pointed panel on the rear tube, left blank.
    # Build the panel as a curved skin following the tube.
    bm = bmesh.new()
    # subdivided curved strips
    cols = []
    for j in range(13):
        x = 1.47 + (3.28 - 1.47) * j / 12
        half = 0.45 if x <= 3.05 else max(0.012, 0.45 * (3.28 - x) / 0.23)
        base = 0.449 if x < 2.305 or 2.665 <= x < 3.305 else 0.440
        col = []
        for k in range(5):
            a = 0.17 - half + 2 * half * k / 4
            col.append((x, a, base))
        cols.append(col)
    outer = [[bm.verts.new(V(*polar(x, r + 0.009, a))) for x, a, r in col] for col in cols]
    inside = [[bm.verts.new(V(*polar(x, r - 0.018, a))) for x, a, r in col] for col in cols]
    for j in range(len(cols) - 1):
        for k in range(4):
            bm.faces.new((outer[j][k], outer[j + 1][k], outer[j + 1][k + 1], outer[j][k + 1]))
            bm.faces.new((inside[j][k + 1], inside[j + 1][k + 1], inside[j + 1][k], inside[j][k]))
        for k in (0, 4):
            bm.faces.new((outer[j][k], inside[j][k], inside[j + 1][k], outer[j + 1][k]))
    for j in (0, len(cols) - 1):
        for k in range(4):
            bm.faces.new((outer[j][k], outer[j][k + 1], inside[j][k + 1], inside[j][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    P(parts, _obj('blank_tail_panel', bm))

    P(parts, lathe('tail_button', [(0.035, 0), (0.035, 0.20), (0.055, 0.27), (0.085, 0.27), (0.085, 0)]), 'rubber')
    optics(parts, L, inner, depth)
    finish(parts, 'lights_rein3.glb')


def build_plhv2():
    reset(); rough.MATS.clear()
    L = 5.375
    parts = []
    inner, depth = 0.516, 0.25
    prof = [
        (0.09, 0), (0.09, 0.285), (0.025, 0.31), (0, 0.34),
        (0, 0.445), (0.025, 0.490), (0.045, 0.494),
        (0.43, 0.494), (0.46, 0.486), (0.56, 0.425),
    ]
    # Three rounded circumferential tail fins, separated by deep rounded grooves.
    for c in (0.605, 0.755, 0.905):
        for j in range(7):
            t = -1 + 2 * j / 6
            x = c + 0.073 * t
            r = 0.374 + 0.073 * (math.cos(t * math.pi / 2) ** 0.7)
            prof.append((x, r))
    prof += [
        (0.995, 0.385), (1.025, 0.428), (1.12, 0.428),
        (3.18, 0.428),
        (3.22, 0.500), (3.425, 0.500), (3.438, 0.490),
        (3.450, 0.535), (3.525, 0.575),
        (L - 0.018, 0.575),
    ]
    prof += front_profile(L, 0.575, inner, depth)[1:]
    body = lathe('body', prof, 64)

    # Longer, deeper flutes with rounded bottoms and rounded ends.
    x0, x1 = 3.57, 5.12
    width = 0.092
    for i in range(6):
        a = TAU * i / 6
        bm = bmesh.new()
        rings = []
        # Cross-sections along the flute. The inner boundary is rounded.
        samples = []
        for j in range(5):
            t = j / 4
            ang = t * math.pi / 2
            samples.append((x0 + width * (1 - math.cos(ang)), math.sin(ang)))
        for j in range(5):
            t = j / 4
            ang = t * math.pi / 2
            samples.append((x1 - width + width * math.sin(ang), math.cos(ang)))
        for x, s in samples:
            s = max(s, 0.025)
            w = width * s
            # Keep a single closed cutter: rounded channel below, wide opening above.
            sec = []
            for k in range(9):
                t = math.pi * k / 8
                z = -w * math.cos(t)
                h = 0.558 - 0.100 * math.sin(t) * (s ** 0.65)
                sec.append((z, h))
            sec += [(w, 0.85), (-w, 0.85)]
            rings.append([bm.verts.new(V(x, h, z)) for z, h in sec])
        n = len(rings[0])
        for j in range(len(rings) - 1):
            for k in range(n):
                q = (k + 1) % n
                bm.faces.new((rings[j][k], rings[j][q], rings[j + 1][q], rings[j + 1][k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        boolean(body, radial(_obj('flute', bm), a))
    P(parts, body)

    # Two integral faceted clamp rings, chamfered, with Scout tabs on -z only.
    for x0, x1 in ((1.18, 1.50), (2.06, 2.38)):
        lo, hi = x0 - 0.03, x1 + 0.03
        collar = rough.octo_x(0.466, lo, hi, n=6, rot=0.0)
        P(parts, collar, bev=0.018)
        tab = box('tab', x0 + 0.01, x1 - 0.01, -0.235, 0.235, -0.72, -0.34)
        P(parts, tab, bev=0.018)
    P(parts, lathe('tail_button', [(0.045, 0), (0.045, 0.22), (0.065, 0.27), (0.10, 0.27), (0.10, 0)]), 'rubber')
    optics(parts, L, inner, depth)
    finish(parts, 'lights_plhv2.glb')


def build_m340dft():
    reset(); rough.MATS.clear()
    L = 4.80
    parts = []
    inner, depth = 0.578, 0.45
    f0, f1 = 3.10, 3.68   # longer faceted section, approx from m340_side.jpg
    prof = [
        # Hollow-looking rear tail shroud around the domed knurled switch.
        (0.25, 0), (0.25, 0.405), (0.018, 0.430), (0, 0.445),
        (0, 0.465), (0.025, 0.485),
        (0.44, 0.485), (0.465, 0.465), (0.515, 0.405),
        (0.525, 0.382), (0.555, 0.382), (0.565, 0.365),
        (0.865, 0.365), (0.875, 0.397),
        (0.935, 0.397), (0.945, 0.380),
        (0.975, 0.380), (0.99, 0.440),
        (1.025, 0.452), (1.255, 0.452),
        (1.263, 0.443), (1.285, 0.443), (1.293, 0.452),
        (1.975, 0.452), (1.983, 0.443), (2.005, 0.443), (2.013, 0.452),
        (2.36, 0.452), (2.38, 0.485),
        (2.405, 0.485), (2.415, 0.500),
        (2.46, 0.525), (2.64, 0.536),
        (2.66, 0.536), (2.68, 0.528),
        (2.84, 0.545), (3.045, 0.548),
        # Dark separating grooves behind the longer faceted section.
        (3.052, 0.520), (3.067, 0.520), (3.073, 0.545),
        (3.084, 0.545), (3.090, 0.515), (3.105, 0.505),
        (3.68, 0.550),
        (3.68, 0.612), (3.695, 0.629),
    ]
    prof += front_profile(L, 0.629, inner, depth)
    body = lathe('body', prof, 48)

    # Front bezel on the M340 has a slightly scalloped rim (m340_isoL.jpg).
    for deg in (35, 215):
        cutter = box('rim_cut', L - 0.025, L + 0.15, 0.607, 0.90, -0.12, 0.12)
        boolean(body, radial(cutter, math.radians(deg)))

    # Four radial lanyard holes through the rear shroud only.
    for k in range(4):
        a = TAU * k / 4
        cutter = cyl('lanyard', polar(0.15, 0.46, a), (0, math.cos(a), math.sin(a)), 0.070, 0.22, 20)
        boolean(body, cutter)
    P(parts, body)

    # Eight planar facets, tapering toward the rear.
    bm = bmesh.new()
    rings = []
    for xx, flat_r in ((f0, 0.535), (f1, 0.578)):
        rc = flat_r / math.cos(math.pi / 8)
        rings.append([bm.verts.new(V(*polar(xx, rc, TAU * (k + 0.5) / 8))) for k in range(8)])
    for k in range(8):
        j = (k + 1) % 8
        bm.faces.new((rings[0][k], rings[0][j], rings[1][j], rings[1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    P(parts, _obj('faceted_section', bm), smooth=False)

    P(parts, diamond_grid('collar_knurl', 0.565, 0.865, 0.394, diamonds=18, rows=3, depth=0.020), 'knurl', smooth=False)
    P(parts, diamond_grid('tail_switch_knurl', 0, 0, 0.285, diamonds=12, depth=0.014, rear_dome=True), 'knurl', smooth=False)

    optics(parts, L, inner, depth)
    finish(parts, 'lights_m340dft.glb')


def finish(parts, filename):
    rough.save_parts(parts, filename)


BUILDERS = {
    'lights_rein3': build_rein3,
    'lights_plhv2': build_plhv2,
    'lights_m340dft': build_m340dft,
}
if __name__ == '__main__':
    only = rough.ONLY
    for name, fn in BUILDERS.items():
        if only is None or name in only:
            fn()
    print('DONE!')

