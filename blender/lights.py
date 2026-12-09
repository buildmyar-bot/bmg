"""v20 weapon lights in Blender, app frame of wlight(): x = 0 at the tail end, x = L at the bezel front, y = 0 on the light axis,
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

SPEC = {'m640': (5.9, 'turbo'), 'm600df': (5.56, 'df'), 'm300c': (4.1, 'df')}
L, head = SPEC[VAR]
scout(L, head)
xs = [v.co.x for o in parts for v in o.data.vertices]; zs = [v.co.z for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  dia %.3f' % (min(xs), max(xs), max(zs) - min(zs)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
