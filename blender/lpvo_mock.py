"""v29 LPVO turret-casting mockup (rough primitives, NOT wired into the app).
Usage: blender -b --python blender/lpvo_mock.py -- <se16|venom|pst|razor> <out_dir> [bronze]
Builds: body of revolution (published L/H, radius steps traced from the maker's side drawing), a fused saddle casting (hub + three necks),
knurled elevation / windage / illumination caps, throw lever, magnification-ring and eyepiece knurls. No logos or text.
Renders: <out>/<v>_side.png (true side, el 0), <v>_top.png (true top), <v>_q.png (3/4) and, if <out>/fit_<v>.json exists
({"W","H","ppi","x0","yc","el"}), <v>_fit.png = flat white silhouette at the reference pose for the overlay check."""
import sys, math, json, os, bpy, bmesh
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
from mathutils import Vector, Matrix
import lpvo_def as D
a = sys.argv[sys.argv.index('--') + 1:]; VAR, OUT = a[0], a[1]; BRONZE = 'bronze' in a[2:]
d = D.LP[VAR]; s = D.SH[VAR]; L1 = d['L1']; XO = L1 / 2          # x_img -> app x
rT = s['tube_r']; rE = s['eye_r']; xc = s['xc_img'] - XO
reset()
parts = []
COL = {'body': (0.12, 0.12, 0.13), 'knurl': (0.07, 0.07, 0.075), 'cap': (0.15, 0.15, 0.16), 'lens': (0.10, 0.28, 0.22), 'dark': (0.03, 0.03, 0.035)}
if BRONZE: COL = {'body': (0.33, 0.205, 0.19), 'knurl': (0.20, 0.12, 0.11), 'cap': (0.37, 0.235, 0.215), 'lens': (0.10, 0.28, 0.22), 'dark': (0.05, 0.035, 0.03)}
def M(ob, k):
    m = bpy.data.materials.new(k); m.diffuse_color = (*COL[k], 1); ob.data.materials.append(m); ob.color = (*COL[k], 1)
    for p in ob.data.polygons: p.use_smooth = True
    parts.append(ob); return ob
def orient(ob, axis, c):
    """Mesh built along model +z -> rotate onto `axis` (model dir), then move to model point c."""
    q = V(0, 0, 1).rotation_difference(V(*axis).normalized())
    me = ob.data; t = V(*c); mat = q.to_matrix()
    for v in me.vertices: v.co = mat @ v.co + t
    return ob
def toothring(name, r, depth, n, z0, z1, duty=0.55):
    """Knurled band: n teeth, along model z from z0..z1, radius r (tooth tips r+depth)."""
    poly = []
    for i in range(n):
        for (f, rr) in ((0.0, r), (0.12, r + depth), (0.12 + duty * 0.76, r + depth), (0.88 - 0.0, r)):
            ang = 2 * math.pi * (i + f) / n; poly.append((rr * math.cos(ang), rr * math.sin(ang)))
    return prism(name, poly, z0, z1)
def capmesh(name, r, depth, n, h0, h1, face_h=0.12, bev=0.04):
    """Cap along +z (local): knurled rim z 0..h1-face_h and a smooth face disc to h1; local z=0 is the base."""
    rim = toothring(name + 'k', r - depth, depth, n, h0, h1 - face_h * 0.5)
    fc = cyl(name + 'f', (0, 0, h1 - face_h / 2), 'z', r - 0.02, face_h, 40); bevel(fc, bev, 2, 30)
    return rim, fc
def turret(name, axis, base, r, top, band, neck, n=48, slot=False):
    """axis is the outward direction (model); base = point where the neck leaves the casting; top = distance of the outer face from the axis line."""
    L = top                                # local z measured from the scope axis
    # neck (part of the casting skin, returned for joining) -------------------------------------------------
    nk = cyl(name + 'n', (0, 0, (L - band) / 2 + 0.05), 'z', neck, (L - band) + 0.1, 36)
    rim, face = capmesh(name, r, 0.045, n, L - band, L)
    if slot:   # coin slot across the face (recessed), diagonal
        sl = prism(name + 'sl', [(-0.46, -0.06), (0.46, -0.06), (0.46, 0.06), (-0.46, 0.06)], L - 0.07, L + 0.02)
        ang = math.radians(35); mat = Matrix.Rotation(ang, 4, 'Z')
        for v in sl.data.vertices: v.co = mat @ v.co
        boolean(face, sl)
    for o, k in ((rim, 'knurl'), (face, 'cap')):
        orient(o, axis, (0, 0, 0)); M(o, k)
    orient(nk, axis, (0, 0, 0))
    # translate every piece to the turret centre
    for o in (rim, face, nk):
        t = V(*base)
        for v in o.data.vertices: v.co += t
    return nk
