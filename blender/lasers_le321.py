"""v24 Holosun LE321 rough mockup from separate primitives (squared housing, two front tubes with bezel rings, top/side turrets as
cylinders, rear knob, QD mount block + lever block). Dims come from blender/lasers/le321_fit.json: a silhouette fit (le321_fit.py) of
the primitives against four Holosun gallery photos (3/4 front +z, front -z, rear -z, rear +z), constrained to 3.7 x 2.24 x 1.46 in
(approx). Frame: x +muzzle, y 0 = housing bottom (mount below, negative), +z right. No fine detail.
Usage: blender -b --python blender/lasers_le321.py -- <out.glb> [render_dir]   (render_dir: renders the matched photo views)"""
import sys, json, math, bpy
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; REN = argv[1] if len(argv) > 1 else None
F = json.load(open(__file__.rsplit('/', 1)[0] + '/lasers/le321_fit.json')); P = F['P']
reset(); parts = []
mat = material('body', (0.035, 0.035, 0.04), 0.3, 0.5); mat2 = material('dark', (0.025, 0.025, 0.03), 0.2, 0.6)
mat.diffuse_color = (0.09, 0.09, 0.1, 1); mat2.diffuse_color = (0.01, 0.01, 0.012, 1)
def add(ob, m=mat, bev=0.035):
    clean(ob)
    if bev: bevel(ob, bev, 2, 35)
    for f in ob.data.polygons: f.use_smooth = True
    ob.data.materials.append(m); parts.append(ob); return ob
add(box('house', P['hx0'], P['hx1'], 0, P['hy1'], P['hz0'], P['hz1']), bev=0.07)
add(box('lobeB', P['hx1'] - 0.1, P['lbx'], 0.1, P['lby'], P['hz0'], P['lbz']), bev=0.06)
add(box('bridge', P['hx1'] - 0.3, P['hx1'] + 0.9, 0.2, 0.95, P['bCz'], P['aCz']), bev=0.03)
for t in 'AB':
    cz, cy, r, xf = P[t.lower() + 'Cz'], P[t.lower() + 'Cy'], P[t.lower() + 'R'], P[t.lower() + 'Xf']
    x0 = P['hx1'] - 0.3
    add(cyl('tube' + t, ((x0 + xf - 0.22) / 2, cy, cz), 'x', r, xf - 0.22 - x0, 48))
    add(cyl('bez' + t, (xf - 0.125, cy, cz), 'x', r + 0.07, 0.25, 48), bev=0.025)
    add(cyl('lens' + t, (xf + 0.002, cy, cz), 'x', r - 0.1, 0.02, 40), m=mat2, bev=0)
add(cyl('coin', (P['cx'], (P['hy1'] - 0.1 + 1.46) / 2, P['cz']), 'y', 0.3, 1.46 - P['hy1'] + 0.1, 40))
add(cyl('btn', (P['bx'], (P['hy1'] - 0.1 + 1.42) / 2, P['bz']), 'y', 0.3, 1.42 - P['hy1'] + 0.1, 40))
add(cyl('cap', (P['sx'], P['sy'], P['hz1'] + 0.01), 'z', 0.28, 0.22, 40))
add(cyl('knob', ((P['kx0'] + P['hx0'] + 0.1) / 2, P['ky'], P['kz']), 'x', P['kr'], P['hx0'] + 0.1 - P['kx0'], 40))
add(box('mount', P['mx0'], P['mx1'], P['my0'], 0.02, -P['mz'], P['mz']), bev=0.03)
add(box('lever', P['lx0'], P['lx1'], P['ly0'], P['ly1'], P['lz0'], P['lz1']), bev=0.03)
print('BMG TRIS', sum(tris(p) for p in parts))
export_glb(out, parts)
if REN:
    from mathutils import Vector
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.studio_light = 'rim.sl' if False else sh.studio_light; sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
    sc.render.film_transparent = True
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    def shot(name, az, el, s, tx, ty, W, H):
        a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)))
        cam.location = V(*(d * 30)); cam.rotation_euler = (-cam.location).to_track_quat('-Z', 'Y').to_euler()
        M = max(W, H); cam.data.ortho_scale = M / s; cam.data.clip_end = 100; cam.data.shift_x = (W / 2 - tx) / M; cam.data.shift_y = (ty - H / 2) / M
        sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.filepath = REN + '/' + name + '.png'; bpy.ops.render.render(write_still=True)
    for k, (W, H) in {'main': (1300, 1200), 'f1': (1000, 1000), 'r3': (1000, 1000), 'r4': (1000, 1000)}.items():
        c = F['cams'][k]; shot(k, c[0], c[1], c[2], c[3], c[4], W, H)
    # model-only orthographic side / front / top, 220 px per inch, centred on the housing
    for k, (az, el) in {'oside': (90, 0), 'ofront': (0, 0), 'otop': (90, 89.9)}.items():
        shot(k, az, el, 220, 400, 300, 800, 600)
