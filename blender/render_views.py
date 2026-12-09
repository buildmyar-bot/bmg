"""Quick turntable check of a GLB in Blender (Cycles CPU). blender -b --python blender/render_views.py -- in.glb outPrefix
Writes <outPrefix>-{left,right,3q,rear3q,bottom}.png on a light studio background."""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; src, pre = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mn = Vector((1e9,) * 3); mx = -mn
for o in obs:
    for c in o.bound_box: w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
ctr = (mn + mx) / 2; size = max(mx - mn)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1000, 630
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.91, 0.93, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
for loc, e in [((3, -6, 8), 400), ((-6, 6, 4), 200), ((6, 8, 2), 150), ((0, 0, -8), 60)]:
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.size = 6; o = bpy.data.objects.new('l', L); sc.collection.objects.link(o)
    o.location = ctr + Vector(loc); o.rotation_euler = (ctr - o.location).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = size * 1.12
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
views = {'left': (0, 1, 0), 'right': (0, -1, 0), '3q': (-0.8, -1, 0.55), 'rear3q': (-1, 0.7, 0.6), 'bottom': (0.0, 0.05, -1), 'top': (0, 0.05, 1)}
for n in (a[2].split(',') if len(a) > 2 else views):
    d = Vector(views[n]).normalized(); co.location = ctr + d * 20
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y' if abs(d.z) < 0.9 else 'X').to_euler()
    sc.render.filepath = f'{pre}-{n}.png'; bpy.ops.render.render(write_still=True)
