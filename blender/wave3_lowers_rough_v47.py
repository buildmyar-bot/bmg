"""Wave 3 Stage 1 rough lower mockups — Radian ADAC-15 & Anderson AM-15 depth-accurate rebuild.
Every lateral half-width follows /workspace/bmg-scratch/wave3/depth-notes.md.
Uses clean 2-ring non-coplanar frustums for sloped pockets/pads so Blender exact booleans + bevels
produce watertight, spike-free, facet-free geometry.

Run:
  /workspace/bmg-scratch/rblender -b --python blender/wave3_lowers_rough_v47.py -- <out_dir> [names...]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *

args = sys.argv[sys.argv.index('--') + 1:]
out_dir = args[0] if args else 'blender/mockups_v47'
names = args[1:] if len(args) > 1 else ['radian', 'anderson']
os.makedirs(out_dir, exist_ok=True)

# --- Fixed interface constants (identical to m4e1_lower.py) ---
W_BODY = 0.440
W_TANG = 0.440
BY = 0.15
R_RING = 0.660
L, R = -1, 1
MOUTH = lambda x: -2.55 + (x - 6.47) * (0.44 / 2.5)


def arc_pts(cx, cy, r, a0_deg, a1_deg, n=12):
    return [(cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
             cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)))
            for i in range(n + 1)]


def sloped_pocket(cuts, name, side, z_surf, poly_outer, poly_inner, depth):
    """2-ring non-coplanar frustum pocket (no coplanar ring at z_surf -> zero boolean/bevel spikes)."""
    z_out = (z_surf + 0.12) if side > 0 else -(z_surf + 0.12)
    z_flr = (z_surf - depth) if side > 0 else -(z_surf - depth)
    pts = [(x, y, z_out) for x, y in poly_outer] + [(x, y, z_flr) for x, y in poly_inner]
    cuts.append(hull(name, pts))


def sloped_pad(adds, name, side, z_base, poly_base, poly_top, z_top):
    """2-ring non-coplanar frustum raised pad (smooth forged/billet sloped transition, zero coplanar seams)."""
    z_in = (z_base - 0.08) if side > 0 else -(z_base - 0.08)
    zt = z_top if side > 0 else -z_top
    pts = [(x, y, z_in) for x, y in poly_base] + [(x, y, zt) for x, y in poly_top]
    adds.append(hull(name, pts))


def inset_rrect(x0, x1, y0, y1, r, ins, n=5):
    return rrect(x0 + ins, x1 - ins, y0 + ins, y1 - ins, max(0.02, r - ins * 0.7), n)


def make_ctrl_box(name, x0, x1, y0, y1, z0, z1, r=0.025):
    ob = prism(name, rrect(x0, x1, y0, y1, min(r, (x1 - x0) * 0.4, (y1 - y0) * 0.4), 4), z0, z1)
    bevel(ob, min(0.014, abs(z1 - z0) * 0.25), 2, 35)
    return ob


def make_ctrl_cyl(name, c, axis, r, length, segs=24):
    ob = cyl(name, c, axis, r, length, segs)
    bevel(ob, min(0.014, r * 0.2), 2, 35)
    return ob


def piece(name, S, region, hw, draft=0.0, yref=0.0):
    s = prism(name, S, -hw, hw, draft, yref)
    r = prism(name + '_r', region, -2, 2)
    boolean(s, r, 'INTERSECT')
    return s


def make_silhouette(kind):
    rear_bot_x = -0.50 if kind == 'radian' else -0.54
    top_front = [
            (-0.54, 0.77), (-0.42, 0.81), (-0.04, 0.80),
            (-0.02, 0.42), (0.02, 0.14), (0.09, -0.08),
            (0.20, -0.26), (0.34, -0.39), (0.52, -0.48),
            (0.60, -0.49), (6.72, -0.49),
            (6.85, -0.52), (6.94, -0.61), (6.97, -0.72),
            (6.94, -0.84), (6.86, -0.92), (6.72, -0.98),
        ]
    if kind == 'anderson':
        # Circular rear and top of the buffer tower, then the original front blend, subdivided.
        cx, cy, rr = 0.08, 0.15, 0.665
        tower = arc_pts(cx, cy, rr, 152, 100, 20)
        blend_ctrl = [tower[-1], (-0.02, 0.42), (0.02, 0.14), (0.09, -0.08),
                      (0.20, -0.26), (0.34, -0.39), (0.52, -0.48), (0.62, -0.49)]
        blend = []
        for i in range(len(blend_ctrl) - 1):
            x0, y0 = blend_ctrl[i]
            x1, y1 = blend_ctrl[i + 1]
            for k in range(4):
                t = k / 4
                blend.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        top_front = tower + blend + [
            (6.72, -0.49),
            (6.85, -0.52), (6.94, -0.61), (6.97, -0.72),
            (6.94, -0.84), (6.86, -0.92), (6.72, -0.98),
        ]
    if kind == 'radian':
        mw_front = [
            (6.60, -1.08), (6.52, -1.24), (6.50, -2.22),
            (6.64, -2.42), (6.64, -2.53), (6.48, -2.57),
        ]
        bot = [
            (3.96, -2.99), (3.80, -3.02), (2.96, -3.17), (2.82, -3.17),
            (2.05, -2.99), (1.72, -2.99), (1.70, -2.66),
        ]
    else:
        mw_front = [
            (6.58, -1.08), (6.49, -1.28), (6.48, -2.34),
            (6.56, -2.47), (6.54, -2.54), (6.44, -2.57),
        ]
        bot = [
            (3.98, -2.88), (3.92, -2.95), (3.82, -2.99), (3.70, -2.99), (3.62, -2.94), (3.56, -2.86), (3.52, -2.78),
            (2.20, -2.78),
            (2.14, -2.88), (2.06, -2.96), (1.94, -2.99), (1.82, -2.96), (1.74, -2.88), (1.70, -2.76), (1.70, -2.66),
        ]
    rear = [
        (1.53, -2.66), (1.12, -2.42), (0.58, -2.10),
        (0.46, -1.97), (0.46, -1.72),
        (0.28, -1.71), (0.16, -1.62), (0.06, -1.48),
        (-0.04, -1.30), (-0.16, -1.19), (-0.30, -1.15),
        (rear_bot_x, -1.14), (-0.56, -0.50), (-0.56, 0.45),
    ]
    return top_front + mw_front + bot + rear


def make_guard_cut(kind):
    if kind == 'radian':
        return rounded_poly(
            [(3.84, -1.78), (2.02, -1.78), (2.02, -2.68), (2.88, -2.98), (3.84, -2.74)],
            [0.18, 0.22, 0.16, 0.12, 0.16], 6
        )
    else:
        # Anderson AM-15: noticeably flat top (y=-1.72) with tighter upper corners (r=0.28)
        # flat top, rounded upper corners; lower ears short, curved and rounded, open at the bottom
        # Opening traced from anderson_pa_02: flat top, rounded upper corners,
        # lower sides curve inward, ears short and rounded, open at the bottom.
        ul = arc_pts(2.34, -2.04, 0.28, 180, 90, 12)
        ur = arc_pts(3.36, -2.04, 0.28, 90, 0, 12)
        rear_in = arc_pts(2.02, -2.48, 0.20, 200, 320, 8)
        front_in = arc_pts(3.68, -2.48, 0.20, 220, 340, 8)
        return ([(1.88, -3.30), (1.88, -2.48)]
                + rear_in
                + [(2.06, -2.32)]
                + ul + ur
                + [(3.64, -2.32)]
                + front_in
                + [(3.84, -2.48), (3.84, -3.30)])


def build_radian():
    reset()
    S = make_silhouette('radian')
    GUARD = make_guard_cut('radian')

    # Measured levels from wave3/depth-notes.md:
    W_RAIL = 0.575   # raised upper magwell rail, A-DAC flat, mag fence, vertical rounded finger, pivot ears
    W_MW = 0.530     # stepped-in magwell side wall (grid rib surface)
    P_DEPTH = 0.022  # shallow 2x2 pocket depth (floor at 0.508)
    W_FLARE = 0.630  # bold billet flared magwell skirt
    W_GUARD = 0.315  # integral billet trigger guard half-width

    # 1. Main body (+-0.440)
    body = piece('body', S, [
        (-0.04, 1.5), (7.3, 1.5), (7.3, -1.66), (0.46, -1.66),
        (0.46, -3.0), (-1.0, -3.0), (-1.0, -1.10), (-0.04, -1.10)
    ], W_BODY)

    # 2. Stepped-in main magwell wall (+-0.530)
    MW_BOT = lambda x: MOUTH(x) + 0.12
    mw = piece('mw', S, [
        (3.85, -0.76), (6.65, -0.76), (6.65, MW_BOT(6.65)),
        (3.92, MW_BOT(3.92)), (3.85, -1.78)
    ], W_MW)

    # 3. SINGLE clean non-overlapping raised polygon per side for upper rail + A-DAC flat + vertical rounded finger (+-0.575)
    # Right side: one continuous polygon -> ZERO coplanar boolean seams!
    r_farc = arc_pts(4.70, -2.33, 0.13, 0, -180, 10)  # rounded bottom of vertical finger (x 4.57..4.83)
    r_poly = [
        (3.48, -0.49), (7.05, -0.49), (7.05, -1.04), (6.62, -1.04), (6.52, -0.84),
        (4.83, -0.84),
    ] + r_farc + [
        (4.57, -1.66), (3.48, -1.66),
    ]
    r_raised = prism('r_raised', r_poly, 0.36, W_RAIL)
    boolean(r_raised, prism('r_raised_s', S, -1, 1), 'INTERSECT')

    # Left side: one continuous polygon -> upper rail + vertical rounded finger!
    l_farc = arc_pts(4.70, -2.33, 0.13, 0, -180, 10)
    l_poly = [
        (3.48, -0.49), (7.05, -0.49), (7.05, -1.04), (6.62, -1.04), (6.52, -0.84),
        (4.83, -0.84),
    ] + l_farc + [
        (4.57, -1.66), (3.96, -1.66), (3.96, -1.06), (3.48, -1.06),
    ]
    l_raised = prism('l_raised', l_poly, -W_RAIL, -0.36)
    boolean(l_raised, prism('l_raised_s', S, -1, 1), 'INTERSECT')

    # 4. Grip tang & integral trigger guard
    tang = piece('tang', S, [(0.46, -1.66), (1.60, -1.66), (1.60, -3.2), (0.46, -3.2)], W_TANG)
    boolean(tang, bar('tang_b', (0.2, -1.805), (1.9, -2.902), W_TANG, 3, 0.16, 5), 'INTERSECT')
    guard = piece('guard', S, [(1.60, -1.58), (3.94, -1.58), (3.94, -3.5), (1.60, -3.5)], W_GUARD)

    # 5. Bold billet flared magwell skirt (clean sloped transition 0.530 -> 0.630, strictly bounded by S)
    flare = hull('flare', [
        (x, MOUTH(x) + dy, s * hw)
        for x in (3.92, 6.72)
        for dy, hw in ((0.36, W_MW - 0.02), (0.12, W_FLARE), (-0.02, W_FLARE))
        for s in (-1, 1)
    ])
    boolean(flare, prism('flare_s', S, -1, 1), 'INTERSECT')

    # 6. Clean round buffer-tube ring (45-deg billet top chamfers cut cleanly in DIFFERENCE below!)
    ring = prism('ring', S, -0.8, 0.8)
    boolean(ring, box('rr', -1.0, -0.02, -1.20, 0.90, -2, 2), 'INTERSECT')
    boolean(ring, box('rtop', -0.56, -0.02, 0.40, 1.0, -0.8, 0.8), 'UNION')
    sec = ([(R_RING * math.cos(a), BY + R_RING * math.sin(a)) for a in [i * math.pi / 32 for i in range(-4, 37)]]
           + [(-W_BODY, -1.20), (W_BODY, -1.20)])
    boolean(ring, hull('rc', [(x, yy, zz) for x in (-1.5, 0.5) for zz, yy in sec]), 'INTERSECT')

    web_pts = [(-0.02, BY + R_RING * math.sin(a) * 0.82, R_RING * math.cos(a) * 0.85)
               for a in [i * math.pi / 16 for i in range(0, 17)]]
    for zz in (-W_BODY, W_BODY):
        web_pts.extend([(0.48, -0.49, zz), (0.48, -0.52, zz), (-0.02, -0.52, zz)])
    bweb = hull('bweb', web_pts)
    boolean(bweb, prism('bweb_s', S, -1, 1), 'INTERSECT')

    lower = body
    for p in (mw, r_raised, l_raised, tang, guard, flare, ring, bweb):
        boolean(lower, p, 'UNION')
    clean(lower)

    # --- Cuts ---
    cuts = []
    # Billet 45-deg top chamfers on buffer-tower ring (clean boolean planes, zero pinched verts!)
    for sg in (L, R):
        cuts.append(hull(f'c_rcham_{sg}', [
            (x, yy, sg * zz)
            for x in (-0.80, 0.10)
            for yy, zz in ((0.62, 0.40), (0.95, 0.40), (0.95, 0.85), (0.40, 0.85))
        ]))
    cuts += [box('c_fslot', 6.36, 7.3, -1.03, 1, -0.255, 0.255),
             box('c_rslot', 0.18, 0.93, -0.98, 1, -0.228, 0.228)]
    cuts += [box('c_fcg', 0.92, 3.80, -1.62, 1, -0.33, 0.33),
             box('c_trig', 2.55, 3.62, -2.2, -1.4, -0.13, 0.13)]
    cuts += [box('c_mw', 3.97, 6.41, -3.8, -1.0, -0.45, 0.45),
             box('c_mwt', 3.97, 6.41, -1.1, 1, -0.40, 0.40)]
    f0, f1 = 3.97 - 0.05, 6.41 + 0.05
    cuts += [hull('c_mouth',
                  [(x, MOUTH(x) - 0.02, s * 0.525) for x in (f0, f1) for s in (-1, 1)] +
                  [(x, MOUTH(x) + 0.26, s * 0.450) for x in (3.97, 6.41) for s in (-1, 1)] +
                  [(x, MOUTH(x) - 0.30, s * 0.525) for x in (f0, f1) for s in (-1, 1)])]
    cuts += [prism('c_guard', GUARD, -1, 1)]

    cuts += [cyl('c_bore', (0.2, BY, 0), 'x', 0.594, 1.6, 48),
             hull('c_chamf', [(-0.70, BY, 0)] +
                  [(-0.60, BY + 0.645 * math.cos(a), 0.645 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]] +
                  [(-0.47, BY + 0.57 * math.cos(a), 0.57 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]]),
             cyl('c_rpock', (-0.56, -0.82, 0), 'x', 0.20, 0.28, 24)]

    for i, (x, y, r) in enumerate([
        (6.75, -0.72, 0.126), (0.555, -0.72, 0.126),
        (3.25, -1.08, 0.08), (2.41, -1.40, 0.08),
        (1.35, -1.18, 0.19), (3.74, -1.28, 0.085)
    ]):
        cuts.append(cyl(f'c_pin{i}', (x, y, 0), 'z', r, 2, 24 if r > 0.1 else 16))

    cuts += [box('c_bc', 3.48, 3.97, -1.07, 1.0, -0.8, -0.445),
             box('c_bcs', 3.68, 3.82, -1.07, 1.0, -0.8, -0.30),
             prism('c_mcs', rrect(3.56, 4.82, -1.58, -1.28, 0.06, 4), -0.85, -0.46)]

    # Right mag-button pocket in raised A-DAC fence (+0.575 -> +0.485)
    sloped_pocket(cuts, 'c_mbp', R, W_RAIL,
                  rrect(3.54, 4.04, -1.58, -0.94, 0.09, 4),
                  rrect(3.62, 3.96, -1.50, -1.02, 0.06, 4), 0.090)
    cuts += [cyl('c_mbh', (3.79, -1.26, 0.3), 'z', 0.09, 0.8, 16)]

    # Subtle 45-deg chamfer on front vertical magwell corners
    for sg in (L, R):
        cuts.append(hull(f'c_fcham_{sg}', [
            (x, y, sg * zz)
            for y in (-2.28, -0.84)
            for x, zz in ((6.45, 0.56), (6.68, 0.56), (6.68, 0.46))
        ]))

    # Shallow sloped-wall 2x2 magwell pockets + rear lower pocket (0.022" deep into 0.530" wall!)
    for sg in (L, R):
        for nm, (x0, x1, y0, y1, r) in [
            ('mt', (4.94, 5.90, -1.52, -0.90, 0.09)),
            ('mb', (4.94, 5.90, -2.42, -1.66, 0.09)),
            ('ft', (6.02, 6.42, -1.52, -0.90, 0.08)),
            ('fb', (6.02, 6.42, -2.26, -1.66, 0.08)),
            ('rl', (4.02, 4.46, -2.52, -1.72, 0.07)),
        ]:
            sloped_pocket(cuts, f'rad_{nm}_{sg}', sg, W_MW,
                          rrect(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, r + 0.01, 5),
                          inset_rrect(x0, x1, y0, y1, r, 0.020, 5),
                          P_DEPTH)

    # 6 subtle horizontal front serration grooves (0.020" deep across front face & chamfered corners)
    for i in range(6):
        yy = -2.18 + i * 0.165
        cuts.append(prism(f'rad_fs_{i}', [
            (6.480, yy - 0.015), (6.64, yy - 0.030), (6.64, yy + 0.030), (6.480, yy + 0.015)
        ], -0.54, 0.54))

    n = (-0.54, -0.84, 0)
    cuts += [cyl('c_gs', (1.0, -2.31, 0), n, 0.11, 0.9, 20),
             cyl('c_ts', (0.62, -2.06, 0), n, 0.05, 0.9, 12)]

    boolean(lower, cuts, 'DIFFERENCE')
    clean(lower)
    for p_ in lower.data.polygons:
        p_.use_smooth = True
    bevel(lower, 0.016, 2, 34, harden=True)

    prof = [(-0.50, 0.600)]
    for i in range(7):
        x = -0.48 + i * 0.0625
        prof += [(x, 0.594), (x + 0.031, 0.562), (x + 0.0625, 0.594)]
    prof += [(prof[-1][0], 0.600)]
    thr = lathe_x('thr', prof, 48)
    for v in thr.data.vertices:
        v.co += V(0, BY, 0)
    for p_ in thr.data.polygons:
        p_.use_smooth = False

    ctrls = []
    bc_top = prism('c_rad_bctop', rounded_poly(
        [(3.42, -0.48), (4.14, -0.48), (4.10, -0.15), (3.88, 0.10), (3.44, 0.10)],
        [0.03, 0.03, 0.05, 0.04, 0.04], 4
    ), -0.58, -0.35)
    bevel(bc_top, 0.015, 2, 35)
    ctrls.append(bc_top)
    ctrls.append(make_ctrl_box('c_rad_bcstem', 3.68, 3.86, -1.08, -0.44, -0.58, -0.36, 0.02))
    ctrls.append(make_ctrl_box('c_rad_bclow', 3.58, 3.92, -1.10, -0.92, -0.61, -0.42, 0.025))
    ctrls.append(make_ctrl_box('c_rad_lmbar', 3.60, 4.78, -1.56, -1.32, -0.61, -0.45, 0.025))
    ctrls.append(make_ctrl_box('c_rad_lmpad', 3.30, 3.62, -1.60, -1.24, -0.65, -0.45, 0.03))
    ctrls.append(make_ctrl_box('c_rad_rbbar', 3.44, 4.62, -0.92, -0.62, 0.44, 0.62, 0.03))
    ctrls.append(make_ctrl_box('c_rad_rbpad', 2.86, 3.48, -0.98, -0.54, 0.44, 0.66, 0.04))
    ctrls.append(make_ctrl_box('c_rad_rmbtn', 3.66, 3.92, -1.48, -1.06, 0.46, 0.64, 0.11))
    ctrls.append(make_ctrl_cyl('c_rad_scyl', (1.35, -1.18, 0), 'z', 0.185, 0.94, 24))
    ctrls.append(make_ctrl_box('c_rad_slevL', 0.66, 1.38, -1.28, -1.08, -0.60, -0.44, 0.06))
    ctrls.append(make_ctrl_cyl('c_rad_sbaseL', (1.35, -1.18, -0.50), 'z', 0.22, 0.12, 24))
    ctrls.append(make_ctrl_box('c_rad_slevR', 0.90, 1.38, -1.28, -1.08, 0.44, 0.60, 0.06))
    ctrls.append(make_ctrl_cyl('c_rad_sbaseR', (1.35, -1.18, 0.50), 'z', 0.22, 0.12, 24))
    ctrls.append(make_ctrl_cyl('c_rad_td', (0.555, -0.72, 0), 'z', 0.125, 0.94, 24))
    ctrls.append(make_ctrl_cyl('c_rad_tdh', (0.555, -0.72, 0.48), 'z', 0.155, 0.06, 24))
    ctrls.append(make_ctrl_cyl('c_rad_pv', (6.75, -0.72, 0), 'z', 0.125, 1.22, 24))
    ctrls.append(make_ctrl_cyl('c_rad_pvh', (6.75, -0.72, 0.60), 'z', 0.165, 0.07, 24))

    mat_rec = material('anoRec', (0.045, 0.047, 0.052), 0.32, 0.45, 0.15)
    mat_ctrl = material('anoCtrl', (0.016, 0.018, 0.021), 0.55, 0.36, 0.15)
    lower.data.materials.append(mat_rec)
    thr.data.materials.append(mat_rec)
    for c in ctrls:
        clean(c)
        finish_normals(c)
        c.data.materials.append(mat_ctrl)

    all_objs = [lower, thr] + ctrls
    out = os.path.join(out_dir, 'lower_radian_rough.glb')
    export_glb(out, all_objs)
    print(f'WROTE {out} TRIS={sum(tris(o) for o in all_objs)} OBJS={len(all_objs)}')


def build_anderson():
    reset()
    S = make_silhouette('anderson')
    GUARD = make_guard_cut('anderson')

    # Measured mil-spec forged levels from wave3/depth-notes.md:
    W_MW = 0.535       # drafted forged magwell wall (0.535 top -> 0.545 bottom)
    W_RFENCE = 0.610   # right raised forged upper fence rib & mag-button fence
    W_LBAND = 0.568    # left subtle raised forged vertical band
    W_LMBOSS = 0.586   # left subtle round forged mag-catch boss rim
    W_FLARE = 0.595    # gradual forged bottom flare bead
    W_GUARD = 0.265    # forked open trigger-guard ear outer half-width

    # 1. Main body (+-0.440)
    body = piece('body', S, [
        (-0.04, 1.5), (7.3, 1.5), (7.3, -1.66), (0.46, -1.66),
        (0.46, -3.0), (-1.0, -3.0), (-1.0, -1.10), (-0.04, -1.10)
    ], W_BODY)

    # 2. Drafted forged magwell wall (+-0.535 top -> +-0.545 bottom)
    MW_BOT = lambda x: MOUTH(x) + 0.14
    mw = piece('mw', S, [
        (3.48, -0.54), (6.52, -0.54), (6.52, -1.15), (7.3, -1.45),
        (7.3, MW_BOT(7.3)), (3.92, MW_BOT(3.92)), (3.92, -1.78), (3.48, -1.64)
    ], W_MW, draft=0.008, yref=-0.54)

    adds = [mw]

    # 3. RIGHT SIDE: slim rolled step parallel to the top deck, blending into the rounded mag-button fence.
    # Re-measured: step crest about +0.555 (approx 0.020 proud of the 0.535 wall), not +0.610.
    # Vertical extent is the slim bead just under the deck, roughly y -0.72 .. -0.96.
    step = cyl('and_rstep', (5.15, -0.84, 0.300), 'x', 0.255, 3.15, 32)
    boolean(step, box('and_rstep_clip', 3.55, 6.62, -0.98, -0.70, 0.50, 0.70), 'INTERSECT')
    adds.append(step)
    fence = prism('and_rmag_fence', rrect(3.46, 4.22, -1.68, -0.52, 0.16, 8), 0.46, 0.575)
    bevel(fence, 0.045, 4, 20)
    adds.append(fence)

    # 4. LEFT SIDE: soft raised vertical band + readable round mag-catch boss
    band = prism('and_lband', rounded_poly(
        [(4.34, -0.56), (5.02, -0.56), (5.02, -2.62), (4.34, -2.74)],
        [0.06, 0.06, 0.08, 0.08], 5), -0.556, -0.46)
    bevel(band, 0.055, 4, 20)
    adds.append(band)
    boss = cyl('and_lmcboss', (4.70, -1.25, -0.50), 'z', 0.30, 0.16, 40)
    boolean(boss, box('and_lmcboss_clip', 4.30, 5.10, -1.62, -0.88, -0.70, -0.545), 'INTERSECT')
    bevel(boss, 0.030, 3, 20)
    adds.append(boss)

    # 5. LEFT SIDE: Two rounded-top pillowy forged bolt-catch bosses (-0.560)
    for i, (x0, x1) in enumerate(((3.43, 3.66), (3.86, 4.09))):
        sloped_pad(adds, f'and_bcb_{i}', L, W_BODY,
                   rrect(x0, x1, -0.96, -0.50, 0.06, 4),
                   rrect(x0 + 0.03, x1 - 0.03, -0.90, -0.54, 0.04, 4), 0.560)

    # Small horizontal forged selector stop tabs on left
    for i, sx in enumerate((0.92, 1.76)):
        sloped_pad(adds, f'and_sst_{i}', L, W_BODY,
                   rrect(sx - 0.13, sx + 0.13, -1.03, -0.91, 0.04, 4),
                   rrect(sx - 0.10, sx + 0.10, -1.00, -0.94, 0.03, 4), 0.485)

    # 6. Grip tang & trigger guard block
    tang = piece('tang', S, [(0.46, -1.66), (1.60, -1.66), (1.60, -3.2), (0.46, -3.2)], W_TANG)
    boolean(tang, bar('tang_b', (0.2, -1.805), (1.9, -2.902), W_TANG, 3, 0.16, 5), 'INTERSECT')
    guard = piece('guard', S, [(1.60, -1.58), (3.94, -1.58), (3.94, -3.5), (1.60, -3.5)], W_GUARD)
    adds += [tang, guard]

    # 7. Gradual forged bottom lip on both sides, plus a rounded bead across the front.
    flare = hull('flare', [
        (x, MOUTH(x) + dy, s * hw)
        for x in (3.88, 6.58)
        for dy, hw in ((0.28, W_MW + 0.004), (0.06, 0.585), (-0.22, 0.585))
        for s in (-1, 1)
    ])
    boolean(flare, prism('flare_s', S, -1, 1), 'INTERSECT')
    adds.append(flare)
    # Front bottom bead, kept inside the side width so the corners do not stick out as tabs.
    front_lip = cyl('and_lip_front', (6.50, MOUTH(6.50) + 0.04, 0.0), 'z', 0.070, 1.02, 32)
    boolean(front_lip, box('and_lip_front_clip', 6.42, 6.72, -3.2, -2.20, -0.56, 0.56), 'INTERSECT')
    adds.append(front_lip)

    # 8. Classic forged buffer-tube ring
    ring = prism('ring', S, -0.8, 0.8)
    boolean(ring, box('rr', -1.0, -0.02, -1.20, 0.90, -2, 2), 'INTERSECT')
    boolean(ring, box('rtop', -0.56, -0.02, 0.40, 1.0, -0.8, 0.8), 'UNION')
    sec = ([(R_RING * math.cos(a), min(0.81, BY + R_RING * math.sin(a))) for a in [i * math.pi / 72 for i in range(-9, 82)]]
           + [(-W_BODY, -1.20), (W_BODY, -1.20)])
    boolean(ring, hull('rc', [(x, yy, zz) for x in (-1.5, 0.5) for zz, yy in sec]), 'INTERSECT')
    web_pts = [(-0.02, BY + R_RING * math.sin(a) * 0.82, R_RING * math.cos(a) * 0.85)
               for a in [i * math.pi / 16 for i in range(0, 17)]]
    for zz in (-W_BODY, W_BODY):
        web_pts.extend([(0.48, -0.49, zz), (0.48, -0.52, zz), (-0.02, -0.52, zz)])
    bweb = hull('bweb', web_pts)
    boolean(bweb, prism('bweb_s', S, -1, 1), 'INTERSECT')
    adds += [ring, bweb]

    lower = body
    for p in adds:
        boolean(lower, p, 'UNION')
    clean(lower)

    # --- Cuts ---
    cuts = []
    # Concave forged front face, below the pivot lugs, curving between the side walls.
    front_cut = cyl('c_front_concave', (8.22, -1.80, 0.0), 'y', 1.76, 1.45, 64)
    boolean(front_cut, box('c_front_lim', 6.43, 8.8, -2.42, -1.05, -0.42, 0.42), 'INTERSECT')
    cuts.append(front_cut)
    cuts += [box('c_fslot', 6.36, 7.3, -1.03, 1, -0.255, 0.255),
             box('c_rslot', 0.18, 0.93, -0.98, 1, -0.228, 0.228)]
    cuts += [box('c_fcg', 0.92, 3.80, -1.62, 1, -0.33, 0.33),
             box('c_trig', 2.55, 3.62, -2.2, -1.4, -0.13, 0.13)]
    cuts += [box('c_mw', 3.97, 6.41, -3.8, -1.0, -0.45, 0.45),
             box('c_mwt', 3.97, 6.41, -1.1, 1, -0.40, 0.40)]
    f0, f1 = 3.97 - 0.05, 6.41 + 0.05
    cuts += [hull('c_mouth',
                  [(x, MOUTH(x) - 0.04, s * 0.515) for x in (f0, f1) for s in (-1, 1)] +
                  [(x, MOUTH(x) + 0.26, s * 0.450) for x in (3.97, 6.41) for s in (-1, 1)] +
                  [(x, MOUTH(x) - 0.30, s * 0.515) for x in (f0, f1) for s in (-1, 1)])]
    cuts += [prism('c_guard', GUARD, -1, 1)]
    cuts += [box('c_earslot_r', 1.66, 2.20, -3.30, -2.62, -0.135, 0.135),
             box('c_earslot_f', 3.50, 4.02, -3.30, -2.62, -0.135, 0.135)]
    cuts += [cyl('c_tgp_r', (1.99, -2.82, 0), 'z', 0.055, 1.2, 16),
             cyl('c_tgp_f', (3.76, -2.82, 0), 'z', 0.055, 1.2, 16)]

    cuts += [cyl('c_bore', (0.2, BY, 0), 'x', 0.594, 1.6, 48),
             hull('c_chamf', [(-0.70, BY, 0)] +
                  [(-0.60, BY + 0.645 * math.cos(a), 0.645 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]] +
                  [(-0.47, BY + 0.57 * math.cos(a), 0.57 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]])]

    for i, (x, y, r) in enumerate([
        (6.75, -0.72, 0.126), (0.555, -0.72, 0.126),
        (3.25, -1.08, 0.08), (2.41, -1.40, 0.08),
        (1.35, -1.18, 0.19), (3.74, -1.28, 0.085)
    ]):
        cuts.append(cyl(f'c_pin{i}', (x, y, 0), 'z', r, 2, 24 if r > 0.1 else 16))

    # Left: open bolt-catch slot between the two bosses + plunger hole + horizontal pin hole
    cuts += [box('c_bcs', 3.67, 3.85, -1.02, 1.0, -0.80, -0.32),
             cyl('c_bcpl', (3.76, -0.98, -0.45), 'z', 0.072, 0.5, 16),
             cyl('c_bcpin', (3.76, -0.72, -0.50), 'x', 0.048, 0.90, 14)]
    # Left: keep raised forged contour around rear of mag-catch slot (only trim below y=-1.56 behind magwell!)
    cuts += [box('c_mwl_bot', 3.40, 3.96, -1.90, -1.56, -1.0, -W_BODY),
             prism('c_mcs', rrect(3.56, 4.98, -1.35, -1.15, 0.095, 6), -0.85, -0.460)]

    # Right: deep oval mag-button pocket in +0.610 fence (floor +0.495) + open pill through-hole
    sloped_pocket(cuts, 'c_mbp', R, W_RFENCE,
                  rrect(3.56, 4.04, -1.54, -0.94, 0.12, 5),
                  rrect(3.64, 3.96, -1.46, -1.02, 0.10, 5), 0.115)
    cuts += [prism('c_mb_open', rrect(3.68, 3.92, -1.42, -1.08, 0.11, 6), 0.30, 0.70)]

    n = (-0.54, -0.84, 0)
    cuts += [cyl('c_gs', (1.0, -2.31, 0), n, 0.11, 0.9, 20),
             cyl('c_ts', (0.62, -2.06, 0), n, 0.05, 0.9, 12)]

    boolean(lower, cuts, 'DIFFERENCE')
    clean(lower)
    for p_ in lower.data.polygons:
        p_.use_smooth = True
    bevel(lower, 0.024, 2, 34, harden=True)

    prof = [(-0.50, 0.600)]
    for i in range(7):
        x = -0.48 + i * 0.0625
        prof += [(x, 0.594), (x + 0.031, 0.562), (x + 0.0625, 0.594)]
    prof += [(prof[-1][0], 0.600)]
    thr = lathe_x('thr', prof, 48)
    for v in thr.data.vertices:
        v.co += V(0, BY, 0)
    for p_ in thr.data.polygons:
        p_.use_smooth = False

    mat_rec = material('anoRec', (0.045, 0.047, 0.052), 0.32, 0.45, 0.15)
    lower.data.materials.append(mat_rec)
    thr.data.materials.append(mat_rec)

    all_objs = [lower, thr]
    out = os.path.join(out_dir, 'lower_anderson_rough.glb')
    export_glb(out, all_objs)
    print(f'WROTE {out} TRIS={sum(tris(o) for o in all_objs)} OBJS={len(all_objs)}')


for k in names:
    if k == 'radian':
        build_radian()
    elif k == 'anderson':
        build_anderson()
