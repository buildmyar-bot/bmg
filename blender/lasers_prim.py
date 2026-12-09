"""v25 laser mockups from separate primitives (lasers_def.py specs + blender/lasers/<laser>_fit.json). No fine detail.
Usage: blender -b --python blender/lasers_prim.py -- <le221|le420|dbal> <out.glb> [render_dir]
render_dir: renders each fitted photo camera at the photo's pixel size (<key>.png) plus orthographic oside/ofront/otop (800x600, 220 px/in)."""
import sys, json, math, bpy
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
import lasers_def as D
argv = sys.argv[sys.argv.index('--') + 1:]; LASER, out = argv[0], argv[1]; REN = argv[2] if len(argv) > 2 else None
F = json.load(open(__file__.rsplit('/', 1)[0] + '/lasers/%s_fit.json' % LASER)); P = F['P']
reset(); parts = []
COL = {'dbal': {'body': (0.50, 0.40, 0.27), 'knurl': (0.02, 0.02, 0.025), 'dark': (0.015, 0.015, 0.02)},
       'holo': {'body': (0.09, 0.09, 0.1), 'knurl': (0.06, 0.06, 0.065), 'dark': (0.01, 0.01, 0.012)}}['dbal' if LASER == 'dbal' else 'holo']
MATS = {}
def M(n):
    if n not in MATS: m = material(n, COL[n][:3], 0.3, 0.5); m.diffuse_color = tuple(COL[n]) + (1,); MATS[n] = m
    return MATS[n]
for s in D.FAM[LASER](P):
    if s['kind'] == 'box':
        x0, x1, y0, y1, z0, z1 = s['b']; ob = box(s['name'], x0, x1, y0, y1, z0, z1)
    else:
        a, b = s['c']; t0, t1 = s['t']; tm = (t0 + t1) / 2
        c = {'x': (tm, a, b), 'y': (a, tm, b), 'z': (a, b, tm)}[s['ax']]; ob = cyl(s['name'], c, s['ax'], s['r'], t1 - t0, 48)
    clean(ob)
    if s['bev']: bevel(ob, s['bev'], 2, 35)
    for f in ob.data.polygons: f.use_smooth = True
    ob.data.materials.append(M(s['mat'])); parts.append(ob)
print('BMG', LASER, 'TRIS', sum(tris(p) for p in parts))
export_glb(out, parts)
if REN:
    from mathutils import Vector
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
    sc.render.film_transparent = True
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    def shot(name, az, el, s, tx, ty, W, H):
        a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)))
        cam.location = V(*(d * 30)); cam.rotation_euler = (-cam.location).to_track_quat('-Z', 'Y').to_euler()
        Mx = max(W, H); cam.data.ortho_scale = Mx / s; cam.data.clip_end = 100; cam.data.shift_x = (W / 2 - tx) / Mx; cam.data.shift_y = (ty - H / 2) / Mx
        sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.filepath = REN + '/' + LASER + '_' + name + '.png'; bpy.ops.render.render(write_still=True)
    for k, c in F['cams'].items(): shot(k, c[0], c[1], c[2], c[3], c[4], int(c[5]), int(c[6]))
    for k, (az, el) in {'oside': (90, 0), 'ofront': (0, 0), 'otop': (90, 89.9)}.items(): shot(k, az, el, 200, 400, 300, 800, 600)
