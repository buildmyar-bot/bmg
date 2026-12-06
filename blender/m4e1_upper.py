"""Aero Precision M4E1 stripped upper receivers -> GLB for BMG.
Run: blender -b --python blender/m4e1_upper.py -- <out.glb> thr|enh
  thr = M4E1 Threaded (APAR700201C): standard 1-3/16-16 barrel-nut threads.
  enh = M4E1 Enhanced (APAR600201C): integral handguard interface collar (Enhanced / Quantum handguards).
Both: angular body, full-length Picatinny rail (flat rear section + 14 slots/lugs), forward-assist housing (angular, with the
plunger shown), brass deflector, ejection port with dust-cover hinge tabs and a closed port door, pivot + takedown lugs.
Side layout measured from Aero's product photos (previews/ref-aero-m4e1-thr-1/-2.jpg, -enh-1.jpg), scale 122.3 px/in from the
6.20" takedown->pivot spacing, then fitted to the app's frame (see refs.md v9): bore y 0, pins y -0.72, rail top y 0.967,
front face x 7.1. Heights between the bore and the rail are compressed to that frame (real: rail top 1.15-1.18 above the bore,
pins 0.87 below); horizontal positions and the Picatinny section are real."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = args[0] if args else '/tmp/m4e1_upper.glb'
VAR = args[1] if len(args) > 1 else 'thr'
reset()

XR, XF = -0.01, 7.1                  # rear face, front face
W = 0.53                              # body half width
RT = 0.967                            # rail top (app frame)
# body cross-section (right half, top -> bottom): flat top under the rail, upper chamfer band, vertical side, lower chamfer
SEC = mirror_sec([(0.33, 0.645), (W, 0.45), (W, -0.10), (0.40, -0.48), (0.37, -0.50)])
LOWZ = lambda y: W - (-0.10 - y) * (W - 0.40) / 0.38     # lower chamfer face z at height y (y < -0.09)

# --- main solids ---
body = xprism('body', SEC, -0.3, XF)
side = rounded_poly([(XR, 0.9), (7.3, 0.9), (7.3, -0.7), (XR + 0.46, -0.7), (XR + 0.46, -0.52), (XR, -0.52)], [0, 0, 0, 0, 0, 0.44], 8)
boolean(body, prism('body_s', side, -1, 1), 'INTERSECT')

# Picatinny rail (MIL-STD-1913 section): neck +-0.309, 45 deg dovetail to +-0.4175, lug tops +-0.345 at y 0.967
RS = mirror_sec([(0.345, RT), (0.4175, RT - 0.077), (0.4175, 0.805), (0.309, 0.70), (0.309, 0.58)])
rail = xprism('rail', RS, -0.02, XF)

# lugs: rear takedown (+-0.21, square with rounded bottom corners), front pivot (+-0.24, round bottom around the pin)
rlug = prism('rlug', rounded_poly([(0.32, -0.42), (0.83, -0.42), (0.83, -0.90), (0.32, -0.90)], [0, 0, 0.1, 0.1], 4), -0.21, 0.21)
fl = [(6.53, -0.42), (6.97, -0.42), (6.97, -0.72)] + [(6.75 + 0.22 * math.cos(math.radians(a)), -0.72 + 0.22 * math.sin(math.radians(a))) for a in range(-15, -180, -15)] + [(6.53, -0.72)]
flug = prism('flug', fl, -0.24, 0.24)

# right: forward-assist housing (angular, flares out at the rear, blends into the side by the deflector) + brass deflector
fa = hull('fa_h', [(0.02, y, z) for y, z in ((0.47, 0.45), (0.47, 0.60), (0.32, 0.78), (-0.16, 0.78), (-0.30, 0.62), (-0.30, 0.45))] +
                  [(2.45, y, z) for y, z in ((0.42, 0.45), (0.42, 0.54), (0.04, 0.60), (-0.10, 0.54), (-0.10, 0.45))])
defl = hull('defl', [(x, y, 0.45) for x, y in ((2.30, 0.30), (2.95, 0.625), (3.42, 0.625), (3.42, 0.0), (2.30, 0.0))] +
                    [(x, y, 0.84) for x, y in ((2.62, 0.30), (3.00, 0.50), (3.38, 0.50), (3.38, 0.08), (2.62, 0.08))])
# right: dust-cover hinge tabs at both ends of the port
tabs = [prism('tab%d' % i, rrect(x0, x1, -0.34, -0.02, 0.05, 3), 0.45, 0.61) for i, (x0, x1) in enumerate(((2.98, 3.30), (6.48, 6.68)))]
# left: raised tab with a rounded top (forward of the middle, below the rail)
tab_o = lambda k: [(5.22 + k, 0.24 + k * 0.5), (5.87 - k, 0.24 + k * 0.5)] + [(5.545 + (0.325 - k) * math.cos(math.radians(a)), 0.40 + (0.13 - k * 0.5) * math.sin(math.radians(a))) for a in range(0, 181, 20)]
ltab = hull('ltab', [(x, y, -(W - 0.05)) for x, y in tab_o(0)] + [(x, y, -(W + 0.09)) for x, y in tab_o(0.07)])   # sloped sides

up = body
for p in [rail, rlug, flug, fa, defl, ltab]: boolean(up, p, 'UNION')
if VAR == 'enh':
    # integral handguard interface: octagonal collar ahead of the front face, sized to sit inside the Enhanced handguard
    col = xprism('collar', mirror_sec([(0.40, 0.46), (0.62, 0.24), (0.62, -0.48), (0.40, -0.70)]), XF - 0.05, 8.35)
    boolean(up, col, 'UNION')
    for i in range(7): boolean(up, box('rib%d' % i, 7.24 + i * 0.17, 7.325 + i * 0.17, 0.40, 0.50, -0.26, 0.26), 'UNION')
clean(up)

# --- cuts ---
cuts = []
# Picatinny recoil slots: one between the flat rear section and the first lug, then between the 14 lugs (0.394" pitch)
lug0 = XF - 0.188 - 13 * 0.394
edges = [1.60] + [v for k in range(14) for v in (lug0 + k * 0.394, lug0 + k * 0.394 + 0.188)]
for k in range(14): cuts.append(box('c_sl%d' % k, edges[2 * k], edges[2 * k + 1], 0.852, 1.2, -1, 1))
# charging-handle latch notch under the rear overhang of the rail (open at both sides, as in the side photos)
cuts.append(prism('c_ch', rrect(-0.3, 0.62, 0.50, 0.80, 0.13, 4), -1, 1))
# bolt-carrier tunnel (through, also the barrel-extension bore at the front), gas-key channel, open bottom between the lugs
cuts += [cyl('c_tun', (3.6, 0, 0), 'x', 0.495, 8.4, 48), box('c_key', 1.2, 6.6, 0.3, 0.80, -0.2, 0.2), box('c_bot', 0.95, 6.40, -0.8, -0.3, -0.36, 0.36)]
# ejection port (rounded rectangle, through to the tunnel) with a chamfered edge
# recessed port panel (the brow line above the port, curving down at the front)
cuts.append(prism('c_panel', rounded_poly([(3.38, 0.49), (6.95, 0.49), (6.95, -0.42), (3.38, -0.42)], [0, 0.3, 0, 0], 6), W - 0.03, 1))
cuts.append(prism('c_port', rrect(3.42, 6.45, -0.07, 0.38, 0.12, 5), 0.0, 1.0))
cuts.append(hull('c_portc', [(x, y, W - 0.01) for x, y in rrect(3.37, 6.50, -0.12, 0.43, 0.15, 4)] + [(x, y, W - 0.08) for x, y in rrect(3.42, 6.45, -0.07, 0.38, 0.12, 4)]))
# forward-assist bore (angled slightly inward toward the front)
cuts.append(cyl('c_fa', (0.30, 0.08, 0.60), 'x', 0.205, 0.8, 32))
# pin holes
cuts += [cyl('c_pt', (0.555, -0.72, 0), 'z', 0.126, 1, 24), cyl('c_pp', (6.75, -0.72, 0), 'z', 0.126, 1, 24)]
# left: shallow pocket on the lower chamfer face; oval relief slot on the rear rail section
cuts.append(hull('c_lp', [(x, y, -z) for x, y in rrect(3.50, 4.97, -0.45, -0.13, 0.05, 3) for z in (LOWZ(y) - 0.022, 1.2)]))
cuts.append(prism('c_lo', rrect(0.81, 0.93, 0.58, 0.80, 0.059, 4), -1, -0.26))
if VAR == 'enh':
    cuts.append(cyl('c_cb', (7.9, 0, 0), 'x', 0.594, 1.0, 48))                      # threaded bore for the barrel nut
    for x in (7.85, 8.15):
        for y in (0.12, -0.40): cuts.append(cyl('c_ch%.2f%.2f' % (x, y), (x, y, 0), 'z', 0.06, 1.6, 14))   # handguard screw holes
    for s in (-1, 1): cuts.append(box('c_cs%d' % s, 7.62, 8.4, -0.30, -0.10, s * 0.59, s * 1))     # side relief flat
boolean(up, cuts, 'DIFFERENCE')
for t in tabs: boolean(up, t, 'UNION')
clean(up)
for p_ in up.data.polygons: p_.use_smooth = True
bevel(up, 0.025, 2, 30, harden=True)

parts = [up]
if VAR == 'thr':
    # 1-3/16-16 barrel-nut threads (separate threaded sleeve, joined; 16 TPI)
    prof = [(XF - 0.02, 0.495), (XF - 0.02, 0.575), (XF + 0.04, 0.575)]
    x = XF + 0.04
    while x + 0.0625 <= 7.48: prof += [(x, 0.556), (x + 0.031, 0.594), (x + 0.0625, 0.556)]; x += 0.0625
    prof += [(x + 0.01, 0.54), (x + 0.01, 0.495)]
    th = lathe_x('thr', prof, 48)
    for p_ in th.data.polygons: p_.use_smooth = False
    up = join([up, th])
up.name = 'm4e1_upper_' + VAR
up.data.materials.append(material('anoBlack', (0.018, 0.019, 0.021), 0.35, 0.46, 0.3))

# port door (closed) on its hinge rod, forward-assist plunger: own materials so the app can give them their own finish
door = prism('door', rrect(3.34, 6.46, -0.16, 0.43, 0.06, 3), W - 0.025, W + 0.01)
boolean(door, prism('door_rib', rrect(3.55, 6.25, 0.24, 0.30, 0.03, 2), W, W + 0.03), 'UNION')
boolean(door, prism('door_l', rrect(3.42, 3.62, 0.30, 0.43, 0.03, 2), W, W + 0.045), 'UNION')
for p_ in door.data.polygons: p_.use_smooth = True
bevel(door, 0.008, 1, 30, harden=True)
door.data.materials.append(material('dustcover', (0.02, 0.02, 0.022), 0.4, 0.5))
rod = cyl('rod', (4.83, -0.19, 0.565), 'x', 0.032, 3.76, 12); rod.data.materials.append(material('steel', (0.5, 0.5, 0.52), 0.9, 0.35))
plg = lathe_x('fa_btn', [(-0.13, 0.0), (-0.13, 0.15), (-0.11, 0.185), (0.25, 0.185), (0.25, 0.0)], 28)
bmesh_off = V(0, 0.08, 0.60)
for v in plg.data.vertices: v.co += bmesh_off
for p_ in plg.data.polygons: p_.use_smooth = True
plg.data.materials.append(material('fa', (0.02, 0.02, 0.022), 0.4, 0.5))
parts += [door, rod, plg]
print('TRIS', sum(tris(o) for o in parts), 'body', tris(up), 'VERTS', sum(len(o.data.vertices) for o in parts))
export_glb(out, parts)
print('WROTE', out)
