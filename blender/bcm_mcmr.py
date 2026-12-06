"""BCM MCMR M-LOK handguard (10 / 13 / 15 share one set of pieces), real-world inch frame: bore y 0, rail top y 1.17, x from the receiver
end (x 0 = rear flare) toward the muzzle. Reference: bravocompanyusa.com MCMR-10/-13/-15 product photos + specs (1.3" ID, 1.5" wide,
lengths to flare 10.5 / 13.4 / 15.0). Measured from the photos (lug pitch 0.394 = 30.4 px calibrates the scale): M-LOK slot pitch 1.575
(= 4 rail lugs), 1.15 long, 0.28 wide, rows straddling the two side corners of the octagon (y ~ +0.28 and -0.30) plus a 6 o'clock row;
teardrop/round lightening holes on the upper 45 deg faces at the lug pitch; 12 o'clock index slot + two clamp-screw holes at the rear.
Pieces (one GLB): 'rear' (x 0..XM), 'mid' (one 1.575" slot cycle at XM..XM+P, the app clones it n times: 5/7/8), 'fill' (plain 1" sleeve,
the app scales it in x), 'front' (the last 0.1" with the end chamfers). No logos or marks.
Usage: blender -b --python blender/bcm_mcmr.py -- out.glb"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = args[0] if args else '/tmp/bcm_mcmr.glb'
reset()

P, LUG = 1.575, 0.394
XM = 2.295                         # start of the repeating cycle (a rail slot centre)
EXT = 0.25                         # build margin around each piece, sliced off afterwards so bevels and slots run through the seams
BORE, SLOT_L, SLOT_W = 0.65, 1.15, 0.28
RT, RS_DEPTH = 1.17, 0.118

# cross-sections (z, y), right half top -> bottom: flange (rail), neck, upper 45 deg face, vertical face, lower 45 deg face
RIGHT = [(0.345, RT), (0.4175, RT - 0.077), (0.4175, 0.985), (0.30, 0.90), (0.30, 0.73), (0.75, 0.28), (0.75, -0.30), (0.30, -0.76)]
FULL = mirror_sec(RIGHT)
PLAIN = mirror_sec([(0.30, 0.90)] + RIGHT[4:])           # no rail flange (front / fill pieces)

def skew(name, poly, c, n, t0, t1):
    """Prism with a polygon given in (x, u): u runs across the slot (perpendicular to n in the z-y plane), extruded along n from t0 to t1,
    placed at c = (z, y). Lets a cutter go straight through a sloped face."""
    pz, py = -n[1], n[0]; bm = bmesh.new(); rings = []
    for t in (t0, t1):
        rings.append([bm.verts.new(V(x, c[1] + n[1] * t + py * u, c[0] + n[0] * t + pz * u)) for x, u in poly])
    a, b = rings; k = len(poly); bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(k):
        j = (i + 1) % k; bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    from bmg import _obj
    return _obj(name, bm)

def slot_poly(x0, x1, w=SLOT_W):
    return rrect(x0, x1, -w / 2, w / 2, w / 2 - 0.002, 5)

def tear_poly(xc, r=0.075, apex=0.175):
    pts = [(xc + r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in range(40, 321, 20)]
    return [(xc, apex)] + pts

S2 = math.sqrt(0.5); CS, SN = math.cos(math.radians(22.5)), math.sin(math.radians(22.5))
FACE_C = (0.525, 0.505)                       # centre of the upper 45 deg face (z, y)
RIGHT_NORMALS = {'up': ((0.75, 0.28), (CS, SN)), 'lo': ((0.75, -0.30), (CS, -SN))}

def mlok_cutters(x_up, x_lo, x_bot, tag):
    """One M-LOK slot per row per side (x_* = slot start). Rows: upper corner, lower corner, 6 o'clock (bottom)."""
    cs = []
    for key, x0 in (('up', x_up), ('lo', x_lo)):
        (zc, yc), (nz, ny) = RIGHT_NORMALS[key]
        for s in (1, -1):
            cs.append(skew('c_%s%s%s' % (key, 'R' if s > 0 else 'L', tag), slot_poly(x0, x0 + SLOT_L), (s * zc, yc), (s * nz, ny), -0.35, 0.25))
    if x_bot is not None: cs.append(skew('c_bot' + tag, slot_poly(x_bot, x_bot + SLOT_L), (0, -0.76), (0, -1), -0.30, 0.25))
    return cs

def holes(xs, kind, tag):
    cs = []
    for s in (1, -1):
        for i, x in enumerate(xs):
            poly = [(px, s * pu) for px, pu in tear_poly(x)] if kind[i] == 't' else [(x + 0.065 * math.cos(math.radians(a)), 0.065 * math.sin(math.radians(a))) for a in range(0, 360, 30)]
            cs.append(skew('c_h%d%s%s' % (i, 'R' if s > 0 else 'L', tag), poly, (s * FACE_C[0], FACE_C[1]), (s * S2, S2), -0.30, 0.2))
    return cs

