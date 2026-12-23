"""Render Primary Arms SLx 1x & 3x MicroPrisms — Round 4 refined camera-matched angles."""
import sys, os, math, bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
IN_DIR = argv[0]
OUT_DIR = argv[1]
TARGETS = set(argv[2:]) if len(argv) > 2 else None
os.makedirs(OUT_DIR, exist_ok=True)

VIEWS = {
    'optics_slx1x': [
        ('pa01',      Vector(( 0.84, -0.76,  0.20)), 85, 'black'),
        ('pa02',      Vector((-0.52,  0.96,  0.20)), 85, 'black'),
        ('pa03',      Vector(( 0.72,  0.84,  0.20)), 85, 'black'),
        ('pa04',      Vector((-0.54, -0.94,  0.16)), 85, 'black'),
        ('side_l',    Vector(( 0.00,  1.00,  0.00)), 0,  'black'),
        ('side_r',    Vector(( 0.00, -1.00,  0.00)), 0,  'black'),
        ('grey_34',   Vector(( 0.84, -0.76,  0.20)), 85, 'grey'),
    ],
    'optics_slx3x': [
        ('pa01',      Vector(( 1.05, -0.62,  0.34)), 85, 'black'),
        ('pa03',      Vector(( 0.74,  0.82,  0.26)), 85, 'black'),
        ('pa04',      Vector((-0.78, -0.82,  0.22)), 85, 'black'),
        ('k3',        Vector(( 0.00,  1.00,  0.00)), 135, 'black'),
        ('side_r',    Vector(( 0.00, -1.00,  0.00)), 0,  'black'),
        ('grey_34',   Vector(( 0.86, -0.74,  0.28)), 85, 'grey'),
    ],
}

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.eevee.taa_render_samples = 24
    scene.render.resolution_x = 800
    scene.render.resolution_y = 640
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
    scene.view_settings.exposure = -0.10

    world = bpy.data.worlds.new('W')
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get('Background')
    bg.inputs[0].default_value = (0.75, 0.78, 0.82, 1.0)
    bg.inputs[1].default_value = 0.45
    return scene

def make_clay_mat():
    m = bpy.data.materials.new('ClayGrey')
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (0.34, 0.36, 0.39, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.10
    bsdf.inputs['Roughness'].default_value = 0.46
    return m

def render_part(glb_path, key, views):
    scene = setup_scene()
    bpy.ops.import_scene.gltf(filepath=glb_path)
    obs = [o for o in scene.objects if o.type == 'MESH']
    orig_mats = {o.name: list(o.data.materials) for o in obs}
    clay = make_clay_mat()

    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    bmin = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    bmax = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = 0.5 * (bmin + bmax)
    span = max((bmax - bmin).length, 1.0)
    print(f"{key} bbox Blender(x,y,z): x=[{bmin.x:.3f},{bmax.x:.3f}] (L={bmax.x-bmin.x:.3f}), y=[{bmin.y:.3f},{bmax.y:.3f}], z=[{bmin.z:.3f},{bmax.z:.3f}]")

    def add_light(name, loc, energy, size):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = ctr + Vector(loc) * span
        lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z', 'Y').to_euler()

    add_light('KeyTopR', ( 1.4, -2.0,  2.2), 290.0 * span * span, 2.4 * span)
    add_light('KeyTopL', ( 1.4,  2.0,  2.2), 290.0 * span * span, 2.4 * span)
    add_light('FillRear',(-2.2,  0.0,  1.4), 180.0 * span * span, 2.8 * span)
    add_light('RimBot',  ( 0.0,  0.0, -2.4),  90.0 * span * span, 2.8 * span)

    cd = bpy.data.cameras.new('Cam')
    cam = bpy.data.objects.new('Cam', cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    aspect = scene.render.resolution_x / scene.render.resolution_y

    for vname, vdir, lens_mm, mode in views:
        for o in obs:
            o.data.materials.clear()
            if mode == 'grey':
                orig = orig_mats[o.name]
                if orig and orig[0] and orig[0].name in ('lensCoat', 'glass', 'hole'):
                    o.data.materials.append(orig[0])
                else:
                    o.data.materials.append(clay)
            else:
                for m in orig_mats[o.name]:
                    o.data.materials.append(m)

        if lens_mm == 0:
            cd.type = 'ORTHO'
            cam.location = ctr + vdir.normalized() * (span * 3.5)
            cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
            bpy.context.view_layer.update()
            mat = cam.matrix_world.inverted()
            px = [(mat @ p).x for p in pts]
            py = [(mat @ p).y for p in pts]
            cx_p, cy_p = 0.5 * (min(px) + max(px)), 0.5 * (min(py) + max(py))
            w, h = max(px) - min(px), max(py) - min(py)
            cam.location = cam.matrix_world @ Vector((cx_p, cy_p, 0.0))
            cd.ortho_scale = max(w, h * aspect) * 1.18
        else:
            cd.type = 'PERSP'
            cd.lens = lens_mm
            cd.sensor_width = 36.0
            dist = span * (lens_mm / 36.0) * 1.18
            cam.location = ctr + vdir.normalized() * dist
            cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
            bpy.context.view_layer.update()
            mat = cam.matrix_world.inverted()
            cpts = [mat @ p for p in pts]
            ux = [p.x / (-p.z) for p in cpts]
            uy = [p.y / (-p.z) for p in cpts]
            fov_x = 36.0 / (2.0 * lens_mm)
            fov_y = fov_x / aspect
            span_x = (max(ux) - min(ux)) / (2.0 * fov_x)
            span_y = (max(uy) - min(uy)) / (2.0 * fov_y)
            scale = max(span_x, span_y) / 0.80
            dist *= scale
            cam.location = ctr + vdir.normalized() * dist
            cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()

        scene.render.filepath = os.path.join(OUT_DIR, f'{key}_{vname}.png')
        bpy.ops.render.render(write_still=True)

for key, views in VIEWS.items():
    if TARGETS is not None and key not in TARGETS:
        continue
    glb_path = os.path.join(IN_DIR, f'{key}.glb')
    if os.path.exists(glb_path):
        render_part(glb_path, key, views)
        print(f'Rendered {key}')