# ---------------- body of revolution ----------------
def body_prof():
    xe = 0.0; Le = d['L6']; xo = L1
    pts = [(xe + 0.12, 0.0), (xe + 0.12, rE - 0.36), (xe, rE - 0.34), (xe + 0.03, rE - 0.1), (xe + 0.1, rE - 0.02), (xe + 0.14, rE),
           (Le - 0.16, rE), (Le - 0.02, rT + 0.10), (Le + 0.12, rT + 0.01),
           (xo - 0.14, rT + 0.01), (xo - 0.08, rT + 0.06 if VAR != 'razor' else rT + 0.0), (xo - 0.02, rT + 0.06 if VAR != 'razor' else rT), (xo, rT - 0.06), (xo - 0.14, rT - 0.2), (xo - 0.14, 0.0)]
    if 'bell' in s:   # objective bell (published H1 > tube): (length, radius)
        bl, br = s['bell']; pts = [p for p in pts if p[0] < xo - bl - 0.2 or p[0] == xo - 0.14 and p[1] == 0.0] 
        pts = pts[:-1] + [(xo - bl - 0.08, rT + 0.01), (xo - bl, br), (xo - 0.04, br), (xo, br - 0.06), (xo - 0.14, br - 0.2), (xo - 0.14, 0.0)]
    return [(x - XO, r) for x, r in pts]
body = lathe_x('body', body_prof(), 64); clean(body); M(body, 'body')
# lenses
ob = cyl('ob', (L1 / 2 - 0.16, 0, 0), 'x', rT - 0.07, 0.02, 40); M(ob, 'lens')
oc = cyl('oc', (-L1 / 2 + 0.14, 0, 0), 'x', rE - 0.36, 0.02, 40); M(oc, 'lens')
# eyepiece end ring + magnification ring (knurled bands, axis x)
for nm, x0, x1, rr, nn in (('endk', 0.0, s['endring'], rE, 84), ('magk', s['mag'][0], s['mag'][1], rE, 48)):
    band = toothring(nm, rr - 0.05, 0.06 if nn < 60 else 0.045, nn, 0, x1 - x0)
    orient(band, (1, 0, 0), (x0 - XO, 0, 0)); M(band, 'knurl')
# ---------------- saddle casting (fused skin) ----------------
h = s['hub']
hub = box('hub', xc - h['hx'], xc + h['hx'], h['y0'], h['y1'], -h['hz'], h['hz']); bevel(hub, h['bev'], 4, 30)
necks = [hub]
e, w, i = s['el'], s['wd'], s['il']
necks.append(turret('el', (0, 1, 0), (xc, 0, 0), e['r'], e['top'], e['band'], e['neck'], 44)); 
necks.append(turret('wd', (0, 0, 1), (xc, 0, 0), w['r'], w['z'], w['band'], w['neck'], 40))
necks.append(turret('il', (0, 0, -1), (xc, 0, 0), i['r'], i['z'], i['band'], i['neck'], 40, slot=i.get('slot', False)))
tube_in = cyl('tin', (xc, 0, 0), 'x', rT, 2.2 * h['hx'] + 0.2, 40)
cast = join([necks[0]] + necks[1:] + [tube_in]); organic(cast, 0.022, 9, 0.9, 0.5); M(cast, 'body')
# ---------------- magnification ring: raised smooth grip ridges at both ends of the knurled band (seen on the maker photos), knurl recessed between them
m0, m1 = s['mag']; depth = 0.06
for xa in (m0, m1 - 0.09):
    lip = lathe_x('lip', [(xa - XO, rE - 0.06), (xa - XO, rE + 0.015), (xa + 0.09 - XO, rE + 0.015), (xa + 0.09 - XO, rE - 0.06)], 64); M(lip, 'body')
