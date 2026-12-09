"""v21 foregrips / hand stops in Blender, app frame of grip2(): origin on the handguard bottom face, x along the bore (+ muzzle),
-y down, +z right. Side outlines from the makers' product photos; published sizes: Magpul MVG length 3.0 in (magpul.com),
Arisaka Hand Stop 1.4 L x 1.3 H x 0.625 W in, Arisaka Vertical Grip 2.5 H x 1.3 W in (arisakadefense.com). The rest (AFG, Magpul
hand stop, BCM VG Mod 3 and KAG) are sized from photos against the M-LOK slot pitch: approx. Materials: body, base. No logos or text."""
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
def P(ob, mat, bev=0.0, segs=2):
    clean(ob)
    if bev: bevel(ob, bev, segs, 35)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
T = 0.02    # body top sits just under the handguard face (M-LOK T-nuts hidden inside)
D = {  # prof (x, y) side outline, radii, w top / w bottom (front-view taper), texture
 'afg': dict(prof=[(-1.45, -T), (1.35, -T), (1.35, -0.25), (1.2, -0.75), (1.02, -1.08), (0.8, -1.02), (0.55, -0.72), (-0.6, -0.42), (-1.45, -0.3)], rad=[0.05, 0.05, 0.25, 0.2, 0.12, 0.15, 0.3, 0.6, 0.12], w=(1.05, 0.8), tex='flutes'),
 'kag': dict(prof=[(-1.35, -T), (1.35, -T), (1.35, -0.25), (1.12, -0.85), (0.88, -0.98), (0.66, -0.8), (-1.35, -0.3)], rad=[0.04, 0.04, 0.12, 0.12, 0.15, 0.2, 0.1], w=(0.95, 0.75), tex='serr'),
 'hs':  dict(prof=[(-0.85, -T), (0.85, -T), (0.85, -0.22), (0.66, -0.74), (0.45, -0.82), (0.25, -0.6), (-0.85, -0.22)], rad=[0.04, 0.04, 0.1, 0.1, 0.12, 0.18, 0.08], w=(0.8, 0.62), tex='serr'),
 'ahs': dict(prof=[(-0.7, -T), (0.7, -T), (0.7, -0.2), (0.62, -1.1), (0.4, -1.3), (0.12, -1.18), (0.22, -0.95), (0.3, -0.45), (-0.7, -0.2)], rad=[0.03, 0.03, 0.1, 0.18, 0.12, 0.1, 0.2, 0.3, 0.08], w=(0.625, 0.625), tex='hole'),
 'mvg': dict(prof=[(-0.65, -T), (0.65, -T), (0.6, -0.55), (0.72, -2.8), (0.58, -3.0), (-0.6, -3.0), (-0.72, -2.8), (-0.6, -0.55)], rad=[0.05, 0.05, 0.4, 0.15, 0.12, 0.12, 0.15, 0.4], w=(1.1, 1.0), tex='dimple'),
 'vg3': dict(prof=[(-0.62, -T), (0.62, -T), (0.56, -0.35), (0.58, -2.05), (0.45, -2.2), (-0.48, -2.2), (-0.6, -2.05), (-0.56, -0.35)], rad=[0.05, 0.05, 0.2, 0.12, 0.12, 0.12, 0.12, 0.2], w=(1.05, 0.98), tex='panel'),
}
if VAR == 'avg':                                                # Arisaka VG: round body, 2.5 in tall, 1.3 in across, ring grooves
    R = 0.65; H = 2.5
    b = cyl('vg', (0, -H / 2, 0), 'y', R, H - T, 48)
    boolean(b, xprism('saddle', [(-1, -T + 0.01), (1, -T + 0.01), (1, 0.5), (-1, 0.5)], -1, 1))
    boolean(b, prism('vtop', [(-1, -T), (-0.35, -T), (-1, -0.6)], -1, 1)); boolean(b, prism('vtop2', [(1, -T), (0.35, -T), (1, -0.6)], -1, 1))  # fore/aft chamfers at the top
    for k in range(5):
        y = -1.0 - k * 0.3
        g = cyl('g', (0, y, 0), 'y', R + 0.1, 0.11, 48); boolean(g, cyl('gi', (0, y, 0), 'y', R - 0.07, 0.2, 48)); boolean(b, g)
    P(b, 'body', 0.03)
