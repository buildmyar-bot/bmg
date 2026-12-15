"""v31 stock mockups (rough primitives traced from side photos; NOT wired into the app).
Usage: blender -b --python blender/stocks_mock.py -- <ctr|str|slk|mod0|prs|a2> <out_dir> [pos]     pos = col|ext (default both)
Reads <out_dir>/stocks_profile.json (copy in blender/stocks_profile.json, from blender/stocks_trace.py). Builds: wide shroud over the tube (above the ledge), narrow open frame, full-width butt
pad, rear tube cavity, traced through-holes, on a procedural mil-spec / rifle buffer tube in the app's stock-group frame (+x forward, tube axis y=0).
Renders <out>/<v>_<pos>_side.png (true side) and _q.png (rear 3/4)."""
import sys, math, json, os, bpy
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; VAR, OUT = a[0], a[1]; POSS = a[2:] or ['col', 'ext']
D = json.load(open(OUT + '/stocks_profile.json'))[VAR]
# per-stock build parameters (inches). W = published width, ledge = bottom of the shroud over the tube, WF = frame width, PAD = rubber pad depth (x),
# col/ext = x of the stock's front edge when collapsed / extended (app frame, tube front at 0). approx = estimated, not published.
P = {
 'ctr':  dict(W=1.70, WS=1.60, ledge=-1.05, WF=0.62, PAD=0.45, col=-0.30, ext=-3.60, rifle=False),   # extended = collapsed - published LOP range 3.3
 'str':  dict(W=1.70, WS=1.70, ledge=-1.05, WF=0.62, PAD=0.50, col=-0.30, ext=-3.60, rifle=False),   # published: butt 1.7, max 2.6 (not modelled)
 'slk':  dict(W=1.70, WS=1.50, ledge=-1.40, WF=1.10, PAD=0.40, col=-0.65, ext=-3.95, rifle=False),
 'mod0': dict(W=1.67, WS=1.60, ledge=-1.20, WF=0.95, PAD=0.40, col=-0.50, ext=-3.80, rifle=False),   # no published LOP range: 3.3 assumed (mil-spec tube travel) approx
 'prs':  dict(W=1.70, WS=1.70, ledge=-9, WF=1.70, PAD=0.0, col=-0.30, ext=-0.30, rifle=True, cont=4.45, padx=None),
 'a2':   dict(W=1.90, WS=1.90, ledge=-9, WF=1.90, PAD=0.55, col=-0.30, ext=-0.30, rifle=True),
}[VAR]
COL = {'polymer': (0.17, 0.17, 0.18), 'rubber': (0.05, 0.05, 0.05), 'tube': (0.08, 0.08, 0.09), 'steel': (0.32, 0.32, 0.34)}
parts = []
def M(ob, k):
    ob.color = (*COL[k], 1); m = bpy.data.materials.new(k); m.diffuse_color = (*COL[k], 1); ob.data.materials.append(m)
    for p in ob.data.polygons: p.use_smooth = False
    parts.append(ob); return ob
reset()
outer = [tuple(p) for p in D['outer']]; holes = [[tuple(p) for p in h] for h in D['holes']]
xmin = min(p[0] for p in outer)
FRONT = 0.0
if P.get('cont'):                         # PRS: the photo is cropped at the front; carry the body forward by the published length difference (12.5 - 8.05 in)
    FRONT = P['cont']; outer = [(FRONT, outer[0][1])] + outer + [(FRONT, outer[-1][1])]
def sl(poly, name, z0, z1, x0=-99, x1=99, y0=-99, y1=99):
    ob = prism(name, poly, z0, z1)
    if (x0, x1, y0, y1) != (-99, 99, -99, 99):
        boolean(ob, box('k', x0, x1, y0, y1, z0 - 1, z1 + 1), 'INTERSECT')
    return ob
pieces = []
HW = P['W'] / 2; HS = P['WS'] / 2; HF = P['WF'] / 2
pad = None
if VAR == 'prs':                          # body (below the cheek riser), narrower riser, separate pad on two rods; pad slides for LOP
    SPLIT = -6.09
    body = sl(outer, 'body', -0.85, 0.85, x0=-5.6, y1=0.85)
    boolean(body, sl(outer, 'riser', -0.70, 0.70, x0=-5.6, y0=0.80), 'UNION')
    padb = sl(outer, 'pad', -0.88, 0.88, x1=SPLIT); PADOBJ = padb
    rods = [cyl('rod%d' % i, (-5.65, y, 0.45 * (1 if i < 2 else -1)), 'x', 0.12, 3.3, 20) for i, y in enumerate((-1.6, -3.1, -1.6, -3.1))]
    for r in rods[:4]: boolean(body, r, 'UNION', keep=True)
    for r in rods: bpy.data.objects.remove(r)
