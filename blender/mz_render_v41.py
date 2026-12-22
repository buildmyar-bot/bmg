"""Render muzzle-device GLBs (or dumped 'before' JSON meshes) from fixed orthographic views.
blender -b --python blender/mz_render_v41.py -- <in.glb|in.json> <outPrefix> [views]
views: side (from -z, muzzle to the right), q (front-right 3/4), rearq, front (end-on from the muzzle), bottom, top"""
import bpy, sys, json
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; src, pre = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.endswith('.json'):
    COL = {'hole': (0.004, 0.004, 0.004), 'phosphate': (0.05, 0.05, 0.052), 'nitride': (0.035, 0.036, 0.04), 'dlc': (0.03, 0.03, 0.033)}
    for k, m in enumerate(json.load(open(src))):
        v = m['v']; verts = [(v[i], -v[i + 2], v[i + 1]) for i in range(0, len(v), 3)]
        faces = [(i, i + 1, i + 2) for i in range(0, len(verts), 3)]
        me = bpy.data.meshes.new('m'); me.from_pydata(verts, [], faces); me.update()
        ob = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(ob)
        mat = bpy.data.materials.new(m['mat'] or 'x'); mat.use_nodes = True
        b = mat.node_tree.nodes['Principled BSDF']; c = COL.get(m['mat'], (0.04, 0.04, 0.043))
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = 0.0 if m['mat'] == 'hole' else 0.25
        b.inputs['Roughness'].default_value = 0.55
        me.materials.append(mat)
        for p in me.polygons: p.use_smooth = True
else:
    bpy.ops.import_scene.gltf(filepath=src)
obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mn = Vector((1e9,) * 3); mx = -mn
for o in obs:
    for c in o.bound_box: w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
ctr = (mn + mx) / 2; size = max(mx - mn)
print('BBOX', tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx))
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 900, 600
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.92, 0.93, 0.94, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
for loc, e in [((3, -6, 8), 400), ((-6, 6, 4), 200), ((6, 8, 2), 150), ((0, 0, -8), 60), ((8, -2, 1), 200)]:
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.size = 6; o = bpy.data.objects.new('l', L); sc.collection.objects.link(o)
    o.location = ctr + Vector(loc); o.rotation_euler = (ctr - o.location).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 3.3
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
# Blender axes: X = model x, Y = -model z, Z = model y
views = {'side': (0, -1, 0), 'q': (0.75, -1, 0.5), 'rearq': (-0.8, -1, 0.45), 'front': (1, -0.12, 0.10),
         'bottom': (0.0, 0.02, -1), 'top': (0, 0.02, 1), 'left': (0, 1, 0)}
for n in (a[2].split(',') if len(a) > 2 else ['side', 'q', 'front']):
    d = Vector(views[n]).normalized(); co.location = ctr + d * 20
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y' if abs(d.z) < 0.9 else 'X').to_euler()
    sc.render.filepath = f'{pre}-{n}.png'; bpy.ops.render.render(write_still=True)
