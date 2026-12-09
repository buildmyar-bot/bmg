"""v23 laser MOCKUPS (body silhouette + overall proportions only, no buttons/windows/texture). Model frame: inches, x centred
(+x muzzle), y = 0 on the rail top, +z right. Side outlines: LE221 and LE420 traced from Holosun gallery side shots
(blender/lasers/*_side.json, trace_profile.py); LE321 and DBAL-I2 have no straight-on side photo found -> hand-drawn from 3/4
photos (approx). Sizes: Holosun spec tables L x W x H (LE321 3.7x2.24x1.46, LE221 3.43x1.77x1.34, LE420 3.66x3.07x1.46);
DBAL-I2 3.5x2.75x1.59 incl. mount (Steiner DBAL-I2 manual Table 2.2). Front sections are approx from the 3/4 photos.
Usage: blender -b --python blender/lasers_mock.py -- <out.glb> <le321|le221|le420|dbal> [render_prefix]"""
import sys, math, json, bpy
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1]; REN = argv[2] if len(argv) > 2 else None
D = __file__.rsplit('/', 1)[0] + '/lasers/'
reset()
def traced(v):
    return [tuple(p) for p in json.load(open(D + v + '_side.json'))['outer']]
def inter(a, b): boolean(a, b, 'INTERSECT'); return a
def clip_y(ob, y0, y1, L=6, W=6):
    return inter(ob, box('c', -L, L, y0, y1, -W, W))
YB = 0.06   # housing underside above the rail top; the QD clamp sits below it
parts = []
if VAR in ('le221', 'le420', 'le321'):
    L, W, H = {'le321': (3.7, 2.24, 1.46), 'le221': (3.43, 1.77, 1.34), 'le420': (3.66, 3.07, 1.46)}[VAR]
    if VAR == 'le321':   # approx, from the 3/4 shots: twin front bezels, housing steps down behind them, top boss, rear knob
        side = rounded_poly([(1.85, 0.08), (1.85, 1.16), (0.95, 1.2), (0.55, 1.36), (-0.6, 1.36), (-0.85, 1.12), (-1.62, 1.08),
                             (-1.62, 0.08)], [0.08, 0.22, 0.15, 0.12, 0.15, 0.1, 0.18, 0.08])
        side = side; mside = [(-0.75, YB), (0.6, YB), (0.55, -0.42), (-0.7, -0.42)]
    else:
        side = traced(VAR)
        mside = None
    body = prism('side', side, -W / 2, W / 2)
    clip_y(body, YB, H)
    if VAR == 'le221':   # rounded housing; ahead of it a large low illuminator tube (right) + smaller high laser tube (left), approx
        sec = rounded_poly([(W / 2, YB), (W / 2, H), (-W / 2, H), (-W / 2, YB)], [0.18, 0.55, 0.55, 0.18])
        xh = L / 2 - 0.75
        hs = xprism('sec', sec, -L, xh)
        fr = join([hs, cyl('t1', (0, 0.6, 0.3), 'x', 0.52, 2 * L, 48), cyl('t2', (0, 0.85, -0.5), 'x', 0.36, 2 * L, 40)])
        apply_all(fr); organic(fr, 0.03, 6, 0.8, 1.0); apply_all(fr)
        inter(body, fr)
    else:                # two side-by-side tubes bridged in the middle (front 3/4 shots)
        r = {'le321': 0.5, 'le420': 0.56}[VAR]; zc = W / 2 - r; yc = YB + r + 0.02
        xh = L / 2 - {'le321': 0.95, 'le420': 0.9}[VAR]   # front of the boxy rear housing; the two bezel tubes stand proud ahead of it
        tubes = join([cyl('t1', (0, yc, zc), 'x', r, 2 * L, 48), cyl('t2', (0, yc, -zc), 'x', r, 2 * L, 48),
                      box('br', -L, L, YB, yc + 0.35 * r, -zc, zc), box('hs', -L, xh, YB, H, -W / 2 + 0.04, W / 2 - 0.04)])
        apply_all(tubes); organic(tubes, 0.03, 6, 0.8, 1.0); apply_all(tubes)
        inter(body, tubes)
    apply_all(body); organic(body, 0.025, 10, 0.9, 0.5); apply_all(body)
    if VAR == 'le321':
        parts.append(cyl('knob', (-1.75, 0.62, 0), 'x', 0.26, 0.3, 40))   # rear knurled knob (plain)
    # QD clamp: traced part below the housing (LE221/LE420) or a hand block, at the clamp width
    mount = prism('mount', side if mside is None else mside, -0.5, 0.5)
    clip_y(mount, -0.6, YB + 0.02)
    parts.append(body); parts.append(mount)
else:   # Steiner DBAL-I2, approx side/top from the 3/4 shots; 3.5 x 2.75 x 1.59 incl. mount
    L, W, H = 3.5, 2.75, 1.59; top = H - 0.4
    side = rounded_poly([(L / 2, YB), (L / 2, top - 0.18), (L / 2 - 0.35, top), (-L / 2, top), (-L / 2, YB)], [0.05, 0.08, 0.08, 0.06, 0.05])
    body = prism('side', side, -1.05, 1.05)
    bat = cyl('bat', (-0.05, 0.42, -1.12), 'x', 0.36, 3.1, 40)     # battery tube bulge on the left
    ill = cyl('ill', (L / 2 + 0.08, 0.62, -0.62), 'x', 0.33, 0.3, 40)   # IR illuminator bezel
    las = cyl('las', (L / 2 + 0.06, 0.62, 0.45), 'x', 0.24, 0.26, 40)   # laser aperture
    body = join([body, bat]); apply_all(body); organic(body, 0.02, 4, 0.7, 0.6); apply_all(body)
    mount = box('mount', -0.75, 0.65, -0.4, YB + 0.02, -0.5, 0.5)
    parts += [body, ill, las, mount]
mat = material('body', (0.05, 0.05, 0.055), 0.3, 0.5)
for p in parts:
    clean(p); p.data.materials.append(mat)
    for f in p.data.polygons: f.use_smooth = True
print('BMG', VAR, 'TRIS', sum(tris(p) for p in parts))
xs = []; ys = []
for p in parts:
    for v in p.data.vertices: xs.append(v.co.x); ys.append(v.co.z)
print('BMG bbox x %.2f..%.2f  y %.2f..%.2f' % (min(xs), max(xs), min(ys), max(ys)))
export_glb(out, parts)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'SINGLE'; sc.display.shading.single_color = (0.22, 0.22, 0.23)
    sc.display.shading.show_cavity = True; sc.display.shading.show_specular_highlight = True
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 800
    w = bpy.data.worlds.new('w') if not sc.world else sc.world; sc.world = w
    sc.display.shading.background_type = 'VIEWPORT'; sc.display.shading.background_color = (1, 1, 1)
    from mathutils import Vector
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    for nm, pos, ortho in [('side', (0, 12, 0.55), True), ('3q', (8.5, -5.5, 4.0), False)]:
        cam.location = Vector(pos); d = Vector((0, 0, 0.5)) - cam.location
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.ortho_scale = 4.6; cam.data.lens = 85
        sc.render.filepath = REN + '_' + nm + '.png'; bpy.ops.render.render(write_still=True)
