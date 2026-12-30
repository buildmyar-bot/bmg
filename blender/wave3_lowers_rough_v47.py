"""Wave 3 Stage 1 rough lower mockups (Radian ADAC-15, LMT MARS-L, ADM UIC, Griffin MK2, Anderson AM-15).
Built cleanly from scratch with bmg.py using the exact interface geometry of m4e1_lower.py
(pin holes, upper mating deck, FCG pocket, grip tang, magwell opening, buffer-tube thread axis & ring),
while giving each lower its own true silhouette, buffer tower, trigger guard, magwell, and included controls.

Run:
  /workspace/bmg-scratch/rblender -b --python blender/wave3_lowers_rough_v47.py -- <out_dir> [names...]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *

args = sys.argv[sys.argv.index('--') + 1:]
out_dir = args[0] if args else 'blender/mockups_v47'
names = args[1:] if len(args) > 1 else ['radian', 'lmt', 'adm', 'griffin', 'anderson']
os.makedirs(out_dir, exist_ok=True)

# --- Fixed interface constants (identical to m4e1_lower.py) ---
W_BODY = 0.43
W_TANG = 0.43
BY = 0.15
R_RING = 0.66
L, R = -1, 1
MOUTH = lambda x: -2.55 + (x - 6.47) * (0.44 / 2.5)


def arc_pts(cx, cy, r, a0_deg, a1_deg, n=12):
    return [(cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
             cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)))
            for i in range(n + 1)]


def make_silhouette(kind):
    """Return clean 2D outer side silhouette S for each lower, keeping all interface landmarks fixed."""
    rear_bot_x = -0.50 if kind == 'radian' else -0.54

    top_front = [
        (-0.54, 0.77), (-0.42, 0.81), (-0.04, 0.80),
        (-0.02, 0.42), (0.02, 0.14), (0.09, -0.08),
        (0.20, -0.26), (0.34, -0.39), (0.52, -0.48),
        (0.60, -0.49), (6.72, -0.49),
        # pivot lug ear around (6.75, -0.72) r=0.22
        (6.85, -0.52), (6.94, -0.61), (6.97, -0.72),
        (6.94, -0.84), (6.86, -0.92), (6.72, -0.98),
    ]

    if kind in ('radian', 'adm'):
        mw_front = [
            (6.60, -1.10), (6.52, -1.28), (6.50, -2.20),
            (6.62, -2.42), (6.62, -2.53), (6.48, -2.57),
        ]
    elif kind == 'griffin':
        mw_front = [
            (6.60, -1.08), (6.51, -1.26), (6.49, -2.22),
            (6.59, -2.44), (6.58, -2.52), (6.46, -2.56),
        ]
    else:
        mw_front = [
            (6.58, -1.08), (6.50, -1.28), (6.48, -2.30),
            (6.55, -2.46), (6.53, -2.53), (6.44, -2.56),
        ]

    if kind == 'radian':
        bot = [
            (3.96, -2.99), (3.80, -3.02), (2.96, -3.17), (2.82, -3.17),
            (2.05, -2.99), (1.72, -2.99), (1.70, -2.66),
        ]
    elif kind in ('adm', 'griffin'):
        bot = [
            (3.96, -2.99), (3.65, -3.00), (3.20, -3.05), (2.80, -3.11),
            (2.62, -3.10), (2.25, -3.00), (1.72, -2.97), (1.70, -2.66),
        ]
    else:
        # Open forged trigger guard (LMT, Anderson): smooth rounded ear tips
        bot = [
            (3.96, -3.04), (3.76, -3.10), (3.62, -3.06), (3.55, -2.85),
            (2.15, -2.85), (2.06, -3.08), (1.84, -3.10), (1.70, -3.04), (1.70, -2.66),
        ]

    # Grip tang sloped bottom + authentic tight concave curve up into horizontal buffer-tower underside
    rear = [
        (1.53, -2.66), (1.12, -2.42), (0.58, -2.10),
        (0.46, -1.97), (0.46, -1.72),
        (0.28, -1.71), (0.16, -1.62), (0.06, -1.48),
        (-0.04, -1.30), (-0.16, -1.19), (-0.30, -1.15),
        (rear_bot_x, -1.14), (-0.56, -0.50), (-0.56, 0.45),
    ]
    return top_front + mw_front + bot + rear


def make_guard_cut(kind):
    """Trigger-guard opening polygon matching each photo."""
    if kind == 'radian':
        return rounded_poly(
            [(3.84, -1.78), (2.02, -1.78), (2.02, -2.68), (2.88, -2.98), (3.84, -2.74)],
            [0.18, 0.22, 0.16, 0.12, 0.16], 6
        )
    elif kind in ('adm', 'griffin'):
        return rounded_poly(
            [(3.82, -1.78), (2.02, -1.78), (1.96, -2.55), (2.74, -2.93), (3.78, -2.74)],
            [0.24, 0.42, 0.42, 0.30, 0.32], 8
        )
    else:
        # Open forged trigger guard (LMT, Anderson): wide smooth semicircular arch leaving slender curved ears
        arch = arc_pts(2.85, -2.44, 0.84, 178, 2, 24)
        return [(1.94, -3.40), (2.02, -2.96)] + arch + [(3.68, -2.96), (3.76, -3.40)]


def piece(name, S, region, hw, draft=0.0, yref=0.0):
    s = prism(name, S, -hw, hw, draft, yref)
    r = prism(name + '_r', region, -2, 2)
    boolean(s, r, 'INTERSECT')
    return s


def side_pocket(cuts, name, side, z_surf, poly, depth):
    z0, z1 = (z_surf - depth, z_surf + 0.35) if side > 0 else (-z_surf - 0.35, -z_surf + depth)
    cuts.append(prism(name, poly, z0, z1))


def side_boss(adds, name, side, z_base, poly, h):
    z0, z1 = (z_base - 0.08, z_base + h) if side > 0 else (-z_base - h, -z_base + 0.08)
    adds.append(prism(name, poly, z0, z1))


def add_front_serrations(cuts, count, y0, dy):
    for i in range(count):
        yy = y0 + i * dy
        # Crisp horizontal serration cutting 0.10" into the magwell front face so it reads clearly in profile
        cuts.append(prism(f'fs_{i}', [
            (6.40, yy - 0.036), (6.68, yy - 0.068), (6.68, yy + 0.068), (6.40, yy + 0.036)
        ], -0.52, 0.52))


def make_ctrl_box(name, x0, x1, y0, y1, z0, z1, r=0.025):
    ob = prism(name, rrect(x0, x1, y0, y1, min(r, (x1 - x0) * 0.4, (y1 - y0) * 0.4), 4), z0, z1)
    bevel(ob, min(0.015, abs(z1 - z0) * 0.25), 2, 35)
    return ob


def make_ctrl_cyl(name, c, axis, r, length, segs=24):
    ob = cyl(name, c, axis, r, length, segs)
    bevel(ob, min(0.015, r * 0.2), 2, 35)
    return ob


def build_controls(kind, W_MW):
    """Build included control sub-meshes per wave3-data-notes.md. Joined AFTER receiver bevels."""
    ctrls = []

    if kind == 'radian':
        # 1. Left extended bolt catch: tall angular trapezoidal paddle rising above top deck + stem + lower catch tab
        bc_top = prism('c_rad_bctop', rounded_poly(
            [(3.42, -0.48), (4.14, -0.48), (4.10, -0.15), (3.88, 0.10), (3.44, 0.10)],
            [0.03, 0.03, 0.05, 0.04, 0.04], 4
        ), -0.56, -0.34)
        bevel(bc_top, 0.015, 2, 35)
        ctrls.append(bc_top)
        ctrls.append(make_ctrl_box('c_rad_bcstem', 3.68, 3.86, -1.08, -0.44, -0.56, -0.36, 0.02))
        ctrls.append(make_ctrl_box('c_rad_bclow', 3.58, 3.92, -1.10, -0.92, -0.59, -0.42, 0.025))
        # 2. Left mag release: horizontal bar + vertical serrated thumb pad
        ctrls.append(make_ctrl_box('c_rad_lmbar', 3.60, 4.78, -1.56, -1.32, -0.60, -0.44, 0.025))
        ctrls.append(make_ctrl_box('c_rad_lmpad', 3.30, 3.62, -1.60, -1.24, -0.64, -0.44, 0.03))
        # 3. Right bolt release: long horizontal bar + bold serrated rear pad
        ctrls.append(make_ctrl_box('c_rad_rbbar', 3.44, 4.62, -0.92, -0.62, 0.43, 0.60, 0.03))
        ctrls.append(make_ctrl_box('c_rad_rbpad', 2.86, 3.48, -0.98, -0.54, 0.43, 0.65, 0.04))
        # 4. Right oval serrated mag release button
        ctrls.append(make_ctrl_box('c_rad_rmbtn', 3.65, 3.93, -1.48, -1.06, 0.44, 0.65, 0.11))
        # 5. Radian Talon 45/90 ambi safety (long lever LEFT, short lever RIGHT)
        ctrls.append(make_ctrl_cyl('c_rad_scyl', (1.35, -1.18, 0), 'z', 0.185, 0.94, 24))
        ctrls.append(make_ctrl_box('c_rad_slevL', 0.66, 1.38, -1.28, -1.08, -0.59, -0.43, 0.06))
        ctrls.append(make_ctrl_cyl('c_rad_sbaseL', (1.35, -1.18, -0.49), 'z', 0.22, 0.12, 24))
        ctrls.append(make_ctrl_box('c_rad_slevR', 0.90, 1.38, -1.28, -1.08, 0.43, 0.59, 0.06))
        ctrls.append(make_ctrl_cyl('c_rad_sbaseR', (1.35, -1.18, 0.49), 'z', 0.22, 0.12, 24))
        # 6. Enhanced takedown & pivot pins
        for px, nm in ((0.555, 'td'), (6.75, 'pv')):
            ctrls.append(make_ctrl_cyl(f'c_rad_{nm}', (px, -0.72, 0), 'z', 0.125, 0.94, 24))
            ctrls.append(make_ctrl_cyl(f'c_rad_{nm}h', (px, -0.72, 0.47), 'z', 0.155, 0.06, 24))

    elif kind == 'lmt':
        # 1. Left bolt catch: classic ping-pong paddle rising above top deck
        ctrls.append(make_ctrl_box('c_lmt_bctop', 3.60, 3.92, -0.48, 0.08, -0.55, -0.35, 0.12))
        ctrls.append(make_ctrl_box('c_lmt_bcstem', 3.70, 3.84, -1.06, -0.44, -0.54, -0.36, 0.02))
        ctrls.append(make_ctrl_box('c_lmt_bclow', 3.64, 3.90, -1.06, -0.92, -0.57, -0.42, 0.02))
        # 2. Left horizontal mag-catch bar + rounded ambi mag-release paddle below
        ctrls.append(make_ctrl_box('c_lmt_lmbar', 3.72, 4.92, -1.34, -1.16, -0.59, -0.44, 0.06))
        ctrls.append(make_ctrl_box('c_lmt_lmpad', 4.16, 4.62, -1.92, -1.46, -0.61, -0.46, 0.10))
        ctrls.append(make_ctrl_box('c_lmt_lmstem', 4.24, 4.38, -1.52, -1.24, -0.59, -0.46, 0.02))
        # 3. Right ambi bolt catch/release: vertical paddle at x~2.95 rising above deck + horizontal bar forward
        ctrls.append(make_ctrl_box('c_lmt_rbtop', 2.80, 3.10, -0.52, 0.06, 0.43, 0.59, 0.11))
        ctrls.append(make_ctrl_box('c_lmt_rbstem', 2.88, 3.02, -1.06, -0.46, 0.43, 0.58, 0.02))
        ctrls.append(make_ctrl_box('c_lmt_rblip', 2.78, 3.12, -1.08, -0.94, 0.43, 0.61, 0.03))
        ctrls.append(make_ctrl_box('c_lmt_rbbar', 3.04, 4.10, -0.86, -0.68, 0.43, 0.57, 0.04))
        # 4. Right oval serrated mag release button in fence
        ctrls.append(make_ctrl_box('c_lmt_rmbtn', 3.66, 3.92, -1.52, -1.12, 0.44, 0.63, 0.11))
        # 5. LMT ambi safety selector (both sides)
        ctrls.append(make_ctrl_cyl('c_lmt_scyl', (1.35, -1.18, 0), 'z', 0.185, 0.92, 24))
        for sg, nm in ((L, 'L'), (R, 'R')):
            z0, z1 = (0.43, 0.58) if sg > 0 else (-0.58, -0.43)
            ctrls.append(make_ctrl_cyl(f'c_lmt_sb{nm}', (1.35, -1.18, sg * 0.48), 'z', 0.21, 0.10, 24))
            ctrls.append(make_ctrl_box(f'c_lmt_sl{nm}', 0.72, 1.38, -1.27, -1.09, z0, z1, 0.07))

    elif kind == 'adm':
        # 1. Left tall angular bolt catch paddle rising above top deck + stem + lower tab + rear thumb pad
        bc_top = prism('c_adm_bctop', rounded_poly(
            [(3.42, -0.48), (4.00, -0.48), (3.98, -0.10), (3.80, 0.12), (3.44, 0.12)],
            [0.03, 0.03, 0.05, 0.04, 0.04], 4
        ), -0.56, -0.34)
        bevel(bc_top, 0.015, 2, 35)
        ctrls.append(bc_top)
        ctrls.append(make_ctrl_box('c_adm_bcstem', 3.68, 3.84, -1.08, -0.44, -0.55, -0.36, 0.02))
        ctrls.append(make_ctrl_box('c_adm_bclow', 3.60, 3.90, -1.08, -0.92, -0.58, -0.42, 0.025))
        ctrls.append(make_ctrl_box('c_adm_lpad', 3.24, 3.60, -1.74, -1.42, -0.60, -0.43, 0.03))
        # 2. Left slender horizontal mag release lever + pivot pin
        ctrls.append(make_ctrl_box('c_adm_lmlev', 3.62, 5.02, -1.36, -1.20, -0.60, -0.44, 0.06))
        ctrls.append(make_ctrl_cyl('c_adm_lmpiv', (3.76, -1.28, -0.56), 'z', 0.05, 0.12, 16))
        # 3. Right angled/swept bolt release lever
        rb_poly = rounded_poly(
            [(3.22, -1.22), (3.56, -1.00), (3.62, -1.04), (3.62, -1.36), (3.22, -1.36)],
            [0.03, 0.03, 0.02, 0.03, 0.03], 4
        )
        rb = prism('c_adm_rblev', rb_poly, 0.43, 0.60)
        bevel(rb, 0.015, 2, 35)
        ctrls.append(rb)
        # 4. Right oval serrated mag release button
        ctrls.append(make_ctrl_box('c_adm_rmbtn', 3.66, 3.92, -1.48, -1.08, 0.44, 0.63, 0.11))
        # 5. Dimpled takedown & pivot pins (safety selector NOT included -> open hole!)
        for px, nm in ((0.555, 'td'), (6.75, 'pv')):
            ctrls.append(make_ctrl_cyl(f'c_adm_{nm}', (px, -0.72, 0), 'z', 0.125, 0.94, 24))
            ctrls.append(make_ctrl_cyl(f'c_adm_{nm}h', (px, -0.72, 0.47), 'z', 0.15, 0.06, 24))

    elif kind == 'griffin':
        # 1. Left rectangular serrated bolt catch paddle rising above top deck + stem + lower tab + rear thumb pad
        ctrls.append(make_ctrl_box('c_grf_bctop', 3.58, 3.98, -0.48, 0.09, -0.55, -0.35, 0.04))
        ctrls.append(make_ctrl_box('c_grf_bcstem', 3.70, 3.84, -1.06, -0.44, -0.55, -0.36, 0.02))
        ctrls.append(make_ctrl_box('c_grf_bclow', 3.62, 3.92, -1.06, -0.90, -0.58, -0.42, 0.025))
        ctrls.append(make_ctrl_box('c_grf_lpad', 3.16, 3.58, -1.72, -1.40, -0.60, -0.43, 0.03))
        # 2. Left slender horizontal mag release lever in pill slot
        ctrls.append(make_ctrl_box('c_grf_lmlev', 3.84, 5.02, -1.33, -1.17, -0.59, -0.45, 0.06))
        # 3. Right angled bolt release lever (just behind empty mag-button fence!)
        rb_poly = rounded_poly(
            [(3.20, -1.24), (3.56, -1.00), (3.62, -1.04), (3.62, -1.36), (3.20, -1.36)],
            [0.03, 0.03, 0.02, 0.03, 0.03], 4
        )
        rb = prism('c_grf_rblev', rb_poly, 0.43, 0.60)
        bevel(rb, 0.015, 2, 35)
        ctrls.append(rb)

    elif kind == 'anderson':
        pass

    return ctrls


def build_lower(kind):
    reset()
    S = make_silhouette(kind)
    GUARD = make_guard_cut(kind)

    is_billet = kind in ('radian', 'adm')
    is_open_guard = kind in ('lmt', 'anderson')
    W_MW = 0.545 if is_billet else 0.525
    W_GUARD = 0.30 if is_billet else 0.27
    flare_hw = {'radian': 0.625, 'adm': 0.620, 'griffin': 0.595, 'lmt': 0.565, 'anderson': 0.560}[kind]
    flare_h = {'radian': 0.44, 'adm': 0.42, 'griffin': 0.36, 'lmt': 0.24, 'anderson': 0.22}[kind]

    MW_BOT = lambda x: MOUTH(x) + (0.28 if is_billet else 0.18)
    body = piece('body', S, [
        (-0.04, 1.5), (7.3, 1.5), (7.3, -1.66), (0.46, -1.66),
        (0.46, -3.0), (-1.0, -3.0), (-1.0, -1.10), (-0.04, -1.10)
    ], W_BODY)

    mw = piece('mw', S, [
        (3.48, -0.58), (6.40, -0.58), (6.40, -1.15), (7.3, -1.50),
        (7.3, MW_BOT(7.3)), (3.92, MW_BOT(3.92)), (3.92, -1.78), (3.48, -1.64)
    ], W_MW, draft=0.018 if not is_billet else 0.008, yref=-0.58)

    tang = piece('tang', S, [(0.46, -1.66), (1.60, -1.66), (1.60, -3.2), (0.46, -3.2)], W_TANG)
    boolean(tang, bar('tang_b', (0.2, -1.805), (1.9, -2.902), W_TANG, 3, 0.16, 5), 'INTERSECT')

    guard = piece('guard', S, [(1.60, -1.58), (3.92, -1.58), (3.92, -3.5), (1.60, -3.5)], W_GUARD, draft=0.012, yref=-1.58)

    flare = hull('flare', [
        (x, MOUTH(x) + dy, s * hw)
        for x in (3.92, 7.3)
        for dy, hw in ((flare_h, W_MW - 0.02), (0.02, flare_hw), (-0.4, flare_hw))
        for s in (-1, 1)
    ])
    boolean(flare, prism('flare_s', S, -1, 1), 'INTERSECT')

    ring = prism('ring', S, -0.8, 0.8)
    boolean(ring, box('rr', -1.0, -0.02, -1.25, 0.90, -2, 2), 'INTERSECT')
    boolean(ring, box('rtop', -0.56, -0.02, 0.40, 1.0, -0.8, 0.8), 'UNION')
    sec = ([(R_RING * math.cos(a), BY + R_RING * math.sin(a)) for a in [i * math.pi / 32 for i in range(-4, 37)]]
           + [(-0.43, -1.25), (0.43, -1.25)])
    boolean(ring, hull('rc', [(x, yy, zz) for x in (-1.5, 0.5) for zz, yy in sec]), 'INTERSECT')

    web_pts = []
    for a in [i * math.pi / 16 for i in range(0, 17)]:
        web_pts.append((-0.02, BY + R_RING * math.sin(a) * 0.85, R_RING * math.cos(a) * 0.90))
    for zz in (-W_BODY, W_BODY):
        web_pts.extend([(0.48, -0.49, zz), (0.48, -1.15, zz), (-0.02, -1.15, zz)])
    bweb = hull('bweb', web_pts)
    boolean(bweb, prism('bweb_s', S, -1, 1), 'INTERSECT')

    adds = [mw, tang, guard, flare, ring, bweb]

    if kind in ('griffin', 'anderson', 'lmt'):
        band_x0 = 4.34
        band_x1 = 5.02 if kind != 'lmt' else 4.96
        band_h = 0.042 if kind in ('griffin', 'anderson') else 0.030
        band = prism('l_band', [(band_x1, -2.72), (band_x1, -0.64), (band_x0, -0.64), (band_x0, -2.84)],
                     -(W_MW + band_h), -(W_MW - 0.06), draft=0.015, yref=-0.64)
        boolean(band, prism('l_band_s', S, -1, 1), 'INTERSECT')
        adds.append(band)
        if kind in ('griffin', 'anderson'):
            # Subtle round forged boss around left mag-catch slot (proud by ~0.055")
            adds.append(cyl('l_mcboss', (4.70, -1.25, -(W_MW + 0.025)), 'z', 0.27, 0.06, 28))

    if kind == 'anderson':
        for i, (x0, x1) in enumerate(((3.44, 3.66), (3.88, 4.10))):
            side_boss(adds, f'and_bcb_{i}', L, W_BODY, rrect(x0, x1, -1.06, -0.49, 0.04, 4), 0.11)
        for i, sx in enumerate((0.92, 1.76)):
            side_boss(adds, f'and_sst_{i}', L, W_BODY, rrect(sx - 0.12, sx + 0.12, -1.02, -0.92, 0.03, 3), 0.045)

    if kind == 'griffin':
        for i, sx in enumerate((0.94, 1.76)):
            side_boss(adds, f'grf_sst_{i}', L, W_BODY, rrect(sx - 0.12, sx + 0.12, -1.02, -0.92, 0.03, 3), 0.045)
        side_boss(adds, 'grf_rrail', R, W_BODY, rrect(3.08, 3.68, -1.64, -1.52, 0.04, 4), 0.065)

    lower = body
    for p in adds:
        boolean(lower, p, 'UNION')
    clean(lower)

    # --- Standard interface cuts ---
    cuts = []
    cuts += [box('c_fslot', 6.36, 7.3, -1.03, 1, -0.255, 0.255),
             box('c_rslot', 0.18, 0.93, -0.98, 1, -0.228, 0.228)]
    cuts += [box('c_fcg', 0.92, 3.80, -1.62, 1, -0.33, 0.33),
             box('c_trig', 2.55, 3.62, -2.2, -1.4, -0.13, 0.13)]
    cuts += [box('c_mw', 3.97, 6.41, -3.8, -1.0, -0.45, 0.45),
             box('c_mwt', 3.97, 6.41, -1.1, 1, -0.40, 0.40)]
    f0, f1 = 3.97 - 0.07, 6.41 + 0.07
    cuts += [hull('c_mouth',
                  [(x, MOUTH(x) - 0.08, s * 0.545) for x in (f0, f1) for s in (-1, 1)] +
                  [(x, MOUTH(x) + 0.34, s * 0.45) for x in (3.97, 6.41) for s in (-1, 1)] +
                  [(x, MOUTH(x) - 0.30, s * 0.545) for x in (f0, f1) for s in (-1, 1)])]
    cuts += [prism('c_guard', GUARD, -1, 1)]
    if is_open_guard:
        cuts.append(cyl('c_tgp_r', (1.88, -2.98, 0), 'z', 0.055, 1.2, 16))
        cuts.append(cyl('c_tgp_f', (3.78, -2.98, 0), 'z', 0.055, 1.2, 16))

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

    if kind == 'anderson':
        cuts += [box('c_bcs', 3.67, 3.87, -1.05, 1.0, -0.80, -0.30)]
        cuts += [cyl('c_bcpl', (3.77, -1.00, -0.45), 'z', 0.075, 0.5, 16)]
    else:
        cuts += [box('c_bc', 3.48, 3.97, -1.07, 1.0, -0.8, -0.445),
                 box('c_bcs', 3.68, 3.82, -1.07, 1.0, -0.8, -0.30)]
    cuts += [box('c_mwl', 3.40, 3.97, -1.90, -1.07, -1.0, -W_BODY)]
    cuts += [prism('c_mcs', rrect(3.56, 4.98, -1.35, -1.16, 0.085, 5), -0.85, -0.46)]

    pk = lambda x0, x1, y0, y1, z: [(x, y, z) for x, y in rrect(x0, x1, y0, y1, 0.08, 4)]
    if kind == 'griffin':
        cuts += [hull('c_mbp', pk(3.52, 4.06, -1.56, -0.96, W_MW + 0.06) + pk(3.58, 4.00, -1.50, -1.02, W_MW - 0.06))]
        cuts += [prism('c_mb_open', rrect(3.64, 3.94, -1.48, -1.06, 0.14, 6), 0.30, 0.70)]
    else:
        cuts += [hull('c_mbp', pk(3.51, 4.06, -1.60, -0.90, W_MW + 0.05) + pk(3.585, 3.985, -1.50, -1.00, W_MW - 0.05))]
        cuts += [cyl('c_mb', (3.785, -1.25, 0.5), 'z', 0.15, 0.12, 28),
                 cyl('c_mbh', (3.785, -1.25, 0.3), 'z', 0.09, 0.8, 16)]

    for sg in (-1, 1):
        cuts.append(hull(f'c_mtop{sg}', [(x, y, sg * zz) for x in (3.40, 6.42)
                                         for y, zz in ((-0.57, 0.445), (-0.57, 0.72), (-0.82, 0.72))]))
        cuts.append(hull(f'c_mrear{sg}', [(x, y, sg * zz) for y in (-0.55, -1.62)
                                          for x, zz in ((3.465, 0.445), (3.465, 0.72), (3.68, 0.72))]))

    n = (-0.54, -0.84, 0)
    cuts += [cyl('c_gs', (1.0, -2.31, 0), n, 0.11, 0.9, 20),
             cyl('c_ts', (0.62, -2.06, 0), n, 0.05, 0.9, 12)]

    # --- Per-lower distinctive magwell cuts ---
    if kind == 'radian':
        for sg in (L, R):
            side_pocket(cuts, f'rad_ft_{sg}', sg, W_MW, rrect(5.96, 6.42, -1.48, -0.90, 0.06, 4), 0.065)
            side_pocket(cuts, f'rad_fb_{sg}', sg, W_MW, rrect(5.96, 6.42, -2.28, -1.60, 0.06, 4), 0.065)
            side_pocket(cuts, f'rad_mt_{sg}', sg, W_MW, rrect(4.88, 5.82, -1.48, -0.90, 0.07, 4), 0.065)
            side_pocket(cuts, f'rad_mb_{sg}', sg, W_MW, rrect(4.88, 5.82, -2.42, -1.60, 0.07, 4), 0.065)
        side_pocket(cuts, 'rad_lrl', L, W_MW, rrect(4.14, 4.74, -2.56, -1.64, 0.06, 4), 0.065)
        side_pocket(cuts, 'rad_rvc', R, W_MW, rrect(4.42, 4.76, -2.52, -0.92, 0.07, 4), 0.060)
        add_front_serrations(cuts, 6, -2.18, 0.17)

    elif kind == 'adm':
        for sg in (L, R):
            p_up = rounded_poly(
                [(5.04, -0.86), (6.02, -0.86), (6.02, -1.16), (5.04, -1.86)],
                [0.07, 0.07, 0.08, 0.08], 5
            )
            p_lo = rounded_poly(
                [(5.06, -2.06), (6.02, -1.42), (6.02, -2.20), (5.06, -2.40)],
                [0.08, 0.08, 0.07, 0.07], 5
            )
            p_fr = rounded_poly(
                [(6.16, -1.24), (6.46, -1.08), (6.46, -2.14), (6.16, -2.20)],
                [0.06, 0.06, 0.06, 0.06], 4
            )
            side_pocket(cuts, f'adm_up_{sg}', sg, W_MW, p_up, 0.080)
            side_pocket(cuts, f'adm_lo_{sg}', sg, W_MW, p_lo, 0.080)
            side_pocket(cuts, f'adm_fr_{sg}', sg, W_MW, p_fr, 0.065)
        add_front_serrations(cuts, 5, -2.16, 0.19)

    boolean(lower, cuts, 'DIFFERENCE')
    clean(lower)
    for p_ in lower.data.polygons:
        p_.use_smooth = True
    bevel(lower, 0.024 if is_billet else 0.030, 2, 32, harden=True)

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

    # Rich matte anodized charcoal-black matching the real product photos while keeping edges crisp at 400px
    mat_rec = material('anoRec', (0.030, 0.032, 0.036), 0.38, 0.43, 0.18)
    mat_ctrl = material('anoCtrl', (0.016, 0.018, 0.021), 0.58, 0.35, 0.15)

    lower.data.materials.append(mat_rec)
    thr.data.materials.append(mat_rec)

    ctrls = build_controls(kind, W_MW)
    for c in ctrls:
        clean(c)
        finish_normals(c)
        c.data.materials.append(mat_ctrl)

    all_objs = [lower, thr] + ctrls
    out = os.path.join(out_dir, f'lower_{kind}_rough.glb')
    export_glb(out, all_objs)
    total_tris = sum(tris(o) for o in all_objs)
    print(f'WROTE {out} TRIS={total_tris} OBJS={len(all_objs)}')


for k in names:
    build_lower(k)
