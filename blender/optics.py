"""v14 optics in Blender, real inch frame. Origin = rail top under the optic/mount centre, +x muzzle, +y up, +z right.
Variants (blender -b --python blender/optics.py -- out.glb <variant>):
  se16 se18 venom pst razor  LPVO bodies from Vortex's published L1-L6 / H1-H2 dimension tables (axis at y=0; the app lifts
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
reset()
MATS = {}
def M(ob, name):
    rgb = {'anoBlack': (0.05, 0.05, 0.055), 'anoBlack2': (0.09, 0.09, 0.095), 'knurlBlack': (0.06, 0.06, 0.065), 'serrBlack': (0.06, 0.06, 0.065),
           'rubber': (0.04, 0.04, 0.04), 'glass': (0.2, 0.3, 0.3), 'lensCoat': (0.1, 0.35, 0.25), 'amberLens': (0.8, 0.4, 0.1),
           'solar': (0.05, 0.07, 0.12), 'steel': (0.3, 0.3, 0.3), 'hole': (0.01, 0.01, 0.01)}[name]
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

# ======================= Spitfire HD Gen II 3x =======================
def spitfire():
    h = 1.6
    # body: round barrel section around the axis + tall prism housing above it (front view: 1.92" wide, top 1.46" above axis)
    sec = mirror_sec([(0.0, 1.46), (0.42, 1.42), (0.66, 1.18), (0.74, 0.8), (0.86, 0.35), (0.92, 0.0), (0.88, -0.32), (0.72, -0.62), (0.45, -0.76), (0.0, -0.8)])
    sec = [(z, y + h) for z, y in sec]
    b = xprism('body', sec, -1.05, 1.1); P(b, 'anoBlack', 0.08, 3, 30)
    P(lathe('objbell', [(1.1, 0), (1.1, 0.82), (1.45, 0.82), (1.5, 0.76), (1.5, 0.64), (1.4, 0.64), (1.4, 0)], 48, h), 'anoBlack')
    P(lathe('eyep', [(-1.05, 0), (-1.05, 0.7), (-1.2, 0.74), (-1.2, 0)], 48, h), 'anoBlack')
    P(lathe('diopter', [(-1.2, 0), (-1.2, 0.8), (-1.5, 0.8), (-1.5, 0.62), (-1.4, 0.62), (-1.4, 0)], 48, h), 'knurlBlack')
    P(cyl('obj', (1.41, h, 0), 'x', 0.64, 0.02, 40), 'amberLens'); P(cyl('ocu', (-1.41, h, 0), 'x', 0.62, 0.02, 40), 'glass')
    knob('elev', (0.0, h + 1.4, 0), (0, 1, 0), 0.32, 0.18, 'knurlBlack')
    knob('illum', (0.05, h + 0.2, 0.86), (0, 0, 1), 0.68, 0.36, 'knurlBlack', 0.05, 48)     # big battery/illumination cap, right side
    P(box('btnpad', -0.6, 0.6, h + 0.05, h + 0.55, -0.95, -0.82), 'anoBlack2', 0.03, 2)       # button panel, left side
    # riser mount: 1.42" wide clamp base on the rail, open-frame riser up to the body
    yb = h - 0.78
    P(xprism('riser', mirror_sec([(0.62, yb), (0.62, 0.32), (0.71, 0.28), (0.71, 0.0), (0.0, 0.0)]), -0.75, 0.75), 'anoBlack', 0.03, 2)
    for x in (-0.45, 0.45): P(cyl('bolt', (x, 0.16, 0), 'z', 0.08, 1.62, 16), 'steel')
    P(box('lug', -0.09, 0.09, -0.1, 0.0, -0.42, 0.42), 'anoBlack')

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

# ======================= Aimpoint PRO body + mounts =======================
XO = -0.72                                                     # body shift so the 30 mm ring zone is centred on x = 0
def aimpro():
    s = lambda pr: [(x + XO, r) for x, r in pr]
    P(lathe('front', s([(2.27, 0), (2.27, 0.9), (2.2, 0.93), (1.62, 0.86), (1.46, 0.7), (1.46, 0)]), 64), 'anoBlack')
    P(lathe('tube', s([(1.5, 0), (1.5, 0.59), (-0.05, 0.59), (-0.05, 0)]), 48), 'anoBlack')
    # main housing: round lower half + boxed upper (top 1.12 above axis), ends chamfered
    sec = mirror_sec([(0.0, 1.12), (0.5, 1.12), (0.7, 0.95), (0.8, 0.5), (0.86, 0.0), (0.78, -0.4), (0.55, -0.72), (0.0, -0.84)])
    hsg = xprism('hsg', sec, -2.15 + XO, -0.03 + XO); P(hsg, 'anoBlack', 0.06, 3, 30)
    P(lathe('rear', s([(-2.1, 0), (-2.1, 0.8), (-2.24, 0.8), (-2.24, 0)]), 48), 'anoBlack')
    # battery tube along the top-left with the rotary switch at its rear; elevation cap on top; windage cap on the right
    P(cyl('batt', (-1.05 + XO, 0.82, -0.6), 'x', 0.36, 2.0, 32), 'anoBlack', 0.04, 2)
    P(cyl('switch', (-2.22 + XO, 0.82, -0.6), 'x', 0.39, 0.34, 32), 'knurlBlack', 0.03, 2)
    knob('elev', (-0.9 + XO, 1.12, 0.1), (0, 1, 0), 0.4, 0.2, 'anoBlack2', 0.04, 36)
    knob('wind', (-0.9 + XO, 0.0, 0.84), (0, 0, 1), 0.44, 0.2, 'anoBlack2', 0.04, 36)
    # closed flip covers (rubber), objective lens
    P(lathe('fcap', s([(2.2, 0.8), (2.2, 1.08), (2.35, 1.2), (3.1, 1.2), (3.25, 1.06), (3.27, 0), (3.17, 0), (3.15, 0.8)]), 48), 'rubber')
    P(lathe('rcap', s([(-2.2, 0.7), (-2.2, 0.98), (-2.35, 1.02), (-2.85, 1.02), (-2.95, 0.92), (-2.95, 0), (-2.86, 0), (-2.84, 0.7)]), 48), 'rubber')
    for x, sg in ((3.0, 1), (-2.7, -1)):
        P(box('tab', x + XO - 0.15, x + XO + 0.15, 0.95, 1.3, -0.25, 0.25), 'rubber', 0.06, 2)
def ring30(name, x0, x1, ro):
    return lathe_x(name, [(x0, 0.6), (x0, ro), (x1, ro), (x1, 0.6)], 48)
def lrp():
    h = 1.535                                                 # 39 mm optical axis (LRP + standard spacer)
    r = ring30('ring', -0.32, 0.32, 0.82); r.location = V(0, h, 0); apply_loc(r)
    tw = prism('tower', [(-0.45, 0.25), (0.45, 0.25), (0.32, h - 0.55), (-0.32, h - 0.55)], -0.48, 0.48)
    boolean(r, tw, 'UNION'); P(r, 'anoBlack', 0.03, 2)
    P(box('base', -0.82, 0.82, 0.0, 0.3, -0.62, 0.62), 'anoBlack', 0.04, 2)
    P(box('lug', -0.09, 0.09, -0.1, 0.0, -0.42, 0.42), 'anoBlack')
    lv = prism('lever', [(-0.75, 0.04), (0.55, 0.06), (0.6, 0.2), (-0.75, 0.2)], 0.62, 0.76); P(lv, 'anoBlack2', 0.03, 2)
    P(cyl('pivot', (0.45, 0.13, 0.69), 'z', 0.13, 0.16, 20), 'anoBlack2')
def fast():
    h = 2.26
    for xc in (-0.47, 0.47):
        r = ring30('ring', xc - 0.18, xc + 0.18, 0.8); r.location = V(0, h, 0); apply_loc(r)
        tw = prism('tower', [(xc - 0.24, 0.3), (xc + 0.24, 0.3), (xc + 0.18, h - 0.6), (xc - 0.18, h - 0.6)], -0.4, 0.4)
        boolean(r, tw, 'UNION'); P(r, 'anoBlack', 0.03, 2)
    P(box('web', -0.6, 0.6, 0.28, 0.62, -0.32, 0.32), 'anoBlack', 0.03, 2)
    P(box('base', -0.7, 0.7, 0.0, 0.32, -0.62, 0.62), 'anoBlack', 0.04, 2)
    for x in (-0.38, 0.38): P(cyl('bolt', (x, 0.15, 0.05), 'z', 0.09, 1.8, 16), 'steel')
    P(box('lug', -0.09, 0.09, -0.1, 0.0, -0.42, 0.42), 'anoBlack')
    ap = box('aperture', -0.72, -0.6, 0.6, h - 0.95, -0.3, 0.3)                    # built-in rear sight leaf
    boolean(ap, cyl('peep', (-0.66, h - 1.15, 0), 'x', 0.05, 0.3, 16)); P(ap, 'anoBlack', 0.02, 1)

{'spitfire': spitfire, 'hs510c': hs510c, 'aimpro': aimpro, 'lrp': lrp, 'fast': fast}.get(VAR, lambda: lpvo(LP[VAR]))()
print('TRIS', sum(tris(o) for o in parts), VAR)
export_glb(out, parts)
