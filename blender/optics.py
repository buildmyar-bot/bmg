"""v14 optics in Blender, real inch frame. Origin = rail top under the optic/mount centre, +x muzzle, +y up, +z right.
Variants (blender -b --python blender/optics.py -- out.glb <variant>):
  se16 se18 venom pst razor  (v30: built by blender/lpvo_mock.py + lpvo_def.py; the lpvo() below is the old v14 builder, kept for reference.) LPVO bodies from Vortex's published L1-L6 / H1-H2 dimension tables (axis at y=0; the app lifts
                              them to spec.height). One shared lpvo() builder: Strike Eagle 1-6 / 1-8 share every part, only lengths differ.
  spitfire                    Spitfire HD Gen II 3x prism (3.0" long) with its riser, axis at y=1.6.
  hs510c                      Holosun HS510C (3.3 x 1.68 body, 1.41" dot height) side outline from the maker's side photo; HE510C-GR reuses it.
  aimpro                      Aimpoint PRO body (115 mm long w/o covers, 55 mm tall) + closed flip covers; axis at y=0, mount-ring zone centred on x=0.
  lrp / fast                  Aimpoint LRP mount (39 mm axis) / Unity FAST PRO mount (2.26", 1.4" long, 2 cross bolts, built-in rear aperture).
Materials are named after app finishes. No logos or text."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1]
if VAR in ('se16', 'se18', 'venom', 'pst', 'razor'):      # v30: LPVOs are built by lpvo_mock.py (detailed castings, knurls, dial marks); same frame and variants
    sys.argv = sys.argv[:sys.argv.index('--') + 1] + [VAR, out, 'export']
    exec(compile(open(__file__.rsplit('/', 1)[0] + '/lpvo_mock.py').read(), 'lpvo_mock.py', 'exec'))
reset()
MATS = {}
def M(ob, name):
    rgb = {'anoBlack': (0.05, 0.05, 0.055), 'anoBlack2': (0.09, 0.09, 0.095), 'knurlBlack': (0.06, 0.06, 0.065), 'serrBlack': (0.06, 0.06, 0.065),
           'rubber': (0.04, 0.04, 0.04), 'glass': (0.2, 0.3, 0.3), 'lensCoat': (0.1, 0.35, 0.25), 'amberLens': (0.8, 0.4, 0.1), 'ember': (0.55, 0.13, 0.03),
           'solar': (0.05, 0.07, 0.12), 'steel': (0.3, 0.3, 0.3), 'hole': (0.01, 0.01, 0.01), 'fde': (0.45, 0.4, 0.3), 'smoke': (0.04, 0.04, 0.045)}[name]
    if name not in MATS: MATS[name] = material(name, rgb, 0.4, 0.5)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=2, ang=35):
    clean(ob)
    if bev: bevel(ob, bev, segs, ang)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
def lathe(name, prof, segs=48, y=0.0):
    ob = lathe_x(name, prof, segs)
    if y: ob.location = V(0, y, 0); apply_loc(ob)
    return ob
def apply_loc(ob):
    me = ob.data; t = ob.location.copy()
    for v in me.vertices: v.co += t
    ob.location = (0, 0, 0)
def knob(name, c, axis, r, h, mat, chamfer=0.04, segs=32):
    """Short capped cylinder (turret cap / dial) standing out of c along +axis direction (axis = unit tuple)."""
    cx, cy, cz = c; ax = axis
    ob = cyl(name, (cx + ax[0] * h / 2, cy + ax[1] * h / 2, cz + ax[2] * h / 2), ax, r, h, segs)
    return P(ob, mat, chamfer, 2, 30)

# ======================= LPVO (shared builder) =======================
LP = {  # L1 overall, L2 front tube, L3 rear tube, L4 mounting length, L6 eyepiece, H1 objective dia, H2 eyepiece dia, tube mm, turret top above axis
  'se16':  dict(L1=10.5, L2=2.9, L3=2.1, L4=6.6, L6=3.9, H1=1.2, H2=1.7, tube=30, tt=1.02),
  'se18':  dict(L1=10.0, L2=2.9, L3=1.9, L4=6.4, L6=3.5, H1=1.2, H2=1.7, tube=30, tt=1.02),
  'venom': dict(L1=10.3, L2=2.8, L3=2.3, L4=6.7, L6=3.5, H1=1.2, H2=1.8, tube=30, tt=1.0),
  'pst':   dict(L1=10.83, L2=3.0, L3=2.19, L4=6.85, L6=3.44, H1=1.29, H2=1.81, tube=30, tt=1.08),
  'razor': dict(L1=10.1, L2=2.0, L3=2.5, L4=6.3, L6=3.4, H1=1.3, H2=1.8, tube=34, tt=1.12),
}
def lpvo(d):
    L1, rT, rO, rE = d['L1'], d['tube'] / 25.4 / 2, d['H1'] / 2, d['H2'] / 2
    xf = L1 / 2; Lb = max(0.3, L1 - d['L4'] - d['L6'])            # objective bell / end ring length
    xb = xf - Lb; xtf = xb - d['L2']; Wt = d['L4'] - d['L2'] - d['L3']; xtr = xtf - Wt; xe = xtr - d['L3']; xr = -L1 / 2
    xc = (xtf + xtr) / 2
    rOb = max(rO, rT + 0.03)
    # main tube: objective end ring -> tube -> eyepiece flare -> ocular housing -> diopter lip
    Le = xe - xr; xm0 = xe - 0.42; xm1 = xm0 - 0.62              # flare, magnification ring
    prof = [(xf - 0.16, 0), (xf - 0.16, rOb - 0.1), (xf, rOb - 0.1), (xf, rOb - 0.06), (xf - 0.05, rOb), (xb + 0.06, rOb), (xb, rT + 0.005), (xe, rT + 0.005),
            (xm0, rE - 0.06), (xm1, rE - 0.06), (xm1 - 0.08, rE - 0.03), (xr + 0.55, rE - 0.03), (xr + 0.5, rE - 0.05), (xr + 0.08, rE - 0.05),
            (xr, rE - 0.1), (xr, rE - 0.15), (xr + 0.14, rE - 0.15), (xr + 0.14, 0)]
    P(lathe('body', prof, 64), 'anoBlack')
    # magnification ring (serrated), diopter ring (knurled), throw lever
    P(lathe('magring', [(xm0 - 0.02, rE - 0.07), (xm0 - 0.02, rE - 0.01), (xm0 - 0.08, rE), (xm1 + 0.06, rE), (xm1, rE - 0.03), (xm1, rE - 0.07)], 48), 'serrBlack')
    P(lathe('diopter', [(xr + 0.48, rE - 0.06), (xr + 0.48, rE), (xr + 0.06, rE), (xr + 0.06, rE - 0.06)], 48), 'knurlBlack')
    lv = hull('lever', [(x, y, z) for x in (xm0 - 0.36, xm0 - 0.2) for y in (rE - 0.05, rE + 0.32) for z in (-0.05, 0.05)])
    P(lv, 'anoBlack2', 0.02, 1)
    # turret housing: saddle collar + three turret bosses (elevation top, windage right, illumination left)
    P(lathe('collar', [(xtf, rT - 0.01), (xtf, rT + 0.08), (xtf - 0.08, rT + 0.16), (xtr + 0.08, rT + 0.16), (xtr, rT + 0.08), (xtr, rT - 0.01)], 64), 'anoBlack')
    rb = min(0.56, Wt / 2 - 0.02)
    for ax in [(0, 1, 0), (0, 0, 1), (0, 0, -1)]:
        b = cyl('boss', (xc, ax[1] * (rT + 0.18) / 2 + ax[1] * 0.06, ax[2] * (rT + 0.18) / 2 + ax[2] * 0.06), ax, rb, rT + 0.3, 40)
        P(b, 'anoBlack', 0.03, 2)
    tt = d['tt'] + 0.08; capR = rb - 0.02
    for ax, mat in [((0, 1, 0), 'knurlBlack'), ((0, 0, 1), 'knurlBlack'), ((0, 0, -1), 'serrBlack')]:
        top = tt if mat != 'serrBlack' else tt - 0.06
        h0 = rT + 0.36
        knob('cap', (xc, ax[1] * h0, ax[2] * h0), ax, capR, top - h0, mat, 0.04, 40)
    # lenses
    P(cyl('obj', (xf - 0.15, 0, 0), 'x', rOb - 0.1, 0.02, 40), 'lensCoat')
    P(cyl('ocu', (xr + 0.13, 0, 0), 'x', rE - 0.15, 0.02, 40), 'glass')

# ======================= Spitfire HD Gen II 3x (v15: faceted shell, integrated arched mount) =======================
# Calibrated on the maker's front photo (width 2.0" incl. the right side cap = 296 px/in): body +-0.885 wide, top 1.30 above the lens axis
# (turret to 1.44), body bottom chamfered in to a +-0.48 neck, arched two-leg mount with a clamp block; optic centre 40 mm (1.575") above the
# rail (Vortex manual, lower-1/3 mount). Length 3.0" (objective ring face to ocular ring face). Buttons on the left, battery cap + windage
# dial on the right, elevation on top at the rear. No logos or text.
def spitfire():
    # v18: rebuilt from a TRACED true side view (Vortex manual M-00289 'Power/Illumination Buttons' image, left side; blender/spitfire_side.json,
    # 910 px = the published 3.0" length => 303 px/in, axis at the ring centres = 40 mm over the base, per the manual's mount height).
    # Side view: body is a tube 1.32" tall (top +0.70 / bottom -0.62 about the axis), 2.25x as long as tall; riser 0.96" tall with an open window.
    # Section: lightly flattened round tube (superellipse, 1.32 wide x 1.32 tall). Buttons left, battery cap (big knurled disc) right (manual).
    import json, os, math as _mm
    h = 1.575
    T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spitfire_side.json')))
    outer = [tuple(p) for p in T['outer']]
    if sum(outer[i][0] * outer[(i + 1) % len(outer)][1] - outer[(i + 1) % len(outer)][0] * outer[i][1] for i in range(len(outer))) < 0: outer = outer[::-1]
    yb = h - 0.62                                                   # body bottom
    n = 2.5
    sec = [(0.66 * _mm.copysign(abs(_mm.cos(t)) ** (2 / n), _mm.cos(t)), h + 0.04 + 0.66 * _mm.copysign(abs(_mm.sin(t)) ** (2 / n), _mm.sin(t)))
           for t in [k * 2 * _mm.pi / 64 for k in range(64)]]
    body = xprism('body', sec, -1.24, 1.3)
    boolean(body, prism('sideclip', outer, -0.8, 0.8), 'INTERSECT')
    P(body, 'anoBlack', 0.03, 2, 30)
    # objective ring (front, r 0.57) and ribbed eyepiece / focus ring (rear, r 0.58), both read off the trace
    P(lathe('objring', [(1.2, 0), (1.2, 0.57), (1.46, 0.57), (1.5, 0.54), (1.5, 0.46), (1.3, 0.44), (1.3, 0)], 64, h), 'anoBlack')
    P(cyl('obj', (1.42, h, 0), 'x', 0.44, 0.02, 48), 'ember')
    oc = [(-1.18, 0), (-1.18, 0.55)]
    for k in range(4):
        x0 = -1.2 - 0.075 * k; oc += [(x0, 0.58), (x0 - 0.05, 0.58), (x0 - 0.06, 0.55), (x0 - 0.075, 0.55)]
    oc += [(-1.5, 0.56), (-1.5, 0.46), (-1.3, 0.44), (-1.3, 0)]
    P(lathe('ocring', oc, 64, h), 'rubber')
    P(cyl('ocu', (-1.42, h, 0), 'x', 0.44, 0.02, 48), 'glass')
    # top elevation cap (front half, per the trace bump) and right-side windage cap
    knob('elev', (0.42, h + 0.66, 0), (0, 1, 0), 0.2, 0.06, 'serrBlack', 0.015, 32)
    knob('wind', (0.8, h - 0.15, 0.62), (0, 0, 1), 0.19, 0.07, 'serrBlack', 0.015, 28)
    # right: battery compartment = large knurled disc (dia 1.0) with a slotted cap
    xc, yc = -0.25, h + 0.02
    P(cyl('batt', (xc, yc, 0.72), 'z', 0.5, 0.2, 64), 'knurlBlack', 0.015, 2)
    for k in range(40):
        a = 2 * _mm.pi * k / 40
        P(cyl('rib', (xc + 0.5 * _mm.cos(a), yc + 0.5 * _mm.sin(a), 0.72), 'z', 0.024, 0.2, 6), 'knurlBlack')
    P(cyl('battcap', (xc, yc, 0.83), 'z', 0.42, 0.03, 48), 'anoBlack2', 0.01, 1)
    P(box('slot', xc - 0.3, xc + 0.3, yc - 0.03, yc + 0.03, 0.84, 0.855), 'hole')
    # left: raised button pad (X 0.64..-0.94, axis+0.26..-0.33 off the trace) with two rubber buttons and the small front bar
    P(box('btnpad', -0.94, 0.64, h - 0.33, h + 0.26, -0.7, -0.6), 'anoBlack2', 0.03, 2)
    for x0, x1 in ((-0.17, 0.16), (-0.68, -0.37)): P(box('btn', x0, x1, h - 0.22, h + 0.11, -0.73, -0.68), 'rubber', 0.02, 2)
    P(box('bar', 0.38, 0.6, h - 0.07, h - 0.01, -0.73, -0.69), 'anoBlack2', 0.01, 1)
    # riser: the traced side shape below the body, 1.0" wide (rear photo at the corrected 340 px/in), side window from the trace, fore-aft tunnel for the skeleton look,
    # recoil lug and two cross-bolt heads each side (positions off the trace)
    mt = prism('riser', outer, -0.5, 0.5)
    boolean(mt, box('keep', -0.76, 0.84, -0.2, yb + 0.12, -1, 1), 'INTERSECT')
    for hp in T['holes']:
        hh = [tuple(p) for p in hp]
        boolean(mt, prism('win', hh, -1, 1))
    boolean(mt, box('tunnel', -2, 2, 0.3, yb - 0.24, -0.29, 0.29))
    P(mt, 'anoBlack2', 0.025, 2, 30)
    for x in (0.31, -0.33):
        for z in (-0.53, 0.53): P(cyl('bolt', (x, 0.225, z), 'z', 0.08, 0.06, 6), 'steel', 0.01, 1)
    P(box('lug', -0.09, 0.09, -0.1, 0.0, -0.34, 0.34), 'anoBlack')

# ======================= Holosun HS510C =======================
S510 = 198.5; RX, RY = 337.5, 430.0                           # photo calibration: 3.3" long, rail top under the clamp
def px(p): return ((p[0] - RX) / S510, (RY - p[1]) / S510)
def hs510c():
    out = [px(p) for p in [(12, 395), (12, 218), (22, 208), (270, 205), (300, 192), (338, 160), (368, 118), (392, 65), (405, 25), (418, 10),
                            (640, 10), (662, 28), (665, 60), (665, 385), (652, 397)]]
    W = 0.84                                                   # half of the 1.68" body width
    body = prism('body', out, -W, W); bevel(body, 0.05, 2, 35)
    win = box('win', -0.9, 2.0, 1.06, 1.97, -0.63, 0.63)          # 1.26 x 0.91 window / sight channel
    boolean(body, win); P(body, 'anoBlack')
    P(box('glass', 1.25, 1.28, 1.06, 1.97, -0.63, 0.63), 'glass')
    P(box('base', -1.55, 0.9, 0.0, 0.19, -0.62, 0.62), 'anoBlack', 0.03, 2)            # QD clamp body
    P(box('lug', -0.15, 0.03, -0.1, 0.0, -0.42, 0.42), 'anoBlack')
    # right side: QD lever + raised adjustment strip + windage dial; left: battery tray + buttons
    lv = prism('qd', [(-1.25, -0.02), (0.36, -0.02), (0.4, 0.12), (-1.2, 0.12)], 0.62, 0.72); P(lv, 'anoBlack2', 0.02, 1)
    P(box('strip', -0.4, 1.1, 0.43, 0.6, W - 0.01, W + 0.04), 'anoBlack2', 0.02, 1)
    knob('wind', (-1.3, 0.62, W), (0, 0, 1), 0.14, 0.04, 'knurlBlack', 0.015, 20)
    knob('elev', (-1.35, 1.12, 0), (0, 1, 0), 0.14, 0.04, 'knurlBlack', 0.015, 20)
    P(box('tray', -1.45, -0.55, 0.3, 0.82, -W - 0.04, -W + 0.01), 'anoBlack2', 0.02, 1)
    for x in (0.25, 0.6): P(box('btn', x - 0.12, x + 0.12, 0.42, 0.62, -W - 0.05, -W + 0.01), 'rubber', 0.03, 2)
    P(box('solar', -1.5, -0.95, 1.08, 1.11, -0.45, 0.45), 'solar')

# ======================= Aimpoint PRO body + mounts (v15: traced from the maker's LRP side photo, 195.3 px/in) =======================
# Body frame: x = 0 at the centre of the tube zone the mount ring clamps, optical axis at y = 0, +x muzzle, +z right side.
# Photo-measured (left side view): hood r 0.81, tube r 0.59 (30 mm), housing 1.84 long x 1.89 tall (top 1.20 above the axis, bottom 0.69
# below), 1.76 wide; rear hood r 0.65. Right side: windage cap (X slot) + top rotary/battery cylinder with knurled rings; left side plain.
import math as _m
def disc(name, hinge, u, R, t, mat, tilt=0.0):
    """Flip cover: disc of radius R lying along the in-plane direction u from the hinge point (side plane x,y)."""
    L = _m.hypot(*u); ux, uy = u[0] / L, u[1] / L; nx, ny = -uy, ux
    c = (hinge[0] + ux * R + nx * t / 2, hinge[1] + uy * R + ny * t / 2, 0)
    return P(cyl(name, c, (nx, ny, 0), R, t, 40), mat, 0.03, 2, 30)
def aimpro():
    # front hood + tube + lens recess
    P(lathe('front', [(1.86, 0), (1.86, 0.66), (2.1, 0.68), (2.13, 0.72), (2.13, 0.8), (2.0, 0.82), (1.4, 0.82), (1.36, 0.75), (1.2, 0.72), (0.88, 0.71),
                      (0.6, 0.59), (-0.7, 0.59), (-0.7, 0)], 64), 'anoBlack')
    P(cyl('flens', (1.88, 0, 0), 'x', 0.66, 0.02, 40), 'ember')
    # housing: side outline extruded across 1.76", rounded all round
    pts = [(-0.65, -0.69), (-2.49, -0.69), (-2.49, 0.93), (-0.65, 0.93)]
    hs = prism('hsg', rounded_poly(pts, [0.2, 0.5, 0.4, 0.08], 8), -0.88, 0.88)
    # round the section: superellipse (half width 0.88, half height 0.81, centre y 0.12), so the housing reads as a tube, not a box
    sec = [(0.88 * _m.copysign(abs(_m.cos(a)) ** 0.8, _m.cos(a)), 0.12 + 0.81 * _m.copysign(abs(_m.sin(a)) ** 0.8, _m.sin(a))) for a in [i * _m.pi / 20 for i in range(40)]]
    boolean(hs, xprism('hsec', sec, -2.7, -0.4), 'INTERSECT')
    boolean(hs, cyl('pocket', (-1.44, 0.93, 0), 'y', 0.5, 0.2, 40))                  # elevation-cap pocket
    P(hs, 'anoBlack', 0.06, 3, 30)
    knob('elev', (-1.44, 0.8, 0), (0, 1, 0), 0.4, 0.31, 'knurlBlack', 0.03, 40)     # elevation cap (top ellipse sits in the pocket)
    P(cyl('lanyard', (-1.05, 0.98, 0.0), 'z', 0.03, 0.2, 10), 'steel')
    # right side: windage cap with its X slot; top-right rotary / battery cylinder with knurled rings at both ends
    knob('wind', (-1.55, 0.04, 0.86), (0, 0, 1), 0.44, 0.1, 'anoBlack2', 0.025, 40)
    for a in (45, -45):
        ca, sa = _m.cos(_m.radians(a)), _m.sin(_m.radians(a)); hw, hl = 0.025, 0.36
        q = [(-1.55 + ca * x - sa * y, 0.04 + sa * x + ca * y) for x, y in [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]]
        P(prism('slot', q, 0.955, 0.965), 'hole')
    # four short knurled hinge barrels (dia 0.38, 0.2 long) at the top front and top rear edges of the housing, as in the side photo
    for xb in (-0.55, -2.55):
        for zb in (-0.5, 0.5): P(cyl('hinge', (xb, 0.99, zb), 'x', 0.16, 0.2, 24), 'knurlBlack', 0.02, 2)
    # rear hood
    P(lathe('rear', [(-2.4, 0), (-2.4, 0.7), (-2.8, 0.7), (-2.93, 0.66), (-2.98, 0.58), (-2.98, 0.5), (-2.9, 0.5), (-2.78, 0.48), (-2.78, 0)], 64), 'anoBlack')
    P(cyl('rglass', (-2.79, 0, 0), 'x', 0.5, 0.02, 40), 'glass')
    # hinge ears and the two flip covers, shown open like the maker's product photo (front solid, rear a dark translucent smoke)
    for xh, dx in ((1.98, 1), (-2.62, -1)):
        for z in (-0.28, 0.28): P(box('ear', xh - 0.17, xh + 0.17, 0.66, 1.08, z - 0.08, z + 0.08), 'anoBlack', 0.04, 2)
    for xh, yh in ((1.98, 1.0), (-2.66, 1.03)): P(cyl('barrel', (xh, yh, 0), 'z', 0.07, 0.56, 14), 'anoBlack', 0.01, 1)
    disc('fcap', (1.93, 1.0), (-0.866, 0.5), 0.92, 0.2, 'rubber')          # front cover: opens to the rear, 30 deg above horizontal
    disc('rcap', (-2.66, 1.03), (0.79, 0.61), 0.78, 0.2, 'smoke')          # rear cover: opens forward, 38 deg above horizontal
def box_(name, x0, x1, y0, y1, z0, z1): return box(name, x0, x1, y0, y1, z0, z1)
def ring30(name, x0, x1, ro):
    return lathe_x(name, [(x0, 0.6), (x0, ro), (x1, ro), (x1, 0.6)], 48)
def lrp():
    # mount frame: x = 0 at the clamp centre, y = 0 at the rail top. Photo: optic axis 1.536 above the rail top, body ring zone 0.80 forward.
    h = 1.536; xr = 0.80
    # top ring block clamping the tube (1.24 long, top 0.73 above the axis) with a cross-slot band and two cross-bolt heads
    rsec = rounded_poly([(-0.72, 0.62), (0.72, 0.62), (0.72, h + 0.73), (-0.72, h + 0.73)], [0.08, 0.08, 0.5, 0.5], 8)
    rb = xprism('ringblk', rsec, xr - 0.62, xr + 0.62); P(rb, 'anoBlack', 0.05, 3, 30)
    P(box('band', xr - 0.6, xr + 0.6, h - 0.14, h + 0.1, -0.76, 0.76), 'anoBlack2', 0.015, 1)
    for x in (xr + 0.17, xr - 0.1): P(cyl('bolt', (x, h + 0.62, -0.66), 'z', 0.065, 0.08, 14), 'steel')
    # spacer / base plate with the row of 8 lightening holes
    pl = box('plate', -1.44, 1.44, 0.11, 0.74, -0.62, 0.62)
    for k in range(8): boolean(pl, cyl('hole', (-0.805 + 0.23 * k, 0.37, 0), 'z', 0.065, 1.4, 16))
    P(pl, 'anoBlack', 0.03, 2)
    # clamp body around the rail: outer jaws only (|z| 0.44..0.72) so nothing sits inside the rail; lug at the centre
    for sg in (-1, 1):
        P(box('jaw', -1.44, 1.44, -0.5, 0.12, sg * 0.44 if sg > 0 else -0.72, 0.72 if sg > 0 else -0.44), 'anoBlack', 0.04, 2)
    P(box('lug', -0.09, 0.09, -0.12, 0.0, -0.42, 0.42), 'anoBlack')
    # throw lever (FDE) on the left side, pivot forward, tail past the rear of the clamp; hex clamp nut at the front
    lv = prism('lever', rounded_poly([(1.0, -0.17), (0.6, -0.2), (-0.8, -0.14), (-1.55, -0.1), (-1.9, -0.14), (-1.92, -0.48), (-1.4, -0.52), (-0.5, -0.5), (0.6, -0.5), (1.0, -0.45)], [0.1, 0, 0, 0, 0.14, 0.14, 0, 0, 0, 0.1], 6), -0.84, -0.7)
    P(lv, 'fde', 0.02, 2)
    for k in range(5): P(box('rib', -1.15 - 0.1 * k, -1.1 - 0.1 * k, -0.52, -0.1, -0.86, -0.83), 'fde')
    P(cyl('nut', (1.11, -0.08, -0.78), 'z', 0.16, 0.14, 6), 'steel', 0.015, 1)

def fast():
    # Unity FAST PRO 2.26" (maker photos, same left view as the LRP shot): ONE 30 mm ring clamped on the tube 0.82" ahead of the housing,
    # its top half carries the two-hole built-in rear sight; an angled post (front edge vertical, rear edge leaning back) with a lightening
    # slot; 1.32" clamp base with two cross bolts. Mount frame x = 0 at the base centre, ring centre 0.25 ahead of it.
    h = 2.26; xr = 0.25
    r = ring30('ring', xr - 0.41, xr + 0.41, 0.78); r.location = V(0, h, 0); apply_loc(r)
    post = prism('post', [(0.66, h - 0.4), (0.66, 0.24), (-0.66, 0.24), (-0.66, 0.42), (-0.16, 1.82), (-0.16, h - 0.4)], -0.42, 0.42)
    boolean(post, box('slot', -0.45, 0.45, 0.8, 1.45, -0.13, 0.13))
    boolean(r, post, 'UNION'); P(r, 'anoBlack', 0.03, 2)
    top = box('sight', xr - 0.41, xr + 0.41, h + 0.5, h + 0.77, -0.5, 0.5)
    for x in (xr - 0.18, xr + 0.18): boolean(top, cyl('ap', (x, h + 0.63, 0), 'y', 0.07, 0.4, 16))
    P(top, 'anoBlack', 0.025, 2)
    P(box('base', -0.66, 0.66, -0.02, 0.25, -0.62, 0.62), 'anoBlack', 0.04, 2)
    for sg in (-1, 1):
        P(box('jaw', -0.66, 0.66, -0.2, 0.02, sg * 0.44 if sg > 0 else -0.62, 0.62 if sg > 0 else -0.44), 'anoBlack', 0.03, 2)
    for x in (0.48, -0.39): P(cyl('bolt', (x, 0.1, -0.66), 'z', 0.09, 0.08, 6), 'steel', 0.01, 1)
    P(box('lug', -0.09, 0.09, -0.1, 0.0, -0.42, 0.42), 'anoBlack')

{'spitfire': spitfire, 'hs510c': hs510c, 'aimpro': aimpro, 'lrp': lrp, 'fast': fast}.get(VAR, lambda: lpvo(LP[VAR]))()
print('TRIS', sum(tris(o) for o in parts), VAR)
export_glb(out, parts)
