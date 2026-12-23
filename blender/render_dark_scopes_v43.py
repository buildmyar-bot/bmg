import bpy, sys, math
from mathutils import Vector
# usage: -- glb out.png dx dy dz W H dark|grey [close=cx,cy,cz,s]
a = sys.argv[sys.argv.index('--') + 1:]
glb, out = a[0], a[1]
d = [float(v) for v in a[2:5]]
W, H = int(a[5]), int(a[6])
mode = a[7]
close = None
for s in a[8:]:
    if s.startswith('close='): close = [float(v) for v in s[6:].split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in obs:
    for m in o.data.materials:
        b = m.node_tree.nodes.get('Principled BSDF')
        if m.name in ('glass', 'lensCoat'): continue
        if mode == 'grey':
            b.inputs['Base Color'].default_value = (0.32, 0.33, 0.35, 1)
        else:
            c = b.inputs['Base Color'].default_value
            b.inputs['Base Color'].default_value = (c[0]*0.45, c[1]*0.45, c[2]*0.45, 1)
pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (mn + mx) * 0.5; span = max(mx - mn)
def MV(x, y, z): return Vector((x, -z, y))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 64
sc.render.resolution_x = W; sc.render.resolution_y = H
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.85, 0.86, 0.88, 1); bg.inputs[1].default_value = 0.55
def light(name, loc, e, size):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = e; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo)
    lo.location = ctr + MV(*loc) * span
    lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z', 'Y').to_euler()
k = 2.2 if mode == 'dark' else 1.0
light('KL', (0.6, 2.4, -2.2), 90 * span * span * k, 3.2 * span)
light('KR', (-0.8, 1.8, 2.4), 55 * span * span * k, 3.2 * span)
light('T', (0.0, 3.0, 0.2), 45 * span * span * k, 3.5 * span)
light('B', (0.0, -2.5, -1.0), 15 * span * span * k, 3.5 * span)
cd = bpy.data.cameras.new('Cam'); cd.type = 'ORTHO'
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
v = MV(*d).normalized()
c0 = MV(*close[:3]) if close else ctr
cam.location = c0 + v * span * 3.0
cam.rotation_euler = (c0 - cam.location).to_track_quat('-Z', 'Y').to_euler()
bpy.context.view_layer.update()
if close: cd.ortho_scale = close[3]
else:
    m = cam.matrix_world.inverted(); q = [m @ p for p in pts]
    ww = max(p.x for p in q) - min(p.x for p in q); hh = max(p.y for p in q) - min(p.y for p in q)
    cd.ortho_scale = max(ww, hh * W / H) * 1.06
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
