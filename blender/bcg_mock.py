"""v19 AR-15 M16-profile bolt carrier group in Blender, app frame of bcg(): x = 0 at the bolt face, carrier behind it (-x),
y = 0 on the bore axis, +z right. Side outline traced from Aero's no-logo phosphate BCG photo (APRH100399C, right side,
blender/bcg/aero_bcg_side.json), scaled 117.4 px/in from the visible bolt shoulder (0.528 in, measured by a buyer of a
mil-spec bolt). That gives a 6.98 in carrier and 0.95 in carrier OD (approx: the same buyer measured a 6.675 in carrier).
Round parts are a cylinder intersected with the traced side outline. Materials: carrier, bolt, key (mapped to finishes
per brand in models.js). No logos or text."""
import sys, math, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'm16'
reset()
MATS = {}
def M(ob, name):
    rgb = {'carrier': (0.08, 0.08, 0.085), 'bolt': (0.1, 0.1, 0.1), 'key': (0.3, 0.3, 0.3), 'hole': (0.01, 0.01, 0.01)}[name]
    if name not in MATS: MATS[name] = material(name, rgb, 0.6, 0.45)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=2, ang=35):
    clean(ob)
    if bev: bevel(ob, bev, segs, ang)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
T = json.load(open(__file__.rsplit('/', 1)[0] + '/bcg/aero_bcg_side.json'))['outer']
def clipx(poly, x0, x1):
    def half(poly, a, c):
        f = lambda p: a * p[0] + c; o = []
        for i in range(len(poly)):
            p, q = poly[i - 1], poly[i]; fp, fq = f(p), f(q)
            if fq >= 0:
                if fp < 0: t = fp / (fp - fq); o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
                o.append(q)
            elif fp >= 0: t = fp / (fp - fq); o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        return o
    return half(half(poly, 1, -x0), -1, x1)
XC0, XC1 = -7.82, -0.83        # carrier rear / front face (traced)
XK0, XK1 = -2.62, -1.08         # gas key along the top (traced hump)
R = 0.477                       # carrier radius (rear full-diameter section)
# carrier: round bar intersected with the side outline (gives the slimmer mid section and the front nose)
car = cyl('car', ((XC0 + XC1) / 2, 0, 0), 'x', R, XC1 - XC0, 48)
boolean(car, prism('so', clipx(T, XC0 - 0.01, XC1), -0.6, 0.6), 'INTERSECT')
# forward-assist serrations: a row of notches on the right side of the slim section
cuts = [box('n%d' % i, -6.75 + i * 0.118, -6.75 + i * 0.118 + 0.05, -0.2, -0.08, 0.3, 0.7) for i in range(22)]
# v27 mockup: forward-assist serrations as angled teeth (parallelogram notches) instead of straight slots
for c in cuts: bpy.data.objects.remove(c)
cuts = []
for i in range(24):
    x = -6.6 + i * 0.125
    cuts.append(prism('t%d' % i, [(x, -0.22), (x + 0.07, -0.22), (x + 0.13, -0.06), (x + 0.06, -0.06)], 0.38, 0.8))
# right-side vent flat ahead of the serrations, with the two gas vent holes (photo)
cuts.append(prism('flat', rrect(-2.66, -1.5, 0.02, 0.62, 0.12, 4), 0.36, 0.8))
cuts += [cyl('v1', (-1.72, 0.32, 0.5), 'z', 0.06, 0.6, 16), cyl('v2', (-1.72, 0.02, 0.5), 'z', 0.06, 0.6, 16)]   # v27 mockup: stacked vertically, toward the front of the flat (Aero photo)
boolean(car, join(cuts[:-3])); boolean(car, cuts[-3:])
P(car, 'carrier', 0.02, 2, 35)
# gas key: traced top hump, 0.32 in wide (approx), with two screw heads
key = prism('key', clipx(T, XK0, XK1), -0.16, 0.16)
boolean(key, box('kb', XK0 - 1, XK1 + 1, R - 0.12, 2, -1, 1), 'INTERSECT')
P(key, 'key', 0.015)
for x in (-2.15, -1.6):
    P(cyl('sc', (x, 0.93, 0.0), 'y', 0.085, 0.04, 16), 'key', 0.01)
# bolt: shoulder (0.528 in) from the carrier nose to the lug ring, 7 lugs + extractor, face at x = 0
P(lathe_x('bolt', [(XC1 - 0.4, 0), (XC1 - 0.4, 0.264), (-0.22, 0.264), (-0.2, 0.3), (-0.02, 0.3), (0, 0.27), (0, 0)], 32), 'bolt', 0.0)
lugs = []
for i in range(7):
    a = 2 * math.pi * (i + 0.5) / 7
    lg = box('lg', -0.21, -0.01, 0.27, 0.37, -0.085, 0.085)
    from mathutils import Matrix
    lg.data.transform(Matrix.Rotation(a, 4, 'X')); lugs.append(lg)
P(join(lugs), 'bolt', 0.01)
P(box('ext', -0.62, -0.02, 0.2, 0.33, -0.07, 0.07), 'bolt', 0.01)   # extractor on top
print('TRIS', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)

if len(argv) > 2:   # v27 mockup sheet: orthographic right side + 3/4, light grey
    REN = argv[2]
    parts = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in parts: o.color = (0.6, 0.6, 0.62, 1)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    from mathutils import Vector
    xs = [v.co.x for o in parts for v in o.data.vertices]; xc = (min(xs) + max(xs)) / 2
    def shot(n, az, el, W, H, osc):
        a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)))
        cam.location = V(xc, 0.2, 0) + V(*d) * 30; cam.rotation_euler = (V(xc, 0.2, 0) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = osc; cam.data.clip_end = 100; sc.render.resolution_x = W; sc.render.resolution_y = H
        sc.render.filepath = REN + '/bcg_' + n + '.png'; bpy.ops.render.render(write_still=True)
    shot('right', 90, 0, 1100, 420, 8.2); shot('q', 55, 22, 1100, 520, 8.2)
