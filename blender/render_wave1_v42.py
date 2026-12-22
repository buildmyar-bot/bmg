"""Render Wave 1 (v42) Stage 1 rough 3D mockups to individual PNGs (Blender headless).
Usage: blender -b --python blender/render_wave1_v42.py -- blender/mockups_v42 previews/v42_wave1_rough/_tmp
"""
import sys, os, bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
IN_DIR, TMP_DIR = argv[0], argv[1]
os.makedirs(TMP_DIR, exist_ok=True)

def render_glb_views(glb_path, prefix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)))
            mx = Vector((max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)))
    ctr = (mn + mx) * 0.5
    ext = mx - mn
    span = max(ext.x, ext.y, ext.z, 0.5)

    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = 640
    scene.render.resolution_y = 440
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.exposure = 0.45

    world = bpy.data.worlds.new('W')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.86, 0.87, 0.89, 1.0)
    bg.inputs[1].default_value = 0.70

    def add_light(name, loc, energy, size=10.0):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = ctr + Vector(loc) * span
        lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z', 'Y').to_euler()

    add_light('Key', (1.2, -2.2, 1.8), 220.0 * span * span, 2.5 * span)
    add_light('Fill', (-1.8, -1.6, 0.8), 110.0 * span * span, 3.0 * span)
    add_light('Rim', (0.2, 2.4, 1.6), 140.0 * span * span, 2.5 * span)

    cd = bpy.data.cameras.new('Cam')
    cd.type = 'ORTHO'
    cam = bpy.data.objects.new('Cam', cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    views = {
        'side':   Vector((0.0, -3.0, 0.0)),
        'frontq': Vector((2.1, -2.2, 1.1)),
        'rearq':  Vector((-2.1, 2.2, 1.0)),
    }
    for vname, vdir in views.items():
        cam.location = ctr + vdir.normalized() * (span * 3.0)
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        mat = cam.matrix_world.inverted()
        px, py = [], []
        for o in obs:
            for c in o.bound_box:
                p = mat @ (o.matrix_world @ Vector(c))
                px.append(p.x); py.append(p.y)
        w = max(px) - min(px)
        h = max(py) - min(py)
        aspect = scene.render.resolution_x / scene.render.resolution_y
        cd.ortho_scale = max(w, h * aspect) * 1.24
        scene.render.filepath = os.path.join(TMP_DIR, f'{prefix}_{vname}.png')
        bpy.ops.render.render(write_still=True)

for key, fn in [
    ('exps', 'optics_exps.glb'),
    ('t2', 'optics_t2.glb'),
    ('acog', 'optics_acog_ta31.glb'),
    ('romeo5', 'optics_romeo5.glb'),
    ('sopmod', 'stocks_b5_sopmod.glb'),
    ('bravo', 'stocks_b5_bravo.glb'),
    ('p23', 'grips_b5_p23.glb'),
    ('sba3', 'stocks_sba3.glb'),
    ('mbt2s', 'fcg_mbt2s.glb'),
    ('core16', 'barrel_criterion_core16.glb'),
    ('polok', 'cans_polonium_k.glb'),
]:
    render_glb_views(os.path.join(IN_DIR, fn), key)
print('RENDERED ALL 33 STANDALONE VIEWS!')
