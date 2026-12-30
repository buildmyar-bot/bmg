"""Anderson AM-15 stripped forged lower — Stage 1 continuous-skin sculpted rebuild (v4).
Architecture:
  1. High-resolution isotropic rounded-rectangle loft (n_side=96, Nv=96 -> ~0.03" grid)
     for the entire outer magwell skin: true circular corners (r=0.125" front, r=0.10" rear),
     slightly convex drafted sides, gently concave front face, and a continuous 360-deg
     rounded bottom flare bead following MOUTH(x).
  2. Smooth C2 depth-map reliefs directly on the lofted skin with true cylindrical/pillowy profiles:
     - Right (+z): broad lower wall (+0.530..+0.540), full rounded cylindrical horizontal top ridge
       (y=-0.50..-0.86, crest +0.078 -> +0.608), round-crested vertical strip dropping in front of
       mag button (x~4.18, +0.076 -> +0.606), rounded mag-button fence (+0.090 -> +0.620).
     - Left (-z): drafted wall (-0.535..-0.545), crisp-forged raised vertical band (+0.046 -> -0.581),
       distinct round forged mag-catch boss (+0.036 above band -> -0.617), curved rear contour
       around mag-catch slot (-0.553), proud pillowy bolt-catch bosses (+0.095 -> -0.630).
  3. Clean pivot lugs with concave front undercut, short rounded forked trigger-guard ears with
     seamless magwell transition, and spike-free flat-top lofted buffer-tower blend.
  4. Crisp CNC-machined cuts applied AFTER the forged skin is united.

Run:
  /workspace/bmg-scratch/rblender -b --python-exit-code 1 --python blender/anderson_lower_v47.py -- <out_dir>
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmg
from bmg import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out_dir = args[0] if args else 'blender/mockups_v47'
os.makedirs(out_dir, exist_ok=True)

# --- Fixed mil-spec interface constants (identical to m4e1_lower.py) ---
W_BODY = 0.440
W_TANG = 0.440
W_GUARD = 0.265
BY = 0.15
R_RING = 0.660
L, R = -1, 1
MOUTH = lambda x: -2.55 + (x - 6.47) * (0.44 / 2.5)


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def smootherstep(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def smax(a, b, k=0.012):
    """Smooth maximum for blending forged relief heights without creases."""
    h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return a * (1.0 - h) + b * h + k * h * (1.0 - h)


def sd_rrect(x, y, x0, x1, y0, y1, r):
    """2D signed distance to rounded rectangle (negative inside)."""
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    hx = 0.5 * (x1 - x0) - r
    hy = 0.5 * (y1 - y0) - r
    qx = abs(x - cx) - hx
    qy = abs(y - cy) - hy
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def sd_capsule(x, y, ax, ay, bx, by, r):
    """2D signed distance to capsule segment (negative inside)."""
    pax, pay = x - ax, y - ay
    bax, bay = bx - ax, by - ay
    h = clamp((pax * bax + pay * bay) / max(1e-9, bax * bax + bay * bay), 0.0, 1.0)
    return math.hypot(pax - bax * h, pay - bay * h) - r


def arc_pts(cx, cy, r, a0_deg, a1_deg, n=12):
    return [(cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
             cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)))
            for i in range(n + 1)]


def piece(name, S, region, hw):
    s = prism(name, S, -hw, hw)
    r = prism(name + '_r', region, -2, 2)
    boolean(s, r, 'INTERSECT')
    return s


def sample_rounded_rect_loop(x0, x1, z_half, rf, rr, n_side=96, n_end=24, n_corner=14):
    """Exact rounded-rectangle loop in (x, z) with circular corners (rf front, rr rear)."""
    rf = min(rf, 0.45 * (x1 - x0), 0.85 * z_half)
    rr = min(rr, 0.45 * (x1 - x0), 0.85 * z_half)
    pts = []

    def add_seg(ax, az, bx, bz, n):
        for k in range(n):
            t = k / float(n)
            pts.append((ax + (bx - ax) * t, az + (bz - az) * t))

    def add_arc(cx, cz, r, a0, a1, n):
        for k in range(n):
            a = a0 + (a1 - a0) * (k / float(n))
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))

    add_seg(x0 + rr, z_half, x1 - rf, z_half, n_side)
    add_arc(x1 - rf, z_half - rf, rf, 0.5 * math.pi, 0.0, n_corner)
    add_seg(x1, z_half - rf, x1, -z_half + rf, n_end)
    add_arc(x1 - rf, -z_half + rf, rf, 0.0, -0.5 * math.pi, n_corner)
    add_seg(x1 - rf, -z_half, x0 + rr, -z_half, n_side)
    add_arc(x0 + rr, -z_half + rr, rr, -0.5 * math.pi, -math.pi, n_corner)
    add_seg(x0, -z_half + rr, x0, z_half - rr, n_end)
    add_arc(x0 + rr, z_half - rr, rr, math.pi, 0.5 * math.pi, n_corner)
    return pts


def make_body_silhouette():
    """Receiver body + spike-free flat-top buffer tower + grip tang + trigger guard ear silhouette."""
    # Clean flat top on buffer tower from x=-0.56 to x=-0.09 at y=0.805, then rounded front drop
    tower_top = [
        (-0.56, 0.72), (-0.52, 0.78), (-0.46, 0.805),
        (-0.10, 0.805), (-0.05, 0.785), (-0.02, 0.73),
    ]
    blend_ctrl = [(-0.02, 0.73), (-0.01, 0.46), (0.03, 0.14), (0.10, -0.08),
                  (0.21, -0.26), (0.35, -0.39), (0.52, -0.48), (0.62, -0.49)]
    blend = []
    for i in range(len(blend_ctrl) - 1):
        x0, y0 = blend_ctrl[i]
        x1, y1 = blend_ctrl[i + 1]
        for k in range(4):
            t = k / 4.0
            blend.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    top_front = tower_top + blend + [
        (6.72, -0.49),
        (6.85, -0.52), (6.94, -0.61), (6.97, -0.72),
        (6.94, -0.84), (6.86, -0.92), (6.72, -0.98),
    ]
    mw_front = [
        (6.58, -1.08), (6.49, -1.28), (6.48, -2.34),
        (6.56, -2.47), (6.54, -2.54), (6.44, -2.57),
    ]
    bot = [
        (3.98, -2.86), (3.94, -2.94), (3.85, -2.99), (3.73, -2.99),
        (3.64, -2.94), (3.58, -2.85), (3.55, -2.74),
        (2.20, -2.74),
        (2.15, -2.87), (2.08, -2.95), (1.98, -2.99), (1.84, -2.99),
        (1.74, -2.95), (1.70, -2.86), (1.70, -2.66),
    ]
    rear = [
        (1.53, -2.66), (1.12, -2.42), (0.58, -2.10),
        (0.46, -1.97), (0.46, -1.72),
        (0.28, -1.71), (0.16, -1.62), (0.06, -1.48),
        (-0.04, -1.30), (-0.16, -1.19), (-0.30, -1.15),
        (-0.54, -1.14), (-0.56, -0.50), (-0.56, 0.45),
    ]
    return top_front + mw_front + bot + rear


def make_guard_cut():
    """Flat-topped trigger opening with short curved ears, traced from anderson_pa_02."""
    ul = arc_pts(2.34, -2.00, 0.28, 180, 90, 14)
    ur = arc_pts(3.36, -2.00, 0.28, 90, 0, 14)
    rear_curve = [
        (2.26, -3.35), (2.26, -2.86), (2.22, -2.74), (2.15, -2.62),
        (2.09, -2.46), (2.06, -2.24),
    ]
    front_curve = [
        (3.64, -2.24), (3.61, -2.46), (3.55, -2.62),
        (3.50, -2.74), (3.48, -2.86), (3.48, -3.35),
    ]
    return rear_curve + ul + ur + front_curve


def right_depth_offset(x, y):
    """Smooth forged relief height (in inches) added on top of the right magwell wall (+0.530..+0.540).
    True rounded cylindrical/pillowy profiles matching anderson_pa_01, anderson_pa_03 & and_cu_r34:
      - Full rounded cylindrical horizontal top ridge (y ~ -0.50..-0.86, crest at y=-0.67, +0.078")
      - Round-crested vertical strip dropping in front of mag button (x ~ 4.19, +0.076", tapers to y=-2.26)
      - Raised rounded mag-button fence (x ~ 3.44..4.18, y ~ -0.50..-1.62, +0.090")
      - Broad lower magwell wall sits lower than all of these (offset = 0)
    """
    # 1. Rounded cylindrical horizontal top ridge:
    #    Centered at y = -0.66, full half-round profile peaking at y = -0.66,
    #    curving smoothly down onto the broad wall by y = -0.87 so it catches a bright top
    #    highlight and a crisp dark underside shadow just like anderson_pa_01!
    x_hr_mask = smootherstep(3.44, 3.58, x) * smootherstep(6.78, 6.56, x)
    # Base plateau up to top deck + rounded cylindrical belly peaking at y=-0.66
    d_hr = sd_rrect(x, y, 3.48, 6.72, -0.83, -0.38, 0.045)
    h_hr_base = 0.062 * smootherstep(0.048, -0.016, d_hr)
    # Pronounced cylindrical crown along y = -0.66 (radius ~0.13")
    dy_hr = (y + 0.66) / 0.145
    h_hr_cyl = 0.028 * math.exp(-(dy_hr * dy_hr) * 1.4) * x_hr_mask
    h_hr = h_hr_base + h_hr_cyl

    # 2. Round-crested vertical strip dropping in front of the mag-button fence (x ~ 4.18)
    d_vs = sd_capsule(x, y, 4.18, -0.67, 4.16, -1.96, 0.092)
    taper_y = smootherstep(-2.30, -1.62, y)
    h_vs_base = 0.064 * smootherstep(0.048, -0.016, d_vs) * (0.22 + 0.78 * taper_y)
    dx_vs = (x - 4.17) / 0.105
    y_vs_mask = smootherstep(-2.26, -1.65, y) * smootherstep(-0.48, -0.62, y)
    h_vs_cyl = 0.022 * math.exp(-(dx_vs * dx_vs) * 1.5) * y_vs_mask
    h_vs = h_vs_base + h_vs_cyl

    # 3. Raised rounded mag-button fence (x ~ 3.44..4.18, y ~ -0.48..-1.61)
    d_fn = sd_rrect(x, y, 3.44, 4.18, -1.60, -0.42, 0.115)
    h_fn = 0.090 * smootherstep(0.046, -0.016, d_fn)
    bar_bot = 0.015 * math.exp(-((y + 1.54) / 0.058) ** 2) * smootherstep(0.036, -0.014, d_fn)
    bar_top = 0.012 * math.exp(-((y + 0.65) / 0.075) ** 2) * smootherstep(0.036, -0.014, d_fn)
    h_fn += bar_bot + bar_top

    h = smax(h_hr, h_vs, 0.012)
    h = smax(h, h_fn, 0.013)
    return h


def left_depth_offset(x, y, d_bot):
    """Smooth forged relief height (in inches) added on top of the left magwell wall (-0.535..-0.545).
    Per anderson_pa_00, anderson_pa_02, and_cu_lside, and_cu_l34:
      - Crisp-forged raised vertical band (x ~ 4.36..4.98), +0.046" -> -0.581"
      - Distinct round forged mag-catch boss centered at (4.66, -1.25), r ~ 0.285", +0.036" -> -0.617"
      - Curved rear contour around mag-catch slot (x ~ 3.42..4.40), +0.018" -> -0.553"
      - Proud pillowy forged bolt-catch boss block (x ~ 3.42..4.09, y ~ -0.88..-0.48), +0.095" -> -0.630"
    """
    # 1. Soft raised vertical band with crisp ~0.036" filleted vertical edges
    d_band = sd_rrect(x, y, 4.36, 4.98, MOUTH(x) + 0.08, -0.38, 0.028)
    fade_bot = smootherstep(0.05, 0.17, d_bot)
    h_band = 0.046 * smootherstep(0.032, -0.014, d_band) * fade_bot

    # 2. Distinct round forged mag-catch boss (clear circular highlight & rim shadow)
    r_mc = math.hypot(x - 4.66, y + 1.25)
    h_boss = 0.036 * smootherstep(0.302, 0.242, r_mc)

    # 3. Curved rear forged contour around rear of mag-catch slot
    d_rear = sd_rrect(x, y, 3.42, 4.42, -1.55, -0.38, 0.18)
    h_rear = 0.018 * smootherstep(0.044, -0.016, d_rear)

    # 4. Proud pillowy forged bolt-catch boss block (slot milled straight through middle)
    d_bc = sd_rrect(x, y, 3.42, 4.09, -0.88, -0.46, 0.068)
    h_bc = 0.095 * smootherstep(0.038, -0.016, d_bc)

    h = smax(h_band, h_rear, 0.007)
    h = h + h_boss
    h = smax(h, h_bc, 0.009)
    return h


def build_lofted_magwell():
    """High-resolution continuous lofted outer magwell skin."""
    Nv = 96
    n_side = 96
    n_end = 24
    n_cor = 14
    Nu = len(sample_rounded_rect_loop(3.9, 6.5, 0.535, 0.125, 0.10, n_side, n_end, n_cor))

    bm = bmesh.new()
    rings = []
    y_top = -0.44  # milled flat at -0.49 later

    for j in range(Nv):
        v = j / float(Nv - 1)
        y_est = y_top * (1.0 - v) + (MOUTH(5.20) - 0.06) * v

        # Gentle, crease-free rear boundary transition (from 3.32 upper to 3.90 lower over y=-2.22..-1.60)
        rear_upper = smootherstep(-2.22, -1.60, y_est)
        x_rear = 3.90 * (1.0 - rear_upper) + 3.32 * rear_upper

        # Smooth front boundary curving into pivot-lug roots
        ug = smootherstep(-1.26, -0.94, y_est)
        x_front = 6.49 + 0.13 * (ug ** 1.4)

        hw_base = 0.533 + 0.010 * v

        loop = sample_rounded_rect_loop(x_rear, x_front, hw_base, 0.125, 0.10, n_side, n_end, n_cor)

        ring_verts = []
        for x0, z0 in loop:
            x = x0
            y_bot = MOUTH(x) - 0.06
            y = y_top * (1.0 - v) + y_bot * v
            d_bot = y - MOUTH(x)

            nx = clamp(2.0 * (x - 0.5 * (x_front + x_rear)) / max(1e-6, x_front - x_rear), -1.0, 1.0)
            nz = clamp(z0 / max(1e-6, hw_base), -1.0, 1.0)

            belly = 0.003 * (1.0 - nx * nx) * math.sin(math.pi * clamp(v, 0.0, 1.0))

            # Concave forged front face scoop
            if x > x_front - 0.16:
                front_w = smootherstep(x_front - 0.16, x_front - 0.01, x)
                z_w = math.cos(0.5 * math.pi * clamp(abs(z0) / (hw_base - 0.10), 0.0, 1.0)) ** 2
                y_w = smootherstep(-1.00, -1.30, y) * smootherstep(0.14, 0.34, d_bot)
                x -= 0.028 * front_w * z_w * y_w

            # Continuous 360-deg rounded bottom forged flare bead
            flare_up = smootherstep(0.19, 0.048, d_bot)
            flare_tuck = 1.0 - 0.30 * smootherstep(0.044, -0.02, d_bot)
            flare = flare_up * flare_tuck

            rear_flare_mask = smootherstep(x_rear + 0.02, x_rear + 0.18, x)
            flare *= rear_flare_mask

            hw_local = abs(z0)
            z_sign = 1.0 if z0 >= 0 else -1.0

            if z_sign > 0:
                hw_local -= 0.003 * smootherstep(0.50, 0.90, abs(nz))

            z_flare = 0.056 * flare * smootherstep(0.15, 0.85, abs(nz))
            if x > x_front - 0.25:
                x += 0.078 * flare * smootherstep(x_front - 0.25, x_front - 0.02, x)

            # Rear feather into W_BODY (0.440) behind x = 3.42
            if y > -1.72:
                body_feather = smootherstep(3.32, 3.44, x)
                if abs(nz) > 0.5:
                    hw_local = W_BODY + (hw_local - W_BODY) * body_feather

            side_mask = smootherstep(0.50, 0.88, abs(nz))
            if z_sign > 0:
                dz = right_depth_offset(x, y) * side_mask
            else:
                dz = left_depth_offset(x, y, d_bot) * side_mask

            dz *= smootherstep(0.03, 0.14, d_bot)

            z = z_sign * (hw_local + belly * side_mask + z_flare + dz)
            ring_verts.append(bm.verts.new(V(x, y, z)))
        rings.append(ring_verts)

    for j in range(Nv - 1):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(Nu):
            ni = (i + 1) % Nu
            bm.faces.new([r0[i], r0[ni], r1[ni], r1[i]])

    top_ctr = bm.verts.new(V(5.0, y_top, 0.0))
    bot_ctr = bm.verts.new(V(5.1, MOUTH(5.1) - 0.06, 0.0))
    for i in range(Nu):
        ni = (i + 1) % Nu
        bm.faces.new([rings[0][ni], rings[0][i], top_ctr])
        bm.faces.new([rings[-1][i], rings[-1][ni], bot_ctr])

    # Targeted 3-pass smooth ONLY on the curved rear-lower transition shoulder to remove any shear pinch
    # Note: Blender coords have x=co.x, y=co.z, z=-co.y
    shoulder_verts = [v for v in bm.verts if v.co.x < 4.28 and -2.18 < v.co.z < -1.50]
    if shoulder_verts:
        for _ in range(3):
            bmesh.ops.smooth_vert(bm, verts=shoulder_verts, factor=0.45, use_axis_x=True, use_axis_y=True, use_axis_z=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bmg._obj('mw_loft', bm)


def build_pivot_lugs():
    """Rounded forged pivot-pin lugs with smooth concave undercut into magwell front."""
    undercut = [(6.64, -0.98), (6.56, -1.05), (6.51, -1.14), (6.48, -1.24)]
    lug_poly = (
        [(6.25, -0.44), (6.72, -0.44)]
        + arc_pts(6.73, -0.72, 0.242, 90, -85, 22)
        + undercut
        + [(6.25, -1.24)]
    )
    lugs = prism('pivot_lugs', lug_poly, -0.534, 0.534)
    bevel(lugs, 0.036, 3, 28)
    return lugs


def build_buffer_tower(S):
    """Round forged buffer-tube ring (spike-free flat top at y=0.805) + smooth lofted blend."""
    sec = ([(R_RING * math.cos(a), min(0.805, BY + R_RING * math.sin(a)))
            for a in [i * math.pi / 72 for i in range(-12, 85)]]
           + [(-W_BODY, -1.18), (W_BODY, -1.18)])
    ring = hull('ring', [(x, yy, zz) for x in (-0.56, -0.04) for zz, yy in sec])
    boolean(ring, prism('ring_s', S, -1.0, 1.0), 'INTERSECT')

    bm = bmesh.new()
    stations = [
        (-0.08, 0.68, 0.94, -1.14),
        (0.02,  0.44, 0.84, -1.15),
        (0.14,  0.14, 0.76, -1.18),
        (0.28, -0.16, 0.71, -1.22),
        (0.44, -0.39, 0.67, -1.26),
        (0.58, -0.49, 0.665, -1.30),
    ]
    n_arc = 28
    s_rings = []
    for x, y_peak, zs, yb in stations:
        rv = []
        for k in range(n_arc + 1):
            a = math.pi * k / n_arc
            zz = R_RING * zs * math.cos(a)
            yy = (y_peak - 0.14) + 0.14 * math.sin(a)
            rv.append(bm.verts.new(V(x, yy, zz)))
        rv.append(bm.verts.new(V(x, yb, -W_BODY)))
        rv.append(bm.verts.new(V(x, yb, W_BODY)))
        s_rings.append(rv)

    n_pts = len(s_rings[0])
    for j in range(len(s_rings) - 1):
        a, b = s_rings[j], s_rings[j + 1]
        for i in range(n_pts):
            ni = (i + 1) % n_pts
            bm.faces.new([a[i], a[ni], b[ni], b[i]])
    bm.faces.new(list(reversed(s_rings[0])))
    bm.faces.new(s_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bweb = bmg._obj('bweb', bm)
    boolean(bweb, prism('bweb_s', S, -1, 1), 'INTERSECT')
    return ring, bweb


def build_anderson():
    reset()
    S = make_body_silhouette()
    GUARD = make_guard_cut()

    body = piece('body', S, [
        (-0.06, 1.5), (4.35, 1.5), (4.35, -1.78), (0.46, -1.78),
        (0.46, -3.0), (-1.0, -3.0), (-1.0, -1.10), (-0.06, -1.10)
    ], W_BODY)

    tang = piece('tang', S, [(0.46, -1.66), (1.62, -1.66), (1.62, -3.2), (0.46, -3.2)], W_TANG)
    boolean(tang, bar('tang_b', (0.2, -1.805), (1.9, -2.902), W_TANG, 3, 0.16, 5), 'INTERSECT')
    guard = piece('guard', S, [(1.60, -1.58), (4.16, -1.58), (4.16, -3.4), (1.60, -3.4)], W_GUARD)

    mw = build_lofted_magwell()
    lugs = build_pivot_lugs()
    ring, bweb = build_buffer_tower(S)

    adds = [tang, guard, mw, lugs, ring, bweb]
    for i, sx in enumerate((0.92, 1.76)):
        ob = prism(f'and_sst_{i}', rrect(sx - 0.12, sx + 0.12, -1.02, -0.92, 0.045, 6), -0.490, -0.40)
        bevel(ob, 0.028, 3, 25)
        adds.append(ob)

    lower = body
    for p in adds:
        boolean(lower, p, 'UNION')
    clean(lower)

    # --- Crisp CNC-Machined Cuts ---
    cuts = []

    cuts.append(box('c_topdeck', 0.56, 7.20, -0.49, 0.60, -1.2, 1.2))
    mouth_trim_poly = [
        (3.92, MOUTH(3.92)), (6.80, MOUTH(6.80)),
        (6.80, -3.80), (3.92, -3.80)
    ]
    cuts.append(prism('c_mouth_trim', mouth_trim_poly, -1.2, 1.2))

    cuts += [
        box('c_fslot', 6.36, 7.30, -1.03, 1.0, -0.255, 0.255),
        box('c_rslot', 0.18, 0.93, -0.98, 1.0, -0.228, 0.228),
    ]

    cuts += [
        box('c_fcg', 0.92, 3.80, -1.62, 1.0, -0.33, 0.33),
        box('c_trig', 2.55, 3.62, -2.20, -1.40, -0.13, 0.13),
    ]

    cuts += [
        box('c_mw', 3.97, 6.41, -3.80, -1.00, -0.450, 0.450),
        box('c_mwt', 3.97, 6.41, -1.10, 1.00, -0.400, 0.400),
    ]
    f0, f1 = 3.97 - 0.055, 6.41 + 0.055
    cuts.append(hull('c_mouth',
                     [(x, MOUTH(x) - 0.04, s * 0.520) for x in (f0, f1) for s in (-1, 1)] +
                     [(x, MOUTH(x) + 0.24, s * 0.450) for x in (3.97, 6.41) for s in (-1, 1)] +
                     [(x, MOUTH(x) - 0.30, s * 0.520) for x in (f0, f1) for s in (-1, 1)]))

    cuts.append(prism('c_guard', GUARD, -1.0, 1.0))
    cuts += [
        box('c_earslot_r', 1.66, 2.24, -3.30, -2.48, -0.135, 0.135),
        box('c_earslot_f', 3.52, 4.02, -3.30, -2.54, -0.135, 0.135),
        cyl('c_tgp_r', (1.99, -2.82, 0), 'z', 0.055, 1.2, 16),
        cyl('c_tgp_f', (3.76, -2.82, 0), 'z', 0.055, 1.2, 16),
    ]

    cuts += [
        cyl('c_bore', (0.2, BY, 0), 'x', 0.594, 1.6, 48),
        hull('c_chamf', [(-0.70, BY, 0)] +
             [(-0.60, BY + 0.645 * math.cos(a), 0.645 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]] +
             [(-0.47, BY + 0.57 * math.cos(a), 0.57 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]]),
    ]

    for i, (x, y, r) in enumerate([
        (6.75, -0.72, 0.126), (0.555, -0.72, 0.126),
        (3.25, -1.08, 0.08), (2.41, -1.40, 0.08),
        (1.35, -1.18, 0.19), (3.74, -1.28, 0.085),
    ]):
        cuts.append(cyl(f'c_pin{i}', (x, y, 0), 'z', r, 2.0, 24 if r > 0.1 else 16))

    cuts += [
        prism('c_bcs', rrect(3.67, 3.85, -1.05, 0.20, 0.088, 8), -0.82, -0.32),
        cyl('c_bcpl', (3.76, -0.98, -0.45), 'z', 0.072, 0.5, 16),
        cyl('c_bcpin', (3.76, -0.72, -0.50), 'x', 0.048, 0.90, 14),
        prism('c_mcs', rrect(3.56, 4.98, -1.35, -1.15, 0.095, 8), -0.85, -0.455),
    ]

    cuts += [
        prism('c_mbp', rrect(3.61, 3.95, -1.48, -0.96, 0.110, 8), 0.495, 0.82),
        prism('c_mb_open', rrect(3.68, 3.89, -1.41, -1.04, 0.100, 8), 0.30, 0.82),
    ]

    n = (-0.54, -0.84, 0)
    cuts += [
        cyl('c_gs', (1.0, -2.31, 0), n, 0.11, 0.9, 20),
        cyl('c_ts', (0.62, -2.06, 0), n, 0.05, 0.9, 12),
    ]

    boolean(lower, cuts, 'DIFFERENCE')
    clean(lower)

    for p_ in lower.data.polygons:
        p_.use_smooth = True

    bevel(lower, 0.008, 2, 48, harden=True)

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

    # Realistic Type III hardcoat matte black anodizing with crisp studio specular
    mat_rec = material('anoRec', (0.028, 0.030, 0.034), 0.42, 0.33, 0.18)
    lower.data.materials.append(mat_rec)
    thr.data.materials.append(mat_rec)

    all_objs = [lower, thr]
    out = os.path.join(out_dir, 'lower_anderson_rough.glb')
    export_glb(out, all_objs)
    print(f'WROTE {out} TRIS={sum(tris(o) for o in all_objs)} OBJS={len(all_objs)}')


if __name__ == '__main__':
    build_anderson()
