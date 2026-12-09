"""v21 PEQ-style aiming lasers / illuminators in Blender, app frame of laserBox(): x centred (+x muzzle), y = 0 on the rail top,
+z right. Overall L x W x H from the makers' spec tables: Holosun LE321-GR 3.7 x 2.24 x 1.46 in, LE221-GR 3.43 x 1.77 x 1.34 in,
LE420-GR 3.66 x 3.07 x 1.46 in (holosun.com); Steiner DBAL-I2 3.82 x 2.76 x 1.71 in (steiner-optics.com spec table, 504xx models).
Layout (emitter positions, caps, knobs) from the makers' 3/4 photos: approx. Materials: body, knurl, glass, lens, reflector, screw. No text."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'le321'
reset()
MATS = {}
COL = {'body': (0.06, 0.06, 0.065), 'knurl': (0.05, 0.05, 0.055), 'glass': (0.6, 0.65, 0.7), 'lens': (0.1, 0.13, 0.22), 'reflector': (0.75, 0.75, 0.75), 'screw': (0.15, 0.15, 0.16)}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.5, 0.4)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0):
    clean(ob)
    if bev: bevel(ob, bev, 2, 35)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
# L, W, H overall; illum (z, r, protrusion); light (z, r) or None; laser windows [(z, y)] on the front plate; top caps [(x, z, r)]
S = {'le321': dict(L=3.7, W=2.24, H=1.46, ill=(-0.15, 0.42, 0.55), light=None, las=[(0.62, 0.22), (0.62, -0.12)], caps=[(-0.55, -0.35, 0.27), (0.3, 0.45, 0.22)], side=True),
     'le221': dict(L=3.43, W=1.77, H=1.34, ill=(-0.1, 0.37, 0.5), light=None, las=[(0.55, 0.15), (0.55, -0.15)], caps=[(-0.45, -0.25, 0.25), (0.15, 0.3, 0.27)], side=True),
     'le420': dict(L=3.66, W=3.07, H=1.46, ill=(-0.25, 0.42, 0.55), light=(0.85, 0.47), las=[(0.3, 0.3)], caps=[(-0.55, -0.45, 0.27), (0.25, 0.3, 0.22)], side=True),
     'dbal':  dict(L=3.82, W=2.76, H=1.71, ill=(0.75, 0.33, 0.45), light=None, las=[(-0.5, 0.15), (-0.1, 0.15)], caps=[(-0.9, 0.55, 0.3), (0.2, -0.7, 0.22)], side=False)}[VAR]
MZ = -1 if S['side'] else 1                     # Holosun: battery cap and emitter order mirrored to the right side (maker photos)
S['ill'] = (MZ * S['ill'][0],) + S['ill'][1:]
if S['light']: S['light'] = (MZ * S['light'][0], S['light'][1])
S['las'] = [(MZ * z, y) for z, y in S['las']]; S['caps'] = [(x, MZ * z, r) for x, z, r in S['caps']]
L, W, Ht = S['L'], S['W'], S['H']; prot = S['ill'][2]
x0, x1 = -L / 2, L / 2 - prot                  # body block; emitters stick out ahead of it to L/2
y0, y1 = 0.3, Ht - 0.1                # top caps stand 0.1 proud, to the published overall height
zr = W / 2 - (0.045 if S['side'] else 0.0)   # side coin cap stands 0.09 proud
# ---- body: front-view rounded section intersected with a side outline (chamfered nose, rounded tail) ----
sec = rounded_poly([(-zr + 0.12, y0), (zr - 0.12, y0), (zr, y0 + 0.2), (zr, y1), (-zr, y1), (-zr, y0 + 0.2)], [0.06, 0.06, 0.1, 0.42, 0.42, 0.1], 6)
body = xprism('body', sec, x0, x1)
side = prism('side', rounded_poly([(x0, y0), (x1, y0), (x1, y1 - 0.12), (x1 - 0.18, y1), (x0 + 0.1, y1), (x0, y1 - 0.3)], [0.05, 0.05, 0.06, 0.1, 0.25, 0.15], 4), -3, 3)
boolean(body, side, 'INTERSECT')
# side panels: shallow recessed windows (0.05 deep) and a waist groove all round
for s in (1, -1):
    boolean(body, prism('pn', rounded_poly([(x0 + 0.85, y0 + 0.22), (x1 - 0.25, y0 + 0.22), (x1 - 0.25, y1 - 0.25), (x0 + 0.85, y1 - 0.25)], 0.12, 4),
                         s * (zr - 0.05) if s > 0 else -zr - 0.2, zr + 0.2 if s > 0 else -(zr - 0.05)))
if S['side']:                                                  # Holosun: the emitter tubes run back into a shorter housing; only a slim nose
    xb = x1 - 0.95                                             # carries the laser windows forward to the front plate
    zl = min(lz for lz, _ in S['las']) - 0.22
    boolean(body, prism('frontcut', [(xb, y0 - 0.5), (x1 + 0.5, y0 - 0.5), (x1 + 0.5, y1 + 0.5), (xb, y1 + 0.5)], -zr - 0.5, zl), 'DIFFERENCE')
    zh = max(lz for lz, _ in S['las']) + 0.22
    if zh < zr - 0.1: boolean(body, prism('frontcut3', [(xb, y0 - 0.5), (x1 + 0.5, y0 - 0.5), (x1 + 0.5, y1 + 0.5), (xb, y1 + 0.5)], zh, zr + 0.5), 'DIFFERENCE')
    boolean(body, prism('frontcut2', [(xb + 0.3, y1 - 0.3), (x1 + 0.5, y1 - 0.3), (x1 + 0.5, y1 + 0.5), (xb + 0.3, y1 + 0.5)], zl - 0.1, zh + 0.1), 'DIFFERENCE')
boolean(body, xprism('waist', [(-zr - 0.2, y0 + 0.08), (zr + 0.2, y0 + 0.08), (zr + 0.2, y0 + 0.14), (-zr - 0.2, y0 + 0.14)], x0 - 0.1, x1 + 0.1))
P(body, 'body', 0.025)
# ---- rail clamp under the body ----
cl = prism('cl', rounded_poly([(-0.75, -0.15), (0.75, -0.15), (0.75, 0.32), (-0.75, 0.32)], 0.05, 3), -0.49, 0.49)
boolean(cl, box('rc', -1, 1, -0.3, 0.0, -0.42, 0.42)); boolean(cl, box('rs', -0.2, 0.2, -0.3, 0.05, -0.6, 0.6))   # recoil-lug slot
P(cl, 'body', 0.02)
kn = cyl('tk', (0.0, -0.02, 0.62), 'z', 0.22, 0.2, 40)
boolean(kn, [cyl('g', (0.235 * math.cos(2 * math.pi * i / 16), -0.02 + 0.235 * math.sin(2 * math.pi * i / 16), 0.62), 'z', 0.035, 0.3, 8) for i in range(16)])
P(kn, 'knurl', 0.01)
# ---- illuminator head: tube, fluted focus ring, recessed lens ----
yc = (y0 + y1) / 2 - 0.02
z, r, _ = S['ill']
tb = (x1 - 1.3) if S['side'] else (x1 - 0.2); t = cyl('it', ((tb + L / 2) / 2, yc, z), 'x', r, L / 2 - tb, 48)
boolean(t, cyl('ib', (L / 2, yc, z), 'x', r - 0.07, 0.3, 48)); P(t, 'body', 0.015)
fr = cyl('fr', (L / 2 - 0.22, yc, z), 'x', r + 0.06, 0.26, 48)
boolean(fr, [cyl('g', (L / 2 - 0.22, yc + (r + 0.075) * math.sin(2 * math.pi * i / 24), z + (r + 0.075) * math.cos(2 * math.pi * i / 24)), 'x', 0.035, 0.4, 8) for i in range(24)])
P(fr, 'knurl', 0.01)
P(cyl('il', (L / 2 - 0.15, yc, z), 'x', r - 0.07, 0.02, 48), 'glass')
# ---- white light head (LE420) ----
if S['light']:
    z2, r2 = S['light']
    h = cyl('lh', ((tb + L / 2) / 2, yc, z2), 'x', r2, L / 2 - tb, 48)
    boolean(h, cyl('lb', (L / 2, yc, z2), 'x', r2 - 0.06, 0.5, 48)); P(h, 'body', 0.015)
    rf = lathe_x('refl', [(L / 2 - 0.3, 0.08), (L / 2 - 0.08, r2 - 0.06), (L / 2 - 0.1, r2 - 0.04), (L / 2 - 0.32, 0.1)], 40); rf.location = V(0, yc, z2); apply_all(rf); P(rf, 'reflector')
    P(cyl('lg', (L / 2 - 0.07, yc, z2), 'x', r2 - 0.06, 0.015, 48), 'glass')
# ---- laser windows on a raised front boss ----
for (lz, dy) in S['las']:
    b = cyl('lw', (x1 + 0.06, yc + dy, lz), 'x', 0.15, 0.14, 32); boolean(b, cyl('lwh', (x1 + 0.14, yc + dy, lz), 'x', 0.08, 0.1, 24)); P(b, 'body', 0.01)
    P(cyl('lwl', (x1 + 0.09, yc + dy, lz), 'x', 0.08, 0.01, 24), 'lens')
# ---- top caps (battery / adjusters): coin-slot or fluted ----
for i, (cx, cz, cr) in enumerate(S['caps']):
    c = cyl('cap', (cx, y1 + 0.04, cz), 'y', cr, 0.12, 40)
    if i == 0: boolean(c, box('slot', cx - cr * 0.7, cx + cr * 0.7, y1 + 0.06, y1 + 0.2, cz - 0.025, cz + 0.025))
    else: boolean(c, [cyl('g', (cx + (cr + 0.012) * math.cos(2 * math.pi * k / 14), y1 + 0.04, cz + (cr + 0.012) * math.sin(2 * math.pi * k / 14)), 'y', 0.03, 0.3, 8) for k in range(14)])
    P(c, 'knurl' if i else 'screw', 0.01)
# side coin-slot cap (rear left) and an activation button
if S['side']:
    c = cyl('sc', (x0 + 0.5, yc + 0.05, -MZ * (zr + 0.04)), 'z', 0.26, 0.1, 40); boolean(c, box('ss', x0 + 0.32, x0 + 0.68, yc + 0.03, yc + 0.07, *sorted((-MZ * (zr + 0.2), -MZ * (zr + 0.05))))); P(c, 'screw', 0.01)
else:                                                           # DBAL: rotary mode knob on the rear left corner
    k = cyl('rk', (x0 + 0.35, y1 + 0.03, -zr + 0.4), 'y', 0.3, 0.12, 40); boolean(k, box('fin', x0 + 0.1, x0 + 0.6, y1 + 0.05, y1 + 0.1, -zr + 0.36, -zr + 0.44), 'UNION'); P(k, 'knurl', 0.015)
P(cyl('btn', (x0 + 0.05, yc, 0.2), 'x', 0.2, 0.12, 32), 'screw', 0.02)
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.y for o in parts for v in o.data.vertices]; zs = [v.co.z for o in parts for v in o.data.vertices]
print('BMG', VAR, 'L %.2f W %.2f H %.2f' % (max(xs) - min(xs), max(ys) - min(ys), max(zs)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
