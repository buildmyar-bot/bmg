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
a = sys.argv[sys.argv.index('--') + 1:]; VAR, OUT = a[0], a[1]; EXPORT = 'export' in a[2:]; BRONZE = 'bronze' in a[2:] or (EXPORT and VAR == 'razor')
d = D.LP[VAR]; s = D.SH[VAR]; L1 = d['L1']; XO = L1 / 2          # x_img -> app x
rT = s['tube_r']; rE = s['eye_r']; xc = s['xc_img'] - XO
ROWS = 2 if VAR == 'razor' else 1            # Razor knurl = two staggered rows of blocks (maker photos); the others one row of straight teeth
reset()
parts = []
COL = {'body': (0.12, 0.12, 0.13), 'knurl': (0.07, 0.07, 0.075), 'cap': (0.15, 0.15, 0.16), 'lens': (0.10, 0.28, 0.22), 'dark': (0.03, 0.03, 0.035), 'mark': (0.8, 0.8, 0.77)}
if BRONZE: COL = {'body': (0.33, 0.205, 0.19), 'knurl': (0.20, 0.12, 0.11), 'cap': (0.37, 0.235, 0.215), 'lens': (0.10, 0.28, 0.22), 'dark': (0.05, 0.035, 0.03), 'mark': (0.8, 0.75, 0.7)}
COL['lensO'] = COL['lensE'] = COL['lens']
# export mode: materials are named after the app's finishes (src/models.js FIN / OPT_FIN), one shared material per name
MN = {'body': 'burntBronze' if VAR == 'razor' else 'anoBlack', 'cap': 'burntBronze' if VAR == 'razor' else 'anoBlack',
      'knurl': 'bronzeKnurl' if VAR == 'razor' else 'anoBlack2', 'lensO': 'lensCoat', 'lensE': 'glass', 'lens': 'lensCoat', 'dark': 'rubber', 'mark': 'dialMark'}
XRGB = {'anoBlack': (0.05, 0.05, 0.055), 'anoBlack2': (0.09, 0.09, 0.095), 'burntBronze': (0.2, 0.12, 0.1), 'bronzeKnurl': (0.16, 0.09, 0.075),
        'lensCoat': (0.1, 0.35, 0.25), 'glass': (0.2, 0.3, 0.3), 'rubber': (0.04, 0.04, 0.04), 'dialMark': (0.8, 0.8, 0.77)}
MATS = {}
def M(ob, k):
    if EXPORT:
        n = MN[k]
        if n not in MATS: MATS[n] = material(n, XRGB[n], 0.4, 0.5)
        ob.data.materials.append(MATS[n])
    else:
        m = bpy.data.materials.new(k); m.diffuse_color = (*COL[k], 1); ob.data.materials.append(m); ob.color = (*COL[k], 1)
    for p in ob.data.polygons: p.use_smooth = True
    parts.append(ob); return ob
def rotz(ob, th):
    """rotate a model-built mesh about the model z axis (local, through the origin)"""
    R = Matrix.Rotation(th, 3, V(0, 0, 1))
    for v in ob.data.vertices: v.co = R @ v.co
    return ob