# ---------------- throw lever ----------------
if s['lever'] == 'pin':
    # v29b: Strike Eagle only (photos show the screw-in lever installed). One revolved pin: flared foot seated on the mag ring, waisted stem,
    # rounded cap; profile traced from the manual drawing (x 3.15-3.41 from the eyepiece, top 1.48 in above the axis, width ~0.22-0.27).
    lx = s['lever_x'] - XO; y0 = rE - 0.12
    # slim turned pin: narrow waisted stem, gently flared foot, rounded cap (radii ~25% slimmer than v29b)
    prof = [(0.0, y0), (0.125, y0), (0.118, rE + 0.03), (0.092, rE + 0.07), (0.078, rE + 0.14), (0.076, rE + 0.26), (0.092, rE + 0.36),
            (0.100, rE + 0.44), (0.092, rE + 0.50), (0.06, rE + 0.535), (0.0, rE + 0.545)]
    lv = box('lever', 0, 0.01, 0, 0.01, 0, 0.01)
    bm = bmesh.new(); segs = 36; rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; rings.append([bm.verts.new(V(r * math.cos(a), y, r * math.sin(a))) for r, y in prof])
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for j in range(len(prof)):
            k = (j + 1) % len(prof); bm.faces.new([A[j], A[k], B[k], B[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(lv.data); bm.free(); clean(lv)
    lean = math.radians(s.get('lever_lean', 4))
    for v in lv.data.vertices: v.co = Matrix.Rotation(lean, 4, 'Y') @ v.co + V(lx, 0, 0)
    # shallow rounded saddle base: low pad, longer along the ring (x) than across it, sitting on the smooth objective-side lip, blending into the pin foot
    sad = box('saddle', lx - 0.22, lx + 0.22, rE - 0.16, rE + 0.045, -0.16, 0.16); bevel(sad, 0.045, 4, 30)
    lv = join([lv, sad]); organic(lv, 0.012, 3, 0.9, 0.6); M(lv, 'body')
print('BMG', VAR, 'xc', round(xc, 3), 'tris', sum(tris(o) for o in parts))
# ---------------- render ----------------
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sc.view_settings.view_transform = 'Standard'
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.8
sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1); sh.show_shadows = False
sc.display.render_aa = '8'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
def shot(n, az, el, W, H, ppi, tx=0.0, ty=0.0, flat=False):
    a_, e_ = math.radians(az), math.radians(el); dd = Vector((math.cos(e_) * math.cos(a_), math.sin(e_), math.cos(e_) * math.sin(a_)))
    T = Vector((tx, ty, 0)); cam.location = V(*(T + dd * 30)); cam.rotation_euler = (V(*T) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = W / ppi; cam.data.clip_end = 100; sc.render.resolution_x = W; sc.render.resolution_y = H
    if flat:
        sh.light = 'FLAT'; sh.color_type = 'SINGLE'; sh.single_color = (1, 1, 1); sh.show_cavity = False; sh.background_color = (0, 0, 0)
        sc.display.render_aa = 'OFF'
    sc.render.filepath = '%s/%s_%s.png' % (OUT, VAR, n); bpy.ops.render.render(write_still=True)
    if flat: sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.background_color = (1, 1, 1); sc.display.render_aa = '8'
sc.render.film_transparent = False
shot('side', 90, 0, 1300, 360, 120, 0, 0.05)
shot('top', 90, 89.9, 1300, 360, 120, 0, 0)
shot('q', 52, 22, 1000, 640, 90, -0.3, 0.1)
shot('ql', 128, 22, 1000, 640, 90, -0.3, 0.1)
shot('zside', 90, 0, 560, 760, 280, xc, 0.1)
shot('ztop', 90, 89.9, 560, 760, 200, xc, 0)
shot('mag', 60, 18, 700, 560, 210, (m0 + m1) / 2 - XO, 0.1)
shot('magl', 120, 18, 700, 560, 210, (m0 + m1) / 2 - XO, 0.1)
ff = '%s/fit_%s.json' % (OUT, VAR)
if os.path.exists(ff):
    f = json.load(open(ff)); el = f['el']
    tx = (f['W'] / 2 - f['x0']) / f['ppi'] - XO; ty = (f['yc'] - f['H'] / 2) / (f['ppi'] * math.cos(math.radians(el)))
    shot('pose', 90, el, f['W'], f['H'], f['ppi'], tx, ty)
    shot('fit', 90, el, f['W'], f['H'], f['ppi'], tx, ty, flat=True)
