"""Render 4 views per GLB for Wave 2 Rebuild 4 (Blender-only, no PIL)."""
import sys, os, bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
IN_DIR, OUT_DIR = argv[0], argv[1]
TARGETS = set(argv[2:]) if len(argv) > 2 else None
os.makedirs(OUT_DIR, exist_ok=True)

VIEWS = {
    'optics_g33': {
        'match':  Vector(( 0.0,  3.0,  0.04)),   # Left side ortho (matches g33_1.webp, muzzle left)
        'side':   Vector(( 0.0, -3.0,  0.04)),   # Right side ortho
        'opp34':  Vector(( 2.2, -2.1,  0.95)),   # Front-right 3/4
        'rear34': Vector((-2.1,  2.1,  0.95)),   # Rear-left 3/4
    },
    'optics_g45': {
        'match':  Vector(( 0.0,  3.0,  0.04)),   # Left side ortho (matches g45_1.webp, muzzle left)
        'side':   Vector(( 0.0, -3.0,  0.04)),   # Right side ortho
        'opp34':  Vector(( 2.2, -2.1,  0.95)),   # Front-right 3/4
        'rear34': Vector((-2.1,  2.1,  0.95)),   # Rear-left 3/4
    },
    'optics_aems': {
        'match':  Vector(( 1.9, -2.1,  1.15)),   # Front-right 3/4 (matches aems_d1.jpg)
        'side':   Vector(( 0.0,  3.0,  0.04)),   # Left side ortho (matches aems_d3.jpg)
        'opp34':  Vector((-1.9,  2.1,  1.05)),   # Rear-left 3/4 (matches aems_d2.jpg)
        'rear34': Vector((-1.9, -2.1,  1.05)),   # Rear-right 3/4 (matches aems_d5.jpg)
    },
    'optics_romeo4t': {
        'match':  Vector(( 2.1,  2.2,  0.32)),   # Front-left 3/4 (matches romeo4t_eo1.jpg)
        'side':   Vector(( 0.0,  3.0,  0.04)),   # Left side ortho
        'opp34':  Vector(( 2.0, -2.1,  0.95)),   # Front-right 3/4
        'rear34': Vector((-2.0,  2.1,  0.95)),   # Rear-left 3/4
    },
}

def render_glb(glb_path, prefix, views):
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
    scene.render.resolution_y = 520
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.exposure = 0.62

    world = bpy.data.worlds.new('W')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.91, 0.92, 0.94, 1.0)
    bg.inputs[1].default_value = 0.46

    def add_light(name, loc, energy, size=10.0):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = ctr + Vector(loc) * span
        lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z', 'Y').to_euler()

    add_light('Key1', ( 1.4,  2.2,  2.0), 210.0 * span * span, 2.5 * span)
    add_light('Key2', ( 1.4, -2.2,  2.0), 210.0 * span * span, 2.5 * span)
    add_light('Fill', (-2.0,  0.0,  1.2), 140.0 * span * span, 3.0 * span)
    add_light('Rim',  ( 0.0,  0.0, -2.4),  80.0 * span * span, 3.0 * span)

    cd = bpy.data.cameras.new('Cam')
    cd.type = 'ORTHO'
    cam = bpy.data.objects.new('Cam', cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    for vname, vdir in views.items():
        cam.location = ctr + vdir.normalized() * (span * 3.5)
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        mat = cam.matrix_world.inverted()
        px, py = [], []
        for o in obs:
            for c in o.bound_box:
                p = mat @ (o.matrix_world @ Vector(c))
                px.append(p.x); py.append(p.y)
        cx_p = 0.5 * (min(px) + max(px))
        cy_p = 0.5 * (min(py) + max(py))
        w = max(px) - min(px)
        h = max(py) - min(py)
        cam.location = cam.matrix_world @ Vector((cx_p, cy_p, 0.0))
        aspect = scene.render.resolution_x / scene.render.resolution_y
        cd.ortho_scale = max(w, h * aspect) * 1.24
        scene.render.filepath = os.path.join(OUT_DIR, f'{prefix}_{vname}.png')
        bpy.ops.render.render(write_still=True)

for key, views in VIEWS.items():
    if TARGETS is not None and key not in TARGETS:
        continue
    glb_path = os.path.join(IN_DIR, f'{key}.glb')
    if os.path.exists(glb_path):
        render_glb(glb_path, key, views)
        print(f'Rendered {key}')
