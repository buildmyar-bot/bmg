"""Render scopes pass-2 GLBs. Usage: blender -b --python blender/render_scopes_pass2_v43.py -- spec.json
spec: {"items":[{"glb":..,"prefix":..,"views":{name:[mx,my,mz],..}, "close":{name:{"dir":[..],"center":[x,y,z],"scale":s}}}]}
View dirs are in the MODEL frame (+x muzzle, +y up, +z right)."""
import sys, os, json, bpy
from mathutils import Vector
spec = json.load(open(sys.argv[sys.argv.index('--') + 1]))
def MV(x, y, z): return Vector((x, -z, y))

for item in spec['items']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=item['glb'])
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (mn + mx) * 0.5; ext = mx - mn; span = max(ext.x, ext.y, ext.z, 0.5)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 32
    W, H = item.get('res', [800, 600])
    sc.render.resolution_x = W; sc.render.resolution_y = H
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.55
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.90, 0.91, 0.93, 1); bg.inputs[1].default_value = 0.78
    def light(name, loc, e, size):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = e; ld.size = size
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo)
        lo.location = ctr + MV(*loc) * span
        lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z', 'Y').to_euler()
    light('KL', (1.2, 2.2, -1.9), 210 * span * span, 2.6 * span)
    light('KR', (1.2, 2.2, 1.9), 210 * span * span, 2.6 * span)
    light('F', (-2.0, 1.2, 0.0), 140 * span * span, 3.0 * span)
    light('T', (0.0, 2.8, 0.0), 120 * span * span, 3.0 * span)
    cd = bpy.data.cameras.new('Cam'); cd.type = 'ORTHO'
    cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    views = dict(item['views'])
    for vn, cl in item.get('close', {}).items():
        views[vn] = cl
    for vn, vd in views.items():
        close = isinstance(vd, dict)
        d = vd['dir'] if close else vd
        v = MV(*d).normalized()
        c0 = MV(*vd['center']) if close else ctr
        cam.location = c0 + v * span * 3.0
        cam.rotation_euler = (c0 - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        if close:
            cd.ortho_scale = vd['scale']
        else:
            m = cam.matrix_world.inverted()
            q = [m @ p for p in pts]
            ww = max(p.x for p in q) - min(p.x for p in q); hh = max(p.y for p in q) - min(p.y for p in q)
            cd.ortho_scale = max(ww, hh * W / H) * 1.14
        sc.render.filepath = f"{item['prefix']}_{vn}.png"
        bpy.ops.render.render(write_still=True)
print('RENDER DONE')
