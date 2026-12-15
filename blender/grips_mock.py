"""v27 foregrip mockups: traced side outline (photo pixels) extruded across the width with a taper; no detail.
Usage: blender -b --python blender/grips_mock.py -- <name> <render_dir>
Frame: x +muzzle, y 0 = rail contact (grip hangs to -y), z = width. Scale: published length L (x) and height H (y); width W at the top, tapering by `taper` in/in of drop."""
import sys, math, bpy
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
import grips_def as G
from mathutils import Vector
name, REN = sys.argv[sys.argv.index('--') + 1:][:2]
g = G.GR[name]; pts = g['pts']; xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
if g.get('inches'): xs = [0, 1]; ys = [0, 1]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); sx = g['L'] / (x1 - x0); sy = g['H'] / (y1 - y0)
def conv(p):
    x = (p[0] - x0) * sx - g['L'] / 2
    if g['front'] == 'left': x = -x
    return (x, -(p[1] - y0) * sy)
poly = [conv(p) for p in pts]
if g['front'] == 'left': poly = poly[::-1]
if g.get('inches'): poly = [(x - g['L'] / 2, y) for x, y in pts]
elif False: pass
reset(); ob = prism(name, poly, -g['W'] / 2, g['W'] / 2, draft=g['taper'], yref=0.0)
bevel(ob, g.get('bev', 0.06), 3, 30); organic(ob, 0.02, 5, 0.9, 0.7)
for f in ob.data.polygons: f.use_smooth = True
m = material('m', (0.12, 0.12, 0.13), 0.1, 0.6); m.diffuse_color = (0.14, 0.14, 0.15, 1); ob.data.materials.append(m)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
cen = Vector((0, -g['H'] / 2, 0))
def shot(n, az, el, ppi=135, W=700, H=560):
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)))
    cam.location = V(*(cen + d * 30)); cam.rotation_euler = (-(cam.location - V(*cen))).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = W / ppi; cam.data.clip_end = 100; sc.render.resolution_x = W; sc.render.resolution_y = H
    cam.data.shift_x = 0; cam.data.shift_y = 0
    sc.render.filepath = '%s/%s_%s.png' % (REN, name, n); bpy.ops.render.render(write_still=True)
shot('side', -90 if g['front'] == 'left' else 90, 0)
for k, (az, el) in g['views'].items(): shot(k, az, el)
shot('top', 90, 89.9) if False else None
print('BMG', name, 'L', g['L'], 'H', g['H'], 'W', g['W'], 'tris', tris(ob))
