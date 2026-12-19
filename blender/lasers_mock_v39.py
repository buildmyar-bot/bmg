"""v39 ROUGH laser mockups: Holosun LE321-GR, LE221-GR, LE420-GR, Steiner DBAL-I2. Not wired into the app.
Silhouette + major sub-shapes only: the v24b/v25 fitted primitives (blender/lasers_def.py + blender/lasers/*_fit.json, published L x W x H)
fused into one smooth moulded housing (voxel remesh + smoothing), with plain emitter bezels + recessed lenses, top turrets, side battery
cap, rear knob, QD mount block + lever. No knurl, slots, flip covers, screws or text (detail pass). No logos.
Frame: x +muzzle, centred; y = 0 at the rail top (mount shifted up so the clamp jaws sit 0.14 below it, as lasers.py); +z right.
Usage: blender -b --python blender/lasers_mock_v39.py -- <out.glb> <le321|le221|le420|dbal>"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
import lasers_def as D
argv = sys.argv[sys.argv.index('--') + 1:]; out, LASER = argv[0], argv[1]
P = D.params(LASER)
if LASER == 'dbal':
    # v3 (Chad): battery cap sits back behind both emitter tubes and clear of them.
    # front ends (past housing front hx1): left laser tube 0.278, battery cap 0.606 -> 0.13, illuminator 0.722
    P['pCp'] = 0.13
    # lateral: fitted cap overlapped the illuminator (centre dist 0.682 < radii 0.396 + 0.464). Shrink cap radius
    # 0.396 -> 0.33, move cap 0.05 toward the left laser tube, move illuminator 0.10 outward (-z).
    import math as _m
    _dy, _dz = P['pLy'] - P['pCy'], P['pLz'] - P['pCz']; _n = _m.hypot(_dy, _dz)
    P['pCy'] += 0.05 * _dy / _n; P['pCz'] += 0.05 * _dz / _n
    P['pCr'] = 0.33
    P['pRz'] -= 0.10
reset()
tan = LASER == 'dbal'
COL = {'body': (0.50, 0.40, 0.27) if tan else (0.06, 0.06, 0.065), 'dark': (0.03, 0.03, 0.035), 'lens': (0.05, 0.07, 0.12),
       'glass': (0.55, 0.62, 0.7), 'mount': (0.05, 0.05, 0.055)}
MATS = {}
def M(n):
    if n not in MATS: MATS[n] = material(n, COL[n], 0.3, 0.45)
    return MATS[n]
parts = []
def tube_groove(cy, cz, r, xf):
    import bmesh
    g = cyl('grv', (xf - 0.012, cy, cz), 'x', r - 0.05, 0.05, 64)
    boolean(g, cyl('grv_in', (xf - 0.012, cy, cz), 'x', r - 0.10, 0.08, 64))
    return g
def P_(ob, m):
    clean(ob)
    for f in ob.data.polygons: f.use_smooth = True
    ob.data.materials.clear(); ob.data.materials.append(M(m)); parts.append(ob); return ob

specs = D.FAM[LASER](P)
fuse, keep = [], []
for s in specs:
    n = s['name']
    if s['kind'] == 'box':
        x0, x1, y0, y1, z0, z1 = s['b']; ob = box(n, x0, x1, y0, y1, z0, z1)
    else:
        a, b = s['c']; t0, t1 = s['t']; tm = (t0 + t1) / 2
        c = {'x': (tm, a, b), 'y': (a, tm, b), 'z': (a, b, tm)}[s['ax']]
        ob = cyl(n, c, s['ax'], s['r'], t1 - t0, 64)
    clean(ob)
    if s['bev'] and not n.startswith('lens'): bevel(ob, min(s['bev'], 0.05), 3, 35)
    if n.startswith('lens'):
        keep.append((ob, s))
    elif n.startswith('mnt'):
        keep.append((ob, s))
    else:
        fuse.append(ob)
if LASER == 'dbal':
    # DBAL-I2 is a machined slab with crisp steps: exact boolean union of the fitted primitives, then small edge bevels
    import bpy
    body = fuse[0]
    for o in fuse[1:]:
        m = body.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.object = o; m.solver = 'EXACT'
        bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(o)
    clean(body)
else:
    body = join(fuse); apply_all(body)
if LASER == 'dbal':
    bevel(body, 0.025, 3, 30); apply_all(body); clean(body)
else:
    organic(body, 0.022, 10, 0.9, 0.6); apply_all(body)
P_(body, 'body')

# lenses: dark recessed discs just inside each bezel front, plus a thin glass face
for ob, s in keep:
    n = s['name']
    if n.startswith('lens'):
        bpy_remove = ob
        a, b = s['c']; t0, t1 = s['t']
        import bpy
        bpy.data.objects.remove(ob)
        r = s['r']
        P_(cyl('lensdk', (t1 - 0.07, a, b), 'x', r, 0.02, 64), 'lens')
        continue
    if n == 'mnt' or n == 'mntlever':
        bevel(ob, 0.03, 3, 35); P_(ob, 'mount')

# Holosun emitter fronts: recess the lens behind the bezel lip (bezel ring is the last 0.25 in of the tube)
if LASER != 'dbal':
    for t in 'AB':
        cy, cz, r, xf = P[t.lower() + 'Cy'], P[t.lower() + 'Cz'], P[t.lower() + 'R'], P[t.lower() + 'Xf']
        # cut a shallow recess into the bezel face
        boolean(body, cyl('rec', (xf - 0.03, cy, cz), 'x', r - 0.06, 0.1, 64))
        P_(cyl('lens', (xf - 0.065, cy, cz), 'x', r - 0.07, 0.015, 64), 'lens')
        P_(cyl('glass', (xf - 0.035, cy, cz), 'x', r - 0.07, 0.01, 64), 'glass')
else:
    # DBAL-I2 front (manual Fig 2-1): IR POINT exit port (portL), CR123A battery cap (portC, solid, not a lens), IR ILLUM exit port (portR)
    for nm in 'LR':
        cy, cz, r = P['p%sy' % nm], P['p%sz' % nm], P['p%sr' % nm]; xf = P['hx1'] + P['p%sp' % nm]
        boolean(body, cyl('rec', (xf - 0.02, cy, cz), 'x', r - 0.07, 0.1, 64))
        P_(cyl('lens', (xf - 0.055, cy, cz), 'x', r - 0.08, 0.015, 64), 'lens')
    cy, cz, r = P['pCy'], P['pCz'], P['pCr']; xf = P['hx1'] + P['pCp']
    # solid battery cap: shallow ring groove near the rim + coin slot across the face (major shapes only, no knurl)
    boolean(body, tube_groove(cy, cz, r, xf))
    boolean(body, box('slot', xf - 0.035, xf + 0.05, cy - 0.035, cy + 0.035, cz - r * 0.62, cz + r * 0.62))

# shift so y = 0 is the rail top: mount bottom -> -0.14
ymin = min(v.co.z for o in parts for v in o.data.vertices)
dy = -0.14 - ymin
import bpy
for o in parts:
    for v in o.data.vertices: v.co.z += dy
xs = [v.co.x for o in parts for v in o.data.vertices]; cx = (min(xs) + max(xs)) / 2
for o in parts:
    for v in o.data.vertices: v.co.x -= cx
zs = [v.co.z for o in parts for v in o.data.vertices]; ys = [-v.co.y for o in parts for v in o.data.vertices]
print('BMG', LASER, 'L %.3f  H(top..mount) %.3f  W %.3f' % (max(xs) - min(xs), max(zs) - min(zs), max(ys) - min(ys)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
