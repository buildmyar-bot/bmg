"""v22 foregrips / hand stops in Blender, app frame of grip2(): origin on the handguard bottom face, x along the bore (+ muzzle),
-y down, +z right. Side outlines traced from the makers' product photos (the deep end / hook faces the muzzle). Published sizes:
Magpul MVG length 3.0 in (magpul.com); Arisaka Hand Stop 1.4 L x 1.3 H x 0.625 W in, Arisaka Vertical Grip 2.5 H x 1.3 W in
(arisakadefense.com). AFG, Magpul hand stop, BCM VG Mod 3 and KAG have no published dimensions: sized from photos against the M-LOK
slot pitch (approx). Polymer grips are moulded: outline prism + front-view taper, voxel-remesh + smooth (organic()), then ribs,
windows, holes and texture are cut 0.05-0.5 in deep. Materials: body, base. No logos or text."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'afg'
reset()
MATS = {}
COL = {'body': (0.08, 0.08, 0.085), 'base': (0.06, 0.06, 0.065)}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.2, 0.7)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=2, smooth=True):
    clean(ob)
    if bev: bevel(ob, bev, segs, 35)
    if smooth: finish_normals(ob)
    else:
        for p in ob.data.polygons: p.use_smooth = True
    M(ob, mat); parts.append(ob); return ob
T = 0.0
def body_from(prof, rad, w0, w1, ymin, sec=None):
    b = prism('fg', rounded_poly(prof, rad, 5), -w0 / 2, w0 / 2)
    sec = sec or [(-w0 / 2, 0.2), (w0 / 2, 0.2), (w0 / 2, -0.15), (w1 / 2, ymin - 0.05), (-w1 / 2, ymin - 0.05), (-w0 / 2, -0.15)]
    boolean(b, xprism('tap', sec, -4, 4), 'INTERSECT')
    return b
def flatten_top(b):                                             # keep the mounting face flat after smoothing
    boolean(b, box('top', -5, 5, -0.005, 1, -2, 2))
def along(p0, p1, n, f):
    """n cutters spaced along the segment p0 -> p1 (side plane); f(x, y, nx, ny) returns one cutter (n = inward normal)."""
    tx, ty = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(tx, ty); tx, ty = tx / L, ty / L
    return [f(p0[0] + tx * L * (k + 0.5) / n, p0[1] + ty * L * (k + 0.5) / n, tx, ty) for k in range(n)]
def notch(x, y, tx, ty, d, w, z0, z1):                          # rectangular groove d deep, w wide, across z0..z1, at a surface point
    nx, ny = -ty, tx                                            # left normal of the travel direction
    pts = [(x - tx * w / 2 - nx * 0.1, y - ty * w / 2 - ny * 0.1), (x + tx * w / 2 - nx * 0.1, y + ty * w / 2 - ny * 0.1),
           (x + tx * w / 2 + nx * d, y + ty * w / 2 + ny * d), (x - tx * w / 2 + nx * d, y - ty * w / 2 + ny * d)]
    return prism('n', pts, z0, z1)

import grips_def as GD
if VAR in GD.GR:   # v28: approved v27 outlines + moulded rounding + M-LOK mounting plate with T-nut slots and screws
    g = GD.GR[VAR]; poly = GD.outline(g); L, W = g['L'], g['W']
    b = prism('fg', poly, -W / 2, W / 2, draft=g['taper'], yref=0.0)
    bevel(b, g.get('bev', 0.06), 3, 30); organic(b, 0.022, 8, 0.9, 0.5); flatten_top(b)
    # grip ribs: shallow transverse grooves cut along the outline where the hand rests (selected by outward normal), as on the real parts
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))) / 2
    sel = {'afg': lambda x, y, nx, ny: ny < -0.5 and y < -0.55 and abs(x) < 1.5, 'kag': lambda x, y, nx, ny: ny < -0.5 and y < -0.35,
           'hs': lambda x, y, nx, ny: nx < -0.4 and y < -0.3, 'mvg': lambda x, y, nx, ny: abs(nx) > 0.75 and y < -1.7, 'vg3': lambda x, y, nx, ny: abs(nx) > 0.75 and y < -1.25}[VAR]
    zs_ = {'afg': [(0.12, 0.6), (-0.6, -0.12)], 'kag': [(0.12, 0.6), (-0.6, -0.12)], 'hs': [(-0.6, 0.6)], 'mvg': [(-0.8, 0.8)], 'vg3': [(-0.8, 0.8)]}[VAR]
    pitch = 0.2 if VAR in ('mvg', 'vg3') else (0.105 if VAR == 'hs' else 0.12); cs = []; acc = 0.0
    RD = 0.025 if VAR == 'hs' else 0.04   # v38: hand-stop grooves shallower + rounded, so they no longer read as blocky teeth
    for i in range(len(poly)):
        p0, p1 = poly[i], poly[(i + 1) % len(poly)]; ex, ey = p1[0] - p0[0], p1[1] - p0[1]; ln = math.hypot(ex, ey)
        if ln < 1e-6: continue
        ox, oy = (ey / ln, -ex / ln) if area > 0 else (-ey / ln, ex / ln)    # outward normal
        tx, ty = -oy, ox                                                      # travel direction whose left normal points inward
        nx_out, ny_out = ox, oy
        d_ = 0.0
        while d_ < ln:
            x, y = p0[0] + ex / ln * d_, p0[1] + ey / ln * d_
            if sel(x, y, nx_out, ny_out):
                for z0, z1 in zs_: cs.append(notch(x, y, tx, ty, RD, 0.04, z0, z1) if VAR != 'hs' else cyl('g', (x, y, 0), 'z', 0.03, z1 - z0, 14))
            d_ += pitch
    print('RIBS', len(cs), 'area', round(area, 2))
    if cs:
        try: boolean(b, cs)
        except Exception as e: print('RIBS FAILED', e)
    if VAR == 'vg3':   # v38: the traced top dip showed through the plate slot; with the top now flat, cut a clean rectangular pocket under the slot so it still reads as a recess
        boolean(b, box('sp', -0.24, 0.24, -0.085, 0.05, -0.1, 0.1))
    P(b, 'body')
    # M-LOK plate: black, slightly proud of the body, rounded, with 1 in pitch oblong T-nut slots on its face and a screw head per slot on each side
    pl = L - 0.18 if L > 2 else L - 0.1; pw = W - 0.03
    plate = box('plate', -pl / 2, pl / 2, -0.15, 0.0, -pw / 2, pw / 2)
    n = max(1, min(3, int((L - 0.4) / 1.0)))
    xs_ = [(k - (n - 1) / 2) * 1.0 for k in range(n)]
    cs = [prism('sl', rounded_poly([(x - 0.24, -0.04), (x + 0.24, -0.04), (x + 0.24, 0.3), (x - 0.24, 0.3)], 0.05, 3), -0.1, 0.1) for x in xs_]
    boolean(plate, join(cs)) if len(cs) > 1 else boolean(plate, cs[0])
    P(plate, 'base', 0.025, 2)
    for x in xs_:
        for s_ in (1, -1):
            P(cyl('scr', (x, -0.075, s_ * (pw / 2 + 0.005)), 'z', 0.045, 0.04, 16), 'base', 0.008)
    xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.z for o in parts for v in o.data.vertices]; zs = [v.co.y for o in parts for v in o.data.vertices]
    print('BMG', VAR, 'L %.2f H %.2f W %.2f' % (max(xs) - min(xs), -min(ys), max(zs) - min(zs)), 'tris', sum(tris(o) for o in parts))
    export_glb(out, parts); print('WROTE', out); raise SystemExit
if VAR == 'afg':      # steep angled wedge, 3.9 L x 1.75 H (dealer listings of MAG598: 3.93 x 1.72 x 1.04; ISS ~3.9 x ~1.8)
    # rear lip (-x, raised), sloped gripping face with two large through-holes, deep hooked front end (+x) with lattice slots
    prof = [(-1.95, T), (1.95, T), (1.95, -1.3), (1.75, -1.72), (1.3, -1.75), (0.95, -1.35), (0.45, -0.82), (-0.4, -0.52),
            (-1.45, -0.4), (-1.85, -0.55), (-1.95, -0.42)]
    b = body_from(prof, [0.04, 0.04, 0.3, 0.22, 0.25, 0.4, 0.6, 0.8, 0.3, 0.15, 0.1], 1.05, 0.9, -1.75)
    organic(b, 0.025, 12, 0.9, 0.35); flatten_top(b)
    ang = math.radians(-16)
    for (hx, hy) in ((-0.85, -0.42), (0.15, -0.68)):             # two large through-holes, normal to the sloped face
        h = cyl('th', (hx, hy, 0), 'y', 0.19, 1.2, 24)
        h.scale = (1.0, 1.0, 1.35); apply_all(h)
        h.rotation_euler = (0, -ang, 0); apply_all(h); boolean(b, h)
    cs = []
    for s_ in (1, -1):                                          # transverse ribs along both edges of the grip face
        cs += along((-1.3, -0.43), (0.6, -0.9), 11, lambda x, y, tx, ty: notch(x, y, tx, ty, 0.06, 0.045, *sorted((s_ * 0.25, s_ * 0.6))))
    boolean(b, join(cs))
    cs = [box('ls', 1.1, 2.2, y0, y0 + 0.12, -0.32, 0.32) for y0 in (-1.55, -1.25, -0.95)]   # lattice slots through the front end
    boolean(b, join(cs))
    P(b, 'body')
elif VAR in ('kag', 'hs'):
    if VAR == 'kag':  # short angled grip: deep leg at the front (+x) with a large teardrop window through the side, serrated ramp
        prof = [(-1.1, T), (1.2, T), (1.2, -0.3), (1.22, -1.35), (1.05, -1.68), (0.7, -1.72), (0.45, -1.5), (0.4, -1.1),
                (0.15, -0.72), (-0.5, -0.42), (-1.1, -0.3)]
        rad = [0.03, 0.03, 0.15, 0.15, 0.18, 0.2, 0.15, 0.25, 0.3, 0.3, 0.1]; w0, w1, ymin = 0.95, 0.85, -1.72
        ser = ((-1.0, -0.31), (0.05, -0.6), 12)
        win = [(0.62, -0.45), (1.05, -0.45), (1.08, -1.2), (0.95, -1.5), (0.7, -1.45), (0.6, -1.0)]; wr = [0.05, 0.05, 0.06, 0.1, 0.1, 0.06]   # teardrop, rounded bottom
    else:             # Magpul hand stop: short base along the rail, curved hook curling forward at the front (+x)
        prof = [(-0.7, T), (0.75, T), (0.75, -0.35), (0.62, -0.95), (0.78, -1.18), (0.6, -1.3), (0.38, -1.12), (0.3, -0.75),
                (0.05, -0.42), (-0.7, -0.22)]
        rad = [0.03, 0.03, 0.12, 0.15, 0.1, 0.1, 0.1, 0.15, 0.15, 0.08]; w0, w1, ymin = 0.8, 0.7, -1.3
        ser = ((0.64, -0.85), (0.72, -0.25), 7); win = None
    b = body_from(prof, rad, w0, w1, ymin)
    organic(b, 0.022, 12, 0.9, 0.4); flatten_top(b)
    p0, p1, n = ser
    boolean(b, join(along(p0, p1, n, lambda x, y, tx, ty: notch(x, y, tx, ty, 0.07, 0.045, -1, 1))))   # cross serrations, full width
    if win: boolean(b, prism('win', rounded_poly(win, wr if VAR == 'kag' else 0.09, 4), -1, 1))                                 # scoop window through the leg
    else:
        for s in (1, -1): boolean(b, prism('pk', rounded_poly([(0.42, -0.25), (0.68, -0.25), (0.62, -0.65), (0.5, -0.65)], 0.06, 3), *sorted((s * (w1 / 2 - 0.08), s))))
    P(b, 'body')
elif VAR in ('mvg', 'vg3'):
    if VAR == 'mvg':  # tapered body, curved front, moulded dimple field, flared top
        prof = [(-0.65, T), (0.65, T), (0.6, -0.45), (0.74, -1.3), (0.7, -2.75), (0.58, -3.0), (-0.58, -3.0), (-0.68, -2.75), (-0.6, -0.5)]
        rad = [0.03, 0.03, 0.4, 0.8, 0.2, 0.12, 0.12, 0.2, 0.4]; H = 3.0
        sec = rounded_poly([(-0.55, 0.2), (0.55, 0.2), (0.55, -0.3), (0.43, -1.3), (0.5, -2.6), (0.47, -3.1), (-0.47, -3.1), (-0.5, -2.6), (-0.43, -1.3), (-0.55, -0.3)], [0, 0, 0.1, 0.6, 0.4, 0, 0, 0.4, 0.6, 0.1], 5)
    else:             # BCM VG Mod 3: short, tapered, texture panel on each side, vertical serrations front and back
        prof = [(-0.62, T), (0.62, T), (0.55, -0.35), (0.57, -2.05), (0.45, -2.2), (-0.48, -2.2), (-0.59, -2.05), (-0.55, -0.35)]
        rad = [0.03, 0.03, 0.25, 0.15, 0.12, 0.12, 0.15, 0.25]; H = 2.2
        sec = rounded_poly([(-0.53, 0.2), (0.53, 0.2), (0.53, -0.3), (0.47, -2.3), (-0.47, -2.3), (-0.53, -0.3)], [0, 0, 0.1, 0, 0, 0.1], 4)
    b = body_from(prof, rad, 1.1, 1.0, -H, sec)
    organic(b, 0.025, 12, 0.9, 0.35); flatten_top(b)
    if VAR == 'mvg':
        from mathutils.bvhtree import BVHTree
        bv = BVHTree.FromObject(b, bpy.context.evaluated_depsgraph_get())
        def sph(c, r):
            bm_ = bmesh.new(); bmesh.ops.create_uvsphere(bm_, u_segments=10, v_segments=6, radius=r)
            for v in bm_.verts: v.co += c
            from bmg import _obj; return _obj('sp', bm_)
        cs = []
        for j in range(10):                                     # spherical dimple field on the curved front face and both sides,
            y = -0.95 - j * 0.2                                 # placed by ray-casting onto the moulded surface (0.045 deep)
            rays = [((3, y, -0.3 + i * 0.2 + (0.1 if j % 2 else 0)), (-1, 0, 0)) for i in range(4)]
            rays += [((-0.42 + i * 0.26 + (0.13 if j % 2 else 0), y, s_ * 3), (0, 0, -s_)) for i in range(4) for s_ in (1, -1)]
            for o, d in rays:
                hit = bv.ray_cast(V(*o), V(*d))
                if hit[0] is not None and abs(hit[1].dot(V(*d))) > 0.6: cs.append(sph(hit[0] + hit[1] * 0.015, 0.06))
        boolean(b, join(cs))
        boolean(b, join([box('rb', -0.9, -0.5, -2.85 + k * 0.1, -2.82 + k * 0.1, -1, 1) for k in range(4)]))   # rear base ribs
    else:
        for s in (1, -1):                                       # recessed texture panel with crosshatch grooves
            zz = s * 0.5
            boolean(b, prism('pn', rounded_poly([(-0.38, -0.5), (0.38, -0.5), (0.4, -1.95), (-0.4, -1.95)], 0.1, 4), *sorted((zz - s * 0.06, zz + s * 0.5))))
            cs = [box('hx', -0.4, 0.4, y, y + 0.03, *sorted((zz - s * 0.1, zz + s * 0.5))) for y in [-0.6 - k * 0.11 for k in range(13)]]
            boolean(b, join(cs))                                # (overlapping cutter sets are applied separately)
            boolean(b, join([box('vx', x, x + 0.03, -1.95, -0.5, *sorted((zz - s * 0.1, zz + s * 0.5))) for x in [-0.33 + k * 0.11 for k in range(7)]]))
        cs = []
        for xe in (0.58, -0.6):                                 # vertical serrations on the front and back edges
            for k in range(8): cs.append(box('vs', xe - 0.08, xe + 0.08, -2.0, -0.45, -0.3 + k * 0.08, -0.27 + k * 0.08))
        boolean(b, join(cs))
    P(b, 'body')
elif VAR == 'ahs':    # Arisaka hand stop: machined aluminium hook (band of constant thickness), hole flower, slot through the hook
    band = [(-0.7, T), (0.45, T), (0.66, -0.25), (0.7, -0.62), (0.6, -1.05), (0.4, -1.28), (0.12, -1.3), (-0.02, -1.18), (0.1, -1.02),
            (0.3, -0.98), (0.42, -0.72), (0.38, -0.42), (0.2, -0.24), (-0.7, -0.2)]
    b = prism('ahs', rounded_poly(band, [0.03, 0.15, 0.2, 0.3, 0.3, 0.15, 0.08, 0.08, 0.1, 0.2, 0.15, 0.15, 0.1, 0.05], 5), -0.3125, 0.3125)
    boolean(b, prism('sl', rounded_poly([(0.2, -1.12), (0.55, -0.9), (0.62, -0.95), (0.27, -1.2)], 0.04, 3), -0.15, 0.15))   # slot through the hook
    cs = [cyl('fh', (0.52 + 0.075 * math.cos(2 * math.pi * i / 6), -0.42 + 0.075 * math.sin(2 * math.pi * i / 6), 0), 'z', 0.024, 1, 12) for i in range(6)]
    cs.append(cyl('fh', (0.52, -0.42, 0), 'z', 0.024, 1, 12))
    boolean(b, join(cs)); boolean(b, cyl('cb', (-0.35, -0.1, 0), 'y', 0.12, 0.4, 20))                  # counterbore for the M-LOK screw
    P(b, 'body', 0.03, 3)
else:                 # Arisaka VG: round body 2.5 in x 1.3 in, raised ring ribs, chamfered top saddle
    R = 0.65; H = 2.5
    b = cyl('vg', (0, -H / 2, 0), 'y', R - 0.06, H, 48)
    rb = [cyl('rib', (0, -0.95 - k * 0.3, 0), 'y', R, 0.18, 48) for k in range(5)]
    for r_ in rb: bevel(r_, 0.05, 3, 30)
    boolean(b, join(rb), 'UNION')
    boolean(b, cyl('ft', (0, -H + 0.12, 0), 'y', R, 0.24, 48), 'UNION')
    boolean(b, prism('vtop', [(-1, T), (-0.3, T), (-1, -0.6)], -1, 1)); boolean(b, prism('vtop2', [(1, T), (0.3, T), (1, -0.6)], -1, 1))
    P(b, 'body', 0.03, 3)
P(box('bp', -0.5, 0.5, -0.02, 0.0, -0.28, 0.28), 'base')
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.z for o in parts for v in o.data.vertices]; zs = [v.co.y for o in parts for v in o.data.vertices]
print('BMG', VAR, 'L %.2f H %.2f W %.2f' % (max(xs) - min(xs), -min(ys), max(zs) - min(zs)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