def rail_slots(centers, tag):
    return [box('c_rs%d%s' % (i, tag), x - 0.103, x + 0.103, RT - RS_DEPTH, RT + 0.2, -1, 1) for i, x in enumerate(centers)]

SEAM = 0.0015                                          # pieces overlap by 1.5 mil so no hairline shows between them after quantisation

def finish(ob, open_x, lip=None):
    """Bevel every crease except the edges lying in the open end planes (open_x = x values of the planes shared with a neighbour piece),
    then drop the end-cap faces there (the neighbour covers them) so the seam carries no stray normals."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    wl = bm.edges.layers.float.get('bevel_weight_edge') or bm.edges.layers.float.new('bevel_weight_edge')
    on = lambda e: any(all(abs(v.co.x - x) < 1e-5 for v in e.verts) for x in open_x)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(35) and not on(e): e[wl] = 1.0
    bm.to_mesh(ob.data); bm.free()
    for p_ in ob.data.polygons: p_.use_smooth = True
    m = ob.modifiers.new('bv', 'BEVEL'); m.width = 0.018; m.segments = 2; m.limit_method = 'WEIGHT'; m.use_clamp_overlap = True
    m.harden_normals = True; m.miter_outer = 'MITER_ARC'; apply_all(ob)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    caps = [f for f in bm.faces if any(all(abs(v.co.x - x) < 1e-5 for v in f.verts) for x in open_x)]
    bmesh.ops.delete(bm, geom=caps, context='FACES_ONLY'); bm.to_mesh(ob.data); bm.free()
    if lip is not None:                                # bigger chamfer around the free end face (x = lip), outer octagon and bore
        bm = bmesh.new(); bm.from_mesh(ob.data); wl = bm.edges.layers.float.get('bevel_weight_edge') or bm.edges.layers.float.new('bevel_weight_edge')
        for e in bm.edges: e[wl] = 1.0 if all(abs(v.co.x - lip) < 2e-3 for v in e.verts) else 0.0
        bm.to_mesh(ob.data); bm.free()
        m = ob.modifiers.new('lip', 'BEVEL'); m.width = 0.04; m.segments = 2; m.limit_method = 'WEIGHT'; m.harden_normals = True; apply_all(ob)
    ob.data.materials.append(material('anoBlack', (0.018, 0.019, 0.021), 0.35, 0.46, 0.3))
    return ob

def bore(x0, x1): return cyl('c_bore', ((x0 + x1) / 2, 0, 0), 'x', BORE, x1 - x0, 64)

# ---------------- mid: one slot cycle XM .. XM+P ----------------
a, b = XM - SEAM, XM + P + SEAM
mid = xprism('mid', FULL, a, b)
cuts = [bore(a - 0.1, b + 0.1)]
cuts += rail_slots([XM + k * LUG for k in range(0, 5)], 'm')
for c in (0,):
    o = c * P
    cuts += mlok_cutters(XM + 0.03 + o, XM + 0.40 + o, XM + 0.03 + o, 'm%d' % c)
    cuts += holes([XM + 0.197 + k * LUG + o for k in range(4)], 'rtrt', 'm%d' % c)
boolean(mid, cuts, 'DIFFERENCE')
finish(mid, [a, b])

# ---------------- rear: x 0 .. XM ----------------
rear = xprism('rear', FULL, 0, XM + SEAM)
cuts = [bore(-0.1, XM + 0.2)]
cuts += rail_slots([XM - k * LUG for k in range(0, 5)], 'r')
cuts.append(prism('c_wedge', [(-0.2, 0.98), (0.0, 1.0), (0.26, RT + 0.05), (-0.2, RT + 0.05)], -1, 1))      # sloped rear end of the rail
cuts.append(box('c_index', -0.1, 0.62, 0.60, 0.80, -0.10, 0.10))                                      # 12 o'clock index slot (anti-rotation key)
cuts += holes([1.24, 1.44], 'rr', 'r')                                                                # clamp-screw holes
boolean(rear, cuts, 'DIFFERENCE')
finish(rear, [XM + SEAM], lip=0.0)

# ---------------- fill: plain 1" sleeve (scaled in x by the app, no features along x) ----------------
fill = xprism('fill', PLAIN, -SEAM, 1 + SEAM)
boolean(fill, bore(-0.5, 1.5), 'DIFFERENCE')
finish(fill, [-SEAM, 1 + SEAM])

# ---------------- front: last 0.1", end chamfers ----------------
front = xprism('front', PLAIN, -SEAM, 0.1)
boolean(front, bore(-0.5, 0.2), 'DIFFERENCE')
finish(front, [-SEAM], lip=0.1)

parts = [rear, mid, fill, front]
print('TRIS', sum(tris(o) for o in parts), ' '.join('%s %d' % (o.name, tris(o)) for o in parts), 'VERTS', sum(len(o.data.vertices) for o in parts))
export_glb(out, parts)
print('WROTE', out)
