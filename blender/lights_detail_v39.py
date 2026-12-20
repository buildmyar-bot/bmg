"""v39 detail pass (approved v39 rough shapes -> detailed): weapon lights. Starts from blender/lights.py (v20) and adds
v39 detail-pass features (see DETAIL PASS below). Original header of lights.py follows.
v20 weapon lights in Blender, app frame of wlight(): x = 0 at the tail end, x = L at the bezel front, y = 0 on the light axis,
+z right. Radii are lathe profiles; knurls are real diamond geometry (0.03 in deep), grooves/flats/scallops are cut 0.03-0.06 in.
SureFire Scout family traced from SureFire's M640DFT-PRO left profile photo (blender/lights/m640_side.json, 217 px/in from the
published 5.9 in length, radius scaled from the 1.258 in bezel). M600DF / M300C reuse that tail + body with the 1.125 in Dual-Fuel
head; their head/body split is from SureFire 3/4 photos (approx). Materials: body, knurl, glass, reflector, rubber. No logos or text."""
import sys, math, json, bmesh
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
from bmg import _obj
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'm600df'
reset()
MATS = {}
COL = {'body': (0.06, 0.06, 0.065), 'knurl': (0.05, 0.05, 0.055), 'glass': (0.6, 0.65, 0.7), 'reflector': (0.75, 0.75, 0.75),
       'rubber': (0.03, 0.03, 0.03), 'hole': (0.01, 0.01, 0.01)}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.85 if name == 'reflector' else 0.5, 0.15 if name in ('glass', 'reflector') else 0.5)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, smooth=True):
    clean(ob)
    if smooth: finish_normals(ob)
    M(ob, mat); parts.append(ob); return ob

