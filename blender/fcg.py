"""v19 AR-15 fire-control groups in Blender. Frame = the app's trigger mount F.trig (lower x 2.95, y -1.2): the lower's pin holes
sit at trigger pin (-0.54, -0.20) and hammer pin (+0.30, +0.12) in this frame (blender/m4e1_lower.py), +x muzzle, +z right.
Side outlines traced from Aero's product photos (left side, assembled trigger + hammer + springs), rotated and scaled so the
two pin centres land on the lower's pin holes (0.899 in apart):
  g2s  Geissele G2S (APRH100361)  -> base for every Geissele trigger (SSA, SSA-E, SSA-E LP, G2S, S3G)
  qms  ALG QMS (APRH101685)       -> base for ALG QMS / ACT and BCM PNT (mil-spec layout)
Widths are approx: hammer/trigger 0.30 in. Materials: body, shoe, steel, spring. No logos or text."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1]
reset()
MATS = {}
def M(ob, name):
    rgb = {'body': (0.08, 0.08, 0.085), 'shoe': (0.08, 0.08, 0.085), 'steel': (0.5, 0.5, 0.52), 'spring': (0.6, 0.6, 0.62)}[name]
    if name not in MATS: MATS[name] = material(name, rgb, 0.6, 0.45)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=1, ang=35):
    clean(ob)
    if bev: bevel(ob, bev, segs, ang)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
d = json.load(open(__file__.rsplit('/', 1)[0] + '/fcg/%s.json' % VAR))
TP, HP = (-0.54, -0.20), (0.30, 0.12)
Y_SHOE = -0.52                       # below this the trigger bow (shoe) hangs out of the lower
body = prism('fcg', d['outer'], -0.15, 0.15)
for k, h in enumerate(d['holes']): boolean(body, prism('h%d' % k, h, -1, 1))
shoe = prism('shoe', d['outer'], -0.15, 0.15)
boolean(shoe, box('sb', -3, 3, -3, Y_SHOE, -1, 1), 'INTERSECT')
boolean(body, box('bb', -3, 3, Y_SHOE, 3, -1, 1), 'INTERSECT')
P(body, 'body', 0.015); P(shoe, 'shoe', 0.02)
for c in (TP, HP):
    P(cyl('pin', (c[0], c[1], 0), 'z', 0.077, 0.95, 16), 'steel', 0.01)
    for z in (-0.2, 0.2): P(cyl('coil', (c[0], c[1], z), 'z', 0.12, 0.1, 20), 'spring', 0.01)
print('TRIS', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
