"""v21 safety selectors in Blender, app frame of selector(): origin on the selector axis, levers on the receiver faces at z = -/+0.5,
pointing forward (+x, SAFE). Lever lengths follow the existing catalog figures (left/right reach from the axis, approx); outlines from
the makers' photos (Radian Talon, BAD-ASS ELITE, FCD SF-50Q / SF-90). Materials: body. No logos or text."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'talon'
reset()
MATS = {}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, (0.07, 0.07, 0.075), 0.5, 0.45)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat='body', bev=0.0, segs=2):
    clean(ob)
    if bev: bevel(ob, bev, segs, 35)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
V_ = {'talon': dict(L=0.72, R=0.5, w=0.22, drop=0.0, tex='serr'),
      'bad':   dict(L=0.78, R=0.55, w=0.24, drop=0.0, tex='channel'),
      'sf50':  dict(L=0.65, R=0, w=0.24, drop=-0.14, tex='serr'),
      'sf90':  dict(L=0.7, R=0, w=0.2, drop=0.0, tex='serr')}[VAR]
def lever(side, ln, w, t=0.09):
    zf = side * 0.5; z0, z1 = (zf, zf + side * t) if side > 0 else (zf - t, zf)
    z0, z1 = min(z0, z1), max(z0, z1)
    hub = cyl('hub', (0, 0, (z0 + z1) / 2 + side * 0.01), 'z', 0.2, t + 0.04, 40)
    d = V_['drop'] if side < 0 else 0.0
    tw = w * 0.85                                               # tip slightly narrower than the root
    pts = [(-0.05, -w / 2 - 0.02), (0.2, -w / 2 + d * 0.5), (ln, -tw / 2 + d), (ln, tw / 2 + d), (0.2, w / 2 + d * 0.5), (-0.05, w / 2 + 0.02)]
    arm = prism('arm', rounded_poly(pts, [0.05, 0.1, tw / 2 - 0.02, tw / 2 - 0.02, 0.1, 0.05], 6), z0, z1)
    boolean(hub, arm, 'UNION')
    zo = z1 if side > 0 else z0                                 # outer face
    tex = V_['tex']
    if tex == 'channel' and side < 0:                           # BAD: long open channel down the lever (fibre-optic slot)
        boolean(hub, prism('ch', rounded_poly([(0.22, -0.035 + d), (ln - 0.08, -0.035 + d), (ln - 0.08, 0.035 + d), (0.22, 0.035 + d)], 0.03, 3), zo - 0.05, zo + 0.05))
    else:                                                       # cross serrations / scallops on the thumb pad, 0.025 deep
        n = 4 if tex == 'scallop' else 6
        for k in range(n):
            x = ln - 0.08 - k * (0.07 if tex == 'scallop' else 0.05)
            if tex == 'scallop': c = cyl('sc', (x, d, zo), 'y', 0.03, w + 0.2, 10)
            else:                                               # FCD: longitudinal grooves along the thumb pad
                if k > 2: continue
                yy = d + (k - 1) * tw * 0.28; c = prism('sr', rounded_poly([(0.3, yy - 0.014), (ln - 0.08, yy - 0.014), (ln - 0.08, yy + 0.014), (0.3, yy + 0.014)], 0.012, 2), zo - 0.025, zo + 0.025)
            boolean(hub, c)
    boolean(hub, cyl('bore', (0, 0, zo), 'z', 0.06, 0.06, 16))   # lever screw hole
    P(hub, 'body', 0.012)
    sc = cyl('scr', (0, 0, zo - side * 0.02), 'z', 0.055, 0.03, 16); P(sc)
lever(-1, V_['L'], V_['w'])
if V_['R']: lever(1, V_['R'], V_['w'] * 0.9)
else: P(cyl('cap', (0, 0, 0.52), 'z', 0.18, 0.06, 40), 'body', 0.012)   # single-sided: plain drum end on the right
print('BMG', VAR, 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