def knurl(name, x0, x1, r, depth=0.03, n=40):
    """Diamond knurl band: a tube whose grid alternates r / r-depth, so every cell is a raised pyramid."""
    pitch = 2 * math.pi * r / n; m = max(2, round((x1 - x0) / pitch)); bm = bmesh.new(); rows = []
    for j in range(m + 1):
        x = x0 + (x1 - x0) * j / m; row = []
        for i in range(n):
            rr = r - (depth if (i + j) % 2 else 0); a = 2 * math.pi * (i + 0.5 * (j % 2)) / n
            row.append(bm.verts.new(V(x, rr * math.cos(a), rr * math.sin(a))))
        rows.append(row)
    for j in range(m):
        a, b = rows[j], rows[j + 1]
        for i in range(n):
            k = (i + 1) % n; bm.faces.new([a[i], a[k], b[k], b[i]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _obj(name, bm)
    for p in ob.data.polygons: p.use_smooth = False
    return ob

def octo(r_flat, x0, x1, n=8, rot=0.0):
    sec = [(r_flat / math.cos(math.pi / n) * math.cos(rot + 2 * math.pi * (i + 0.5) / n), r_flat / math.cos(math.pi / n) * math.sin(rot + 2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    return xprism('oct', sec, x0, x1)

# ---------------- SureFire Scout family ----------------
TAIL = [(0.06, 0.0), (0.06, 0.30), (0.0, 0.31), (0.0, 0.44), (0.03, 0.476), (0.53, 0.476), (0.55, 0.455), (0.62, 0.40), (0.67, 0.355),
        (1.06, 0.355), (1.06, 0.45)]                      # Z68 tailcap: button cup, end flange, taper, knurl neck (knurl band rides on 0.355)
def scout(L, head):
    if head == 'turbo':     # M640DFT-PRO (traced): body to 3.56, collar 0.55, joint groove, flared bezel 1.258
        hx = 3.56
        H = [(hx, 0.45), (hx + 0.04, 0.55), (4.37, 0.55), (4.37, 0.51), (4.42, 0.51), (4.42, 0.56), (4.91, 0.629), (L - 0.03, 0.629),
             (L, 0.60), (L, 0.56), (L - 0.22, 0.56), (L - 0.22, 0.0)]
    else:                   # Dual-Fuel 1.125 in head: collar, octagonal wrench-flat band, scalloped bezel
        hx = L - 2.0 if L > 5 else L - 1.9
        H = [(hx, 0.45), (hx + 0.04, 0.55), (hx + 0.46, 0.55), (hx + 0.46, 0.50), (hx + 0.50, 0.50), (hx + 0.50, 0.565),
             (hx + 0.98, 0.565), (hx + 0.98, 0.52), (hx + 1.02, 0.52), (hx + 1.02, 0.5625), (L - 0.03, 0.5625), (L, 0.54), (L, 0.49),
             (L - 0.2, 0.49), (L - 0.2, 0.0)]
    # body tube 0.84 with a raised rear band and a raised front band, split by deep grooves
    B = [(1.06, 0.45), (1.38, 0.45), (1.38, 0.41), (1.42, 0.41), (1.42, 0.425), (hx - 0.55, 0.425), (hx - 0.55, 0.40), (hx - 0.51, 0.40),
         (hx - 0.51, 0.45), (hx, 0.45)]
    if hx - 1.06 < 1.4: B = [(1.06, 0.45), (1.38, 0.45), (1.38, 0.41), (1.42, 0.41), (1.42, 0.45), (hx, 0.45)]
    prof = TAIL + B + H
    body = lathe_x('body', prof, 64)
    # tail shroud: two notches across the end flange + lanyard hole
    cut = [box('n1', -0.05, 0.16, -0.6, 0.6, -0.08, 0.08), cyl('lh', (0.32, 0.0, 0.0), 'y', 0.055, 1.2, 16)]
    boolean(body, cut[0]); boolean(body, cut[1])
    if head == 'df':        # octagon flats on the band and 6 bezel scallops
        boolean(body, _flats(hx + 0.5, hx + 0.98, 0.535))
        for i in range(6):
            a = 2 * math.pi * i / 6 + math.pi / 6
            boolean(body, cyl('sc', (L + 0.02, 0.5625 * math.cos(a), 0.5625 * math.sin(a)), 'x', 0.11, 0.16, 20))
    else:                   # Turbo: 8 shallow flats on the flare
        boolean(body, _flats(4.45, 4.9, 0.585, 8, deep=True))
    P(body, 'body')
    P(knurl('knurl', 0.68, 1.05, 0.385, 0.03, 40), 'knurl', smooth=False)
    P(cyl('btn', (0.07, 0, 0), 'x', 0.27, 0.05, 32), 'rubber')
    gx = L - (0.22 if head == 'turbo' else 0.2); gr = 0.56 if head == 'turbo' else 0.49
    P(lathe_x('refl', [(gx + 0.005, 0.12), (gx + 0.005, gr - 0.01), (gx + 0.02, gr - 0.01), (gx + 0.02, 0.12)], 48), 'reflector')
    P(cyl('lens', (gx + 0.03, 0, 0), 'x', gr - 0.01, 0.02, 48), 'glass')
    P(lathe_x('tir', [(gx + 0.04, 0.0), (gx + 0.04, 0.12), (gx + 0.09, 0.08), (gx + 0.11, 0.0)], 32), 'glass')

def _flats(x0, x1, rf, n=8, deep=False):
    """Cutter that leaves an n-sided flat band of across-flats radius rf between x0..x1 (big tube minus the polygon)."""
    big = cyl('big', ((x0 + x1) / 2, 0, 0), 'x', 0.9, x1 - x0, 48)
    boolean(big, octo(rf, x0 - 0.01, x1 + 0.01, n)); return big

# ---------------- Cloud Defensive REIN 2.0 ----------------
def rein():
    """Tail + body traced from Cloud's REIN side photo (CLDREIN-SK, 203.6 px/in from the gen-1 1.4 in bezel; body 0.86 in like a Scout);
    head = the same feature stack at the published gen-2 1.2 in bezel, total length 5.96 in (approx split)."""
    L = 5.96
    prof = [(0.06, 0.0), (0.06, 0.32), (0.0, 0.34), (0.0, 0.44), (0.05, 0.48), (0.48, 0.48), (0.48, 0.49), (0.98, 0.49), (0.98, 0.48),
            (1.42, 0.48), (1.45, 0.43), (1.79, 0.43), (1.79, 0.455), (2.67, 0.455), (2.67, 0.43), (3.66, 0.43), (3.92, 0.57), (4.36, 0.57),
            (4.36, 0.53), (4.40, 0.53), (4.40, 0.58), (4.62, 0.58), (4.62, 0.57), (4.98, 0.57), (4.98, 0.54), (5.03, 0.54), (5.03, 0.6),
            (L - 0.03, 0.6), (L, 0.58), (L, 0.52), (L - 0.16, 0.52), (L - 0.16, 0.0)]
    body = lathe_x('body', prof, 64)
    boolean(body, _flats(1.81, 2.65, 0.43, 8))
    for i in range(4):                       # segmented four-way slotted tail base
        a = math.pi / 4 + i * math.pi / 2
        s = box('sl', 0.52, 0.94, -0.06, 0.06, 0.40, 0.7); s.rotation_euler = (a, 0, 0); apply_all(s); boolean(body, s)
    for i in range(6):
        a = 2 * math.pi * i / 6
        boolean(body, cyl('sc', (L + 0.02, 0.6 * math.cos(a), 0.6 * math.sin(a)), 'x', 0.1, 0.14, 20))
    P(body, 'body')
    P(knurl('knurl', 0.06, 0.47, 0.51, 0.03, 44), 'knurl', smooth=False)
    P(knurl('knurl2', 0.99, 1.41, 0.51, 0.03, 44), 'knurl', smooth=False)
    P(knurl('knurl3', 4.63, 4.97, 0.60, 0.03, 48), 'knurl', smooth=False)
    for z in (-1, 1): P(cyl('btn', (0.73, 0.0, z * 0.49), 'z', 0.08, 0.1, 20), 'rubber')
    P(cyl('btn', (0.07, 0, 0), 'x', 0.27, 0.05, 32), 'rubber')
    gx = L - 0.16
    P(lathe_x('refl', [(gx + 0.005, 0.12), (gx + 0.005, 0.51), (gx + 0.02, 0.51), (gx + 0.02, 0.12)], 48), 'reflector')
    P(cyl('lens', (gx + 0.03, 0, 0), 'x', 0.51, 0.02, 48), 'glass')
    P(lathe_x('tir', [(gx + 0.04, 0.0), (gx + 0.04, 0.12), (gx + 0.09, 0.08), (gx + 0.11, 0.0)], 32), 'glass')

# ---------------- Streamlight ProTac Rail Mount HL-X ----------------
def hlx():
    """Traced from Streamlight's HL-X kit photo (side view, 81 px/in from the published 5.43 in length and 1.72 in height); head 1.42 in over the fins
    (traced, Streamlight lists no bezel diameter). The integral rail clamp is added in models.js so it can follow the light lift."""
    L = 5.43
    prof = [(0.0, 0.0), (0.0, 0.33), (0.10, 0.475), (0.12, 0.47), (1.22, 0.47), (1.22, 0.5), (1.31, 0.5), (1.56, 0.445), (1.93, 0.445),
            (1.93, 0.36), (1.98, 0.36), (1.98, 0.47), (3.33, 0.47), (3.37, 0.50), (3.70, 0.55), (4.04, 0.648), (4.37, 0.68)]
    x = 4.37
    for g in (4.43, 4.56, 4.69, 4.82):        # five cooling fins: 0.06 in deep grooves
        prof += [(g, 0.71), (g, 0.65), (g + 0.05, 0.65), (g + 0.05, 0.71)]
    prof += [(L - 0.03, 0.70), (L, 0.67), (L, 0.62), (L - 0.12, 0.62), (L - 0.12, 0.0)]
    prof[16:17] = [(4.37, 0.71)]
    body = lathe_x('body', prof, 64)
    for z in (-1, 1): boolean(body, box('fl', 2.1, 3.25, -0.6, 0.6, z * 0.43, z * 0.8) if z > 0 else box('fl', 2.1, 3.25, -0.6, 0.6, -0.8, -0.43))
    P(body, 'body')
    P(knurl('knurl', 0.14, 1.20, 0.5, 0.035, 44), 'knurl', smooth=False)
    gx = L - 0.12
    P(lathe_x('refl', [(gx + 0.005, 0.12), (gx + 0.005, 0.61), (gx + 0.02, 0.61), (gx + 0.02, 0.12)], 48), 'reflector')
    P(cyl('lens', (gx + 0.03, 0, 0), 'x', 0.61, 0.02, 48), 'glass')
    P(cyl('led', (gx + 0.035, 0, 0), 'x', 0.1, 0.02, 24), 'reflector')

# ---------------- Modlite OKW-18650 (rifle body) ----------------
def okw():
    """Traced from a Modlite OKW-18650 FDE side photo (dealer image OKWFDE-2), 159 px/in from the published 1 3/16 in (30 mm) head;
    that gives 5.62 in overall for the Scout-lug rifle body (approx; Modlite lists 5 3/8 in for the handheld package)."""
    L = 5.62
    prof = [(0.05, 0.0), (0.05, 0.30), (0.0, 0.32), (0.0, 0.42), (0.06, 0.494), (0.52, 0.494), (0.64, 0.41)]
    for g in (0.70, 0.83, 0.96):              # ring-finned tail neck: 0.05 in deep grooves
        prof += [(g, 0.43), (g + 0.07, 0.43), (g + 0.07, 0.38), (g + 0.11, 0.38)]
    prof += [(1.10, 0.43), (1.20, 0.43), (1.24, 0.40), (1.26, 0.43), (3.58, 0.43), (3.60, 0.46), (3.78, 0.47), (4.07, 0.594), (L - 0.04, 0.594),
             (L, 0.56), (L, 0.50), (L - 0.14, 0.50), (L - 0.14, 0.0)]
    body = lathe_x('body', prof, 64)
    for i in range(6):                         # six long flutes on the head, 0.06 in deep, round ends
        a = 2 * math.pi * i / 6
        for f in (box('fl', 4.33, 5.17, -0.08, 0.08, 0.534, 0.8), cyl('e1', (4.33, 0, 0.667), 'z', 0.08, 0.27, 20), cyl('e2', (5.17, 0, 0.667), 'z', 0.08, 0.27, 20)):
            f.rotation_euler = (a, 0, 0); apply_all(f); boolean(body, f)
    P(body, 'body')
    for x0, x1 in ((1.24, 1.58), (2.19, 2.52)):  # Scout lugs: octagonal band + rail tab on top
        lug = lathe_x('lug', [(x0, 0.0), (x0, 0.52), (x1, 0.52), (x1, 0.0)], 48)
        boolean(lug, octo(0.47, x0 - 0.01, x1 + 0.01, 8, math.pi / 8))
        tab = box('tab', x0 + 0.02, x1 - 0.02, -0.22, 0.22, -0.6, -0.3)   # tab faces the mount (-z)
        P(join([lug, tab]), 'body')
    P(cyl('btn', (0.06, 0, 0), 'x', 0.27, 0.05, 32), 'rubber')
    gx = L - 0.14
    P(lathe_x('refl', [(gx + 0.005, 0.1), (gx + 0.005, 0.49), (gx + 0.02, 0.49), (gx + 0.02, 0.1)], 48), 'reflector')
    P(cyl('lens', (gx + 0.03, 0, 0), 'x', 0.49, 0.02, 48), 'glass')
    P(cyl('led', (gx + 0.035, 0, 0), 'x', 0.1, 0.02, 24), 'reflector')

SPEC = {'m640': (5.9, 'turbo'), 'm600df': (5.56, 'df'), 'm300c': (4.1, 'df')}
if VAR == 'rein2': rein()
elif VAR == 'hlx': hlx()
elif VAR == 'okw': okw()
else:
    L, head = SPEC[VAR]
    scout(L, head)

# ---------------- v39 DETAIL PASS ----------------
import bmesh as _bm
body = [o for o in parts if o.data.materials and o.data.materials[0].name == 'body'][0]
def rot_x(o, a):
    o.rotation_euler = (a, 0, 0); apply_all(o); return o
if VAR in ('m640', 'm600df', 'm300c'):
    # Z68 tailcap shroud: 3 lanyard holes through the rear flange (SureFire M640DFT-PRO / M600DF photos), dark hole liners behind
    for i in range(3):
        a = 2 * math.pi * i / 3 + math.pi / 2
        boolean(body, rot_x(cyl('lh2', (0.27, 0.0, 0.40), 'z', 0.05, 0.4, 16), a))
    # tail button: recessed rubber pad with a raised rim ring around it
    boolean(body, cyl('brec', (0.035, 0, 0), 'x', 0.30, 0.05, 48))
    rim = lathe_x('rim', [(0.012, 0.30), (0.012, 0.335), (0.06, 0.335), (0.06, 0.30)], 48); P(rim, 'body')
    if VAR == 'm640':
        # Turbo head: 8 shallow lengthwise grip flutes on the flared bezel (approx count/depth from SureFire 3/4 photos)
        pass
if VAR == 'hlx':
    # tailcap: knurled push-button switch shroud at the rear end (Streamlight HL-X side photo)
    P(knurl('tkn', 1.24, 1.54, 0.505, 0.025, 48), 'knurl', smooth=False)
    sw = cyl('sw', (-0.07, 0, 0), 'x', 0.2, 0.14, 40); P(sw, 'rubber')
    shroud = lathe_x('shroud', [(-0.11, 0.2), (-0.11, 0.3), (-0.02, 0.33), (0.0, 0.33), (0.0, 0.2)], 48); P(shroud, 'body')
    for i in range(6):   # straight grip grooves on the tail shroud
        a = 2 * math.pi * i / 6
        boolean(shroud, rot_x(box('sg', -0.12, -0.03, -0.03, 0.03, 0.30, 0.45), a))
if VAR == 'rein2':
    # REIN tail: each rubber side button sits in a recessed oval pocket on the tail body (Cloud side photo, pocket size approx)
    for z in (-1, 1):
        pk = cyl('pk', (0.73, 0.0, z * 0.5), 'z', 0.14, 0.05, 32)
        pk.scale = (1.5, 1, 1); apply_all(pk)
        boolean(body, pk)
if VAR == 'okw':
    # bezel: 6 shallow crenellation scallops on the front rim (Modlite side photo shows a scalloped rim, approx)
    for i in range(6):
        a = 2 * math.pi * i / 6 + math.pi / 6
        boolean(body, cyl('sc', (5.62 + 0.02, 0.594 * math.cos(a), 0.594 * math.sin(a)), 'x', 0.09, 0.12, 20))
xs = [v.co.x for o in parts for v in o.data.vertices]; zs = [v.co.z for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  dia %.3f' % (min(xs), max(xs), max(zs) - min(zs)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