def ell(name, cx, cy, cz, ax, ay, az, seg=40):
    """ellipsoid (semi-axes ax, ay, az) at model point (cx, cy, cz)"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    ob = box(name, 0, 0.01, 0, 0.01, 0, 0.01); bm.to_mesh(ob.data); bm.free()
    for v in ob.data.vertices:
        c = v.co; v.co = V(cx + c.x * ax, cy + c.y * ay, cz + c.z * az)   # symmetric unit sphere: use its coords as model coords
    return ob
def orient(ob, axis, c):
    """Mesh built along model +z -> rotate onto `axis` (model dir), then move to model point c."""
    q = V(0, 0, 1).rotation_difference(V(*axis).normalized())
    me = ob.data; t = V(*c); mat = q.to_matrix()
    for v in me.vertices: v.co = mat @ v.co + t
    return ob
def toothring(name, r, depth, n, z0, z1, duty=0.55, phase=0.0, ch=None):
    """Knurled band: n trapezoid teeth along model z z0..z1, base radius r (tips r+depth); the teeth run out with a short chamfer at both ends."""
    ch = min(0.03, (z1 - z0) / 3) if ch is None else ch
    st = [(z0, 0.0), (z0 + ch, 1.0), (z1 - ch, 1.0), (z1, 0.0)]
    prof = ((0.0, 0.0), (0.12, 1.0), (0.12 + duty * 0.76, 1.0), (0.88, 0.0))
    bm = bmesh.new(); rings = []
    for z, k in st:
        ring = []
        for i in range(n):
            for f, tt in prof:
                ang = 2 * math.pi * (i + f + phase) / n; rr = r + depth * tt * k; ring.append(bm.verts.new(V(rr * math.cos(ang), rr * math.sin(ang), z)))
        rings.append(ring)
    for j in range(len(st) - 1):
        A, B = rings[j], rings[j + 1]; m = len(A)
        for k in range(m): bm.faces.new([A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]])
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = box(name, 0, 0.01, 0, 0.01, 0, 0.01); bm.to_mesh(ob.data); bm.free(); return ob
def knurl(name, r, depth, n, z0, z1, rows=1, gap=0.022):
    """one row of straight teeth, or two rows staggered by half a tooth (Razor block knurl)"""
    if rows == 1: return toothring(name, r, depth, n, z0, z1)
    mid = (z0 + z1) / 2
    return join([toothring(name, r, depth, n, z0, mid - gap / 2), toothring(name + 'b', r, depth, n, mid + gap / 2, z1, phase=0.5)])
def ticks(name, r, z0, z1, n, every=5, long_z=None, lw=0.016, hh=0.012, arc=None):
    """small raised dial graduation marks (no digits) on a cylinder of radius r about model z: n marks, every `every`-th one longer"""
    objs = []
    for i in range(n):
        th = (2 * math.pi * i / n) if arc is None else arc[0] + (arc[1] - arc[0]) * i / max(1, n - 1)
        zz1 = z1 if (i % every == 0 and long_z is None) else (z1 if long_z is None else (long_z if i % every == 0 else z1))
        b = box(name + str(i), r - 0.004, r + hh, -lw / 2, lw / 2, z0, zz1); rotz(b, th); objs.append(b)
    return join(objs)
def turret(name, axis, base, r, top, band, neck, n=48, slot=False, inset=False, marks=True):
    """axis is the outward direction (model); base = point where the neck leaves the casting; top = distance of the outer face from the axis line.
    Cap = smooth skirt (carries the dial graduations) + knurl band + flat face, with a dark o-ring where it meets the casting."""
    L = top; sk = 0.09
    nk = cyl(name + 'n', (0, 0, (L - band) / 2 + 0.05), 'z', neck, (L - band) + 0.1, 36)
    rim = knurl(name + 'k', r - 0.05, 0.05, n, L - band + sk, L - 0.06, ROWS)
    skirt = cyl(name + 's', (0, 0, L - band + sk / 2), 'z', r - 0.03, sk + 0.01, 48)
    oring = cyl(name + 'o', (0, 0, L - band - 0.012), 'z', r - 0.055, 0.034, 40)
    face = cyl(name + 'f', (0, 0, L - 0.06), 'z', r - 0.02, 0.12, 48); bevel(face, 0.04, 2, 30)
    if slot:   # coin slot across the face (recessed), diagonal
        sl = prism(name + 'sl', [(-0.46, -0.06), (0.46, -0.06), (0.46, 0.06), (-0.46, 0.06)], L - 0.07, L + 0.02)
        rotz(sl, math.radians(35))   # in the cap-face plane
        boolean(face, sl)
    if inset:  # shallow plain round recess in the face (the badge area on the real caps is left blank)
        boolean(face, cyl(name + 'in', (0, 0, L + 0.01), 'z', (r - 0.02) * 0.68, 0.06, 40))
    if slot or inset: finish_normals(face)   # flat floors must not be smoothed into a dome
    ex = [(rim, 'knurl'), (face, 'cap'), (skirt, 'body'), (oring, 'dark')]
    if marks: ex.append((ticks(name + 'm', r - 0.03, L - band + 0.012, L - band + sk - 0.02, 36, 6, long_z=L - band + sk + 0.0), 'mark'))
    for o, k in ex:
        orient(o, axis, (0, 0, 0)); M(o, k)
    orient(nk, axis, (0, 0, 0))
    for o in [o for o, _ in ex] + [nk]:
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
ob = cyl('ob', (L1 / 2 - 0.16, 0, 0), 'x', rT - 0.07, 0.02, 40); M(ob, 'lensO')
oc = cyl('oc', (-L1 / 2 + 0.14, 0, 0), 'x', rE - 0.36, 0.02, 40); M(oc, 'lensE')
# eyepiece end ring + magnification ring (knurled bands, axis x)
for nm, x0, x1, rr, nn in (('endk', 0.0, s['endring'], rE, s.get('end_n', 84)), ('magk', s['mag'][0], s['mag'][1], rE, s.get('mag_n', 48))):
    band = knurl(nm, rr - 0.05, 0.07 if ROWS == 2 else (0.06 if nn < 60 else 0.045), nn, 0, x1 - x0, ROWS)
    orient(band, (1, 0, 0), (x0 - XO, 0, 0)); M(band, 'knurl')
# ---------------- saddle casting (fused skin) ----------------
h = s['hub']
hub = box('hub', xc - h['hx'], xc + h['hx'], h['y0'], h['y1'], -h['hz'], h['hz']); bevel(hub, h['bev'], 4, 30)
necks = [hub]
e, w, i = s['el'], s['wd'], s['il']
kn = s['kn']; mk = VAR != 'razor'; ins = s.get('inset', ())
necks.append(turret('el', (0, 1, 0), (xc, 0, 0), e['r'], e['top'], e['band'], e['neck'], kn[0], inset='el' in ins, marks=mk))
necks.append(turret('wd', (0, 0, 1), (xc, 0, 0), w['r'], w['z'], w['band'], w['neck'], kn[1], inset='wd' in ins, marks=mk))
necks.append(turret('il', (0, 0, -1), (xc, 0, 0), i['r'], i['z'], i['band'], i['neck'], kn[2], slot=i.get('slot', False), marks=False))
tube_in = cyl('tin', (xc, 0, 0), 'x', rT, 2.2 * h['hx'] + 0.2, 40)
cast = join([necks[0]] + necks[1:] + [tube_in]); organic(cast, 0.022, 9, 0.9, 0.5); M(cast, 'body')
# ---------------- magnification ring: raised smooth grip ridges at both ends of the knurled band (seen on the maker photos), knurl recessed between them
m0, m1 = s['mag']; depth = 0.06
for xa in (m0, m1 - 0.09):
    lip = lathe_x('lip', [(xa - XO, rE - 0.06), (xa - XO, rE + 0.015), (xa + 0.09 - XO, rE + 0.015), (xa + 0.09 - XO, rE - 0.06)], 64); M(lip, 'body')
# magnification-scale graduations (dashes only, no digits): raised on the smooth objective-side lip, in an arc over the top toward +z (visible in the side view)
if True:
    lx0 = m1 - 0.088 - XO
    arc = (math.radians(32), math.radians(98)); nt = 9
    sc_t = []
    for i_ in range(nt):
        th = arc[0] + (arc[1] - arc[0]) * i_ / (nt - 1)
        b = box('st%d' % i_, lx0 - 0.0, lx0 + (0.078 if i_ % 2 == 0 else 0.052), rE + 0.0, rE + 0.04, -0.009, 0.009)
        R = Matrix.Rotation(th, 3, V(1, 0, 0))
        for v in b.data.vertices: v.co = R @ v.co
        sc_t.append(b)
    _st = join(sc_t); M(_st, 'mark')
# Razor only: the maker photos show a small slotted screw head in the magnification ring (the lever mount point, no lever fitted)
if VAR == 'razor':
    sx = m1 - 0.17 - XO
    hd = cyl('scr', (sx, rE + 0.012, 0.0), 'y', 0.06, 0.06, 24); bevel(hd, 0.012, 2, 30); M(hd, 'cap')
    sl_ = box('scrslot', sx - 0.036, sx + 0.036, rE + 0.036, rE + 0.046, -0.008, 0.008)
    R_ = Matrix.Rotation(math.radians(28), 3, V(0, 1, 0))
    for v in sl_.data.vertices: v.co = V(sx, 0, 0) + R_ @ (v.co - V(sx, 0, 0))
    R2 = Matrix.Rotation(math.radians(42), 3, V(1, 0, 0))     # turn it ~42 deg toward +z (the side the maker photos show it)
    for o_ in (hd, sl_):
        for v in o_.data.vertices: v.co = R2 @ v.co
    M(sl_, 'dark')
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
    sad = ell('saddle', lx - 0.03, rE - 0.05, 0.0, 0.20, 0.115, 0.30)
    lv = join([lv, sad]); organic(lv, 0.012, 3, 0.9, 0.6); M(lv, 'body')
if EXPORT:
    export_glb(OUT, parts); print('WROTE', OUT, 'tris', sum(tris(o) for o in parts)); sys.exit(0)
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