else:
    d = D[VAR]; w0, w1 = d['w']; ymin = min(y for _, y in d['prof'])
    b = prism('fg', rounded_poly(d['prof'], d['rad'], 5), -w0 / 2, w0 / 2)
    sec = [(-w0 / 2, 0.1), (w0 / 2, 0.1), (w0 / 2, -0.15), (w1 / 2, ymin - 0.05), (-w1 / 2, ymin - 0.05), (-w0 / 2, -0.15)]
    if VAR == 'mvg':                                            # MVG: flared top, waisted middle, swelled bottom (front view)
        sec = rounded_poly([(-0.55, 0.1), (0.55, 0.1), (0.55, -0.3), (0.43, -1.3), (0.5, -2.6), (0.47, -3.1), (-0.47, -3.1), (-0.5, -2.6), (-0.43, -1.3), (-0.55, -0.3)], [0, 0, 0.1, 0.6, 0.4, 0, 0, 0.4, 0.6, 0.1], 5)
    boolean(b, xprism('tap', sec, -3, 3), 'INTERSECT')
    t = d['tex']; x0 = min(x for x, _ in d['prof']); x1 = max(x for x, _ in d['prof'])
    if t == 'flutes':                                           # AFG: three deep side flutes along the ramp, both sides
        for s in (1, -1):
            for k in range(3):
                y = -0.2 - k * 0.17; xa = x0 + 0.35 + k * 0.3
                xb_, yb_ = 0.95 - k * 0.08, y - 0.38 - k * 0.05
                c = prism('fl', rounded_poly([(xa, y), (xb_, yb_), (xb_, yb_ - 0.09), (xa, y - 0.09)], 0.03, 2), *((w0 / 2 - 0.22, 1) if s > 0 else (-1, -(w0 / 2 - 0.22))))
                boolean(b, c)
    if t in ('serr', 'flutes'):                                 # cross serrations on the rear underside
        cs = [box('sr', x0 + 0.25 + k * 0.12, x0 + 0.29 + k * 0.12, -0.6, -0.2 - 0.03 * k if t == 'serr' else -0.3, -1, 1) for k in range(7 if t == 'serr' else 0)]
        for c in cs: boolean(b, c)
    if t == 'serr':                                             # KAG / hand stop: deep side pocket in the front leg, both sides
        fx = [x for x, _ in d['prof']][3]; fy = ymin
        for s_ in (1, -1):
            boolean(b, prism('sp', rounded_poly([(fx - 0.55, -0.3), (fx - 0.05, -0.3), (fx - 0.12, fy + 0.22), (fx - 0.3, fy + 0.25)], 0.08, 4),
                             *((w1 / 2 - 0.08, 1) if s_ > 0 else (-1, -(w1 / 2 - 0.08)))))
    if t == 'hole':                                             # Arisaka: lightening holes through the top flange
        for hx in (-0.45, -0.2, 0.05): boolean(b, cyl('h', (hx, -0.1, 0), 'y', 0.07, 0.5, 16))
    if t in ('dimple', 'panel'):
        for s in (1, -1):                                       # side panel recess 0.05 deep
            zz = s * (w1 / 2 + 0.03)
            pn = prism('pn', rounded_poly([(-0.42, -0.6), (0.42, -0.6), (0.48, ymin + 0.3), (-0.48, ymin + 0.3)], 0.12, 4), zz - 0.08 if s > 0 else zz - 0.12, zz + 0.12 if s > 0 else zz + 0.08)
            boolean(b, pn)
        if t == 'dimple':                                       # MVG: dimple grid on the front and back faces
            cs = []
            for j in range(9):
                for i in range(3):
                    y = -0.9 - j * 0.22; z = (i - 1) * 0.28 + (0.14 if j % 2 else 0)
                    if abs(z) > 0.42: continue
                    for xe in (0.72, -0.72): cs.append(cyl('dm', (xe, y, z), 'x', 0.06, 0.16, 10))
            boolean(b, join(cs))
        else:                                                   # VG Mod 3: vertical serrations on the front and back edges
            for xe in (0.6, -0.6):
                for k in range(9):
                    boolean(b, box('vs', xe - 0.1, xe + 0.1, -2.0, -0.45, -0.3 + k * 0.075, -0.27 + k * 0.075))
    P(b, 'body', 0.03)
# M-LOK base plate shadow line (0.02 proud strip along the top)
P(box('bp', -0.5, 0.5, -T, 0.0, -0.28, 0.28), 'base')
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.z for o in parts for v in o.data.vertices]; zs = [v.co.y for o in parts for v in o.data.vertices]
print('BMG', VAR, 'L %.2f H %.2f W %.2f' % (max(xs) - min(xs), -min(ys), max(zs) - min(zs)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
