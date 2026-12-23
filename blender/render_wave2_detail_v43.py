"""Stage 2 detail renders for Wave 2 sheet 1 (G33, G45, AEMS, ROMEO4T-Pro).
Near-black metal look with enough light to read detail. Renders uncompressed GLBs.
Usage: blender -b --python blender/render_wave2_detail_v43.py -- <in_dir> <out_dir> [parts...]
View vectors are in Blender coords (x, -z_bmg, y_bmg): +x muzzle, +y_bl = left side (-z_bmg), +z_bl = up.
"""
import sys, os, bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
IN_DIR, OUT_DIR = argv[0], argv[1]
TARGETS = set(argv[2:]) if len(argv) > 2 else None
os.makedirs(OUT_DIR, exist_ok=True)

VIEWS = {
    'optics_g33': {
        'left':    Vector(( 0.0,  3.0,  0.05)),
        'right':   Vector(( 0.0, -3.0,  0.05)),
        'rl34':    Vector((-2.0,  2.0,  1.0)),    # rear-left 3/4
        'fl34':    Vector(( 2.0,  2.0,  1.0)),    # front-left 3/4
        'fr34':    Vector(( 2.1, -2.1,  0.95)),
        'rr34':    Vector((-2.1, -2.1,  0.95)),
        'grey':    Vector(( 2.0,  2.0,  0.9)),
    },
    'optics_aems': {
        'fr34':    Vector(( 1.9, -2.1,  1.15)),
        'fl34':    Vector(( 1.9,  2.1,  1.15)),   # front-left 3/4, buttons side, lens at right
        'left':    Vector(( 0.0,  3.0,  0.04)),
        'rl34':    Vector((-1.9,  2.1,  1.05)),
        'rr34':    Vector((-1.9, -2.1,  1.05)),
        'front':   Vector(( 3.0,  0.0,  1.3)),
        'grey':    Vector((-1.9,  2.1,  1.0)),
    },
    'optics_romeo4t': {
        'fl34':    Vector(( 2.1,  2.2,  0.32)),
        'fr34':    Vector(( 2.0, -2.1,  0.95)),
        'left':    Vector(( 0.0,  3.0,  0.04)),
        'rl34':    Vector((-2.0,  2.1,  0.95)),
        'rr34':    Vector((-2.0, -2.1,  0.95)),
        'grey':    Vector((-2.0, -2.1,  0.9)),
    },
}
VIEWS['optics_g45'] = VIEWS['optics_g33']

def render_glb(glb_path, prefix, views):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    ctr = (mn + mx) * 0.5
    span = max(*(mx - mn), 0.5)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.eevee.taa_render_samples = 48
    scene.render.resolution_x = 900
    scene.render.resolution_y = 760
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
    scene.view_settings.exposure = 0.0
    world = bpy.data.worlds.new('W'); scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.90, 0.91, 0.93, 1.0)
    bg.inputs[1].default_value = 0.40

    def add_light(name, loc, energy, size):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size
        lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo)
        lo.location = ctr + Vector(loc) * span
        lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z', 'Y').to_euler()

    # softer, larger lights: no hard white streaks on satin near-black
    add_light('Key1', ( 1.4,  2.2,  2.4), 150.0 * span * span, 3.2 * span)
    add_light('Key2', ( 1.4, -2.2,  2.4), 150.0 * span * span, 3.2 * span)
    add_light('Fill', (-2.0,  0.0,  1.2), 80.0 * span * span, 4.0 * span)
    add_light('Rim',  (-0.5,  0.0,  3.0), 70.0 * span * span, 3.0 * span)

    cd = bpy.data.cameras.new('Cam'); cd.type = 'ORTHO'
    cam = bpy.data.objects.new('Cam', cd); scene.collection.objects.link(cam); scene.camera = cam
    for vname, vdir in views.items():
        grey = vname == 'grey'
        if grey:
            for o in obs:
                for m in o.data.materials:
                    m['_bc'] = list(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)
                    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.16, 0.165, 0.175, 1)
            scene.view_settings.exposure = -0.3
        cam.location = ctr + vdir.normalized() * (span * 3.5)
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        mat = cam.matrix_world.inverted()
        px, py = [], []
        for o in obs:
            for c in o.bound_box:
                p = mat @ (o.matrix_world @ Vector(c))
                px.append(p.x); py.append(p.y)
        cam.location = cam.matrix_world @ Vector((0.5 * (min(px) + max(px)), 0.5 * (min(py) + max(py)), 0.0))
        aspect = scene.render.resolution_x / scene.render.resolution_y
        cd.ortho_scale = max(max(px) - min(px), (max(py) - min(py)) * aspect) * 1.14
        scene.render.filepath = os.path.join(OUT_DIR, f'{prefix}_{vname}.png')
        bpy.ops.render.render(write_still=True)
        if grey:
            for o in obs:
                for m in o.data.materials:
                    if '_bc' in m: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = m['_bc']
            scene.view_settings.exposure = 0.0

for key, views in VIEWS.items():
    if TARGETS is not None and key not in TARGETS:
        continue
    p = os.path.join(IN_DIR, f'{key}.glb')
    if os.path.exists(p):
        render_glb(p, key, views)
        print('Rendered', key)