elif P['ledge'] > -8:
    pieces.append(sl(outer, 'frame', -HF, HF))                                   # narrow frame, full outline
    pieces.append(sl(outer, 'shroud', -HS, HS, y0=P['ledge'], y1=2))                # wide shroud above the ledge
    pad = sl(outer, 'pad', -HW, HW, x0=xmin - 0.1, x1=xmin + P['PAD']) if P['PAD'] > 0 else None
    body = pieces[0]
    for o in pieces[1:]: boolean(body, o, 'UNION')
    if pad: boolean(body, pad, 'UNION')
else:
    body = sl(outer, 'body', -HS, HS)
    pad = sl(outer, 'pad', -HW, HW, x0=xmin - 0.1, x1=xmin + P['PAD']) if P['PAD'] > 0 else None
    if pad: boolean(body, pad, 'UNION')
cuts = [prism('c%d' % i, h, -3, 3) for i, h in enumerate(holes)] if VAR != 'prs' else []
rear = (-5.5 if VAR == 'prs' else xmin + (P['PAD'] if P['PAD'] else 0.3) + 0.25)
cuts.append(cyl('bore', (rear + 20, 0, 0), 'x', 0.62 if P['rifle'] else 0.60, 40, 40))
boolean(body, cuts, 'DIFFERENCE'); bevel(body, 0.03, 2, 35)
M(body, 'polymer')
if VAR == 'prs':
    bevel(PADOBJ, 0.04, 2, 35); M(PADOBJ, 'rubber')
if pad and VAR != 'prs':      # rubber pad: its own colour so the butt reads as a pad (traced region at the rear)
    pr = sl(outer, 'padR', -HW - 0.01, HW + 0.01, x0=xmin - 0.02, x1=xmin + P['PAD'] * 0.7)
    boolean(pr, cyl('bore2', (xmin + 20, 0, 0), 'x', 0.62, 40, 40), 'DIFFERENCE'); M(pr, 'rubber')
# buffer tube (procedural, same dims as models.js bufferTube) + castle nut + end plate
Lt = 9.8 if P['rifle'] else 7.1; rt = 0.585 if P['rifle'] else 0.574
tube = lathe_x('tube', [(-Lt, 0.0), (-Lt, rt), (-0.35, rt), (-0.35, 0.0)], 40); M(tube, 'tube')
nut = lathe_x('nut', [(-0.62, 0.0), (-0.62, 0.78), (-0.22, 0.78), (-0.22, 0.0)], 40); M(nut, 'steel')
plate = prism('plate', [(-0.22, 0.72), (-0.06, 0.72), (-0.06, -1.0), (-0.22, -1.0)], -0.57, 0.57); M(plate, 'steel')
fixed = [tube, nut, plate]
# place the stock (front edge -> pos x)
def place(x):
    for v in body.data.vertices: v.co.y += 0   # model x is Blender x
    return x
import bmesh
def move(ob, dx):
    for v in ob.data.vertices: v.co.x += dx
stock = [o for o in parts if o not in fixed]
PADS = [PADOBJ] if VAR == 'prs' else []
for o in stock: o.hide_render = False
cur = [FRONT]; padoff = [0.0]
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sc.view_settings.view_transform = 'Standard'
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.8
sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1); sh.show_shadows = False; sc.display.render_aa = '8'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
def shot(n, az, el, W, H, ppi, tx, ty):
    a_, e_ = math.radians(az), math.radians(el); dd = Vector((math.cos(e_) * math.cos(a_), math.sin(e_), math.cos(e_) * math.sin(a_)))
    T = Vector((tx, ty, 0)); cam.location = V(*(T + dd * 30)); cam.rotation_euler = (V(*T) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = W / ppi; cam.data.clip_end = 100; sc.render.resolution_x = W; sc.render.resolution_y = H
    sc.render.filepath = '%s/%s_%s.png' % (OUT, VAR, n); bpy.ops.render.render(write_still=True)
print('BMG', VAR, 'tris', sum(tris(o) for o in stock), 'xmin', xmin)
for pos in POSS:
    x = P[pos]; dx = x - cur[0]; [move(o, dx) for o in stock]; cur[0] = x
    if PADS: po = {'col': 0.5, 'ext': -0.9}[pos]; move(PADS[0], po - padoff[0]); padoff[0] = po      # PRS pad: photo gap ~0.5 in; collapsed = gap 0, extended = gap 1.4 (published range) - approx
    shot(pos + '_side', 90, 0, 1500, 640, 100, -5.0, -2.0)
    shot(pos + '_q', 128, 20, 1100, 760, 80, -4.6, -1.7)
