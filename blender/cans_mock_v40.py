"""v40 ROUGH mockups: suppressors (12 catalog parts, 12 GLBs).
Not wired into the app. Silhouette + major sub-shapes only: lathe bodies sized to published length/diameter, major steps
(QD collars / locking rings / direct-thread bases), tapered or stepped transitions, front end-cap shape, mount socket at the
rear and a bore at the front. Fine knurl, flutes, welds, small ports, dimples, text: detail pass. No logos or text.
Frame = blender/cans.py: x = 0 at the rear (mount) face, x = L at the front cap, y = 0 on the bore axis, +z right.
Silhouettes follow the v20 side traces (blender/cans/*.json: SureFire SB2, Dead Air Sandman S/L, Rugged Razor556, KAC MCQ-1) and
maker/dealer photos (HUXWRX, SilencerShop for SilencerCo Omega 300 / Saker 556 ASR, CGS Hyperion). Sources in refs.md (v40).
Usage: blender -b --python blender/cans_mock_v40.py -- <out.glb> <rc2|sb2|mini2|rc4|sands|sandl|razor|hux|omega|saker|hyp|mcq>"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'rc2'
reset()
# finish colours roughly as the app shows them: anoBlack / anoBlack2, RC4 cerakoteGrey, HUX + Hyperion titanium
FIN = {'black': ((0.035, 0.036, 0.040), 0.25, 0.5), 'grey': ((0.13, 0.135, 0.14), 0.2, 0.62),
       'titan': ((0.16, 0.165, 0.175), 0.55, 0.45), 'bore': ((0.006, 0.006, 0.006), 0.0, 0.8)}
MATS = {}
def M(ob, name):
    if name not in MATS: c, m, r = FIN[name]; MATS[name] = material(name, c, m, r)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat='black'):
    clean(ob); finish_normals(ob); M(ob, mat); parts.append(ob); return ob

def rot_x(ob, a):
    ob.rotation_euler = (a, 0, 0); apply_all(ob); return ob
def polyn(rf, n, rot=0.0):
    k = rf / math.cos(math.pi / n); return [(k * math.cos(rot + 2 * math.pi * (i + 0.5) / n), k * math.sin(rot + 2 * math.pi * (i + 0.5) / n)) for i in range(n)]
def flats(ob, x0, x1, rf, n, rot=0.0):
    """cut n wrench flats (across-flats radius rf) between x0..x1"""
    big = cyl('big', ((x0 + x1) / 2, 0, 0), 'x', 1.5, x1 - x0, 64); boolean(big, xprism('p', polyn(rf, n, rot), x0 - 0.01, x1 + 0.01)); boolean(ob, big)
def slots(ob, x0, x1, R, n, w, d, rot=0.0):
    """n axial slots w wide, d deep, cut into radius R between x0..x1 (coarse castellations / ratchet ring stand-in)"""
    cs = [rot_x(box('t', x0, x1, -w / 2, w / 2, R - d, R + 0.4), rot + 2 * math.pi * i / n) for i in range(n)]
    boolean(ob, cs)
def ring_ports(ob, L, rc, rp, n, depth, rot=0.0):
    """n round ports of radius rp on a circle rc, drilled depth into the front face at x = L"""
    cs = [cyl('p', (L - depth / 2 + 0.05, rc * math.cos(rot + 2 * math.pi * i / n), rc * math.sin(rot + 2 * math.pi * i / n)), 'x', rp, depth + 0.1, 20) for i in range(n)]
    boolean(ob, cs)

def body(outer, L, rb_rear=0.36, rb_front=0.17, sock=0.55, front_bore=0.45, mat='black'):
    """Lathe of the outer profile [(x, r), ...] from the rear face to the front face, closed through the rear mount socket
    and the front bore."""
    prof = [(0.0, rb_rear)] + outer + [(L, rb_front), (L - front_bore, rb_front), (L - front_bore, 0.0), (sock, 0.0), (sock, rb_rear)]
    return P(lathe_x('tube', prof, 96), mat)

# ---------------- SureFire SOCOM556 (Fast-Attach latch collar) ----------------
def socom(L, front, fin='black'):
    """Traced from SureFire's SB2 side profile: Fast-Attach collar r 0.75 from x 0.2 to 0.87, groove, tube r 0.71-0.72 tapering
    slightly to the front. Collar is a rounded octagon with the latch lever on top (+y)."""
    if front == 'flat':      # RC2 / SB2: slightly domed front rim, recessed face
        fe = [(L - 0.10, 0.70), (L - 0.03, 0.66), (L, 0.60), (L, 0.50), (L - 0.06, 0.46)]
    elif front == 'mini':    # Mini2: faceted (hex-ish) front rim, recessed face
        fe = [(L - 0.12, 0.71), (L - 0.03, 0.66), (L, 0.61), (L, 0.50), (L - 0.06, 0.46)]
    else:                    # RC4: tapered nose down to a smaller front face with stepped rings
        fe = [(L - 0.80, 0.71), (L - 0.45, 0.65), (L - 0.18, 0.55), (L - 0.04, 0.47), (L, 0.43), (L, 0.36), (L - 0.05, 0.33)]
    outer = [(0.0, 0.37), (0.03, 0.55), (0.12, 0.68), (0.20, 0.75), (0.87, 0.75), (0.93, 0.66), (0.97, 0.70), (1.02, 0.715)] + fe
    t = body(outer, L, 0.36, 0.20 if front != 'rc4' else 0.22, mat=fin)
    flats(t, 0.0, 0.88, 0.715, 8, math.pi / 8)          # collar: rounded octagon (approx)
    if front == 'mini': flats(t, L - 0.12, L + 0.01, 0.69, 6)
    # latch lever on top of the collar (plain block; hinge/spring detail later)
    lv = box('lever', 0.10, 0.70, 0.62, 0.80, -0.17, 0.17); bevel(lv, 0.03, 2, 30); P(lv, fin)
    return t

# ---------------- Dead Air Sandman-S / Sandman-L (KeyMo) ----------------
def sandman(L, fin='black'):
    """Traced from Dead Air side renders: rounded rear KeyMo nut r ~0.74 to x ~0.88, two thin spring rings ~0.95-1.15,
    body r ~0.73-0.75 (flutes are a detail-pass item), flat front with a small chamfer."""
    outer = [(0.0, 0.40), (0.06, 0.58), (0.16, 0.68), (0.26, 0.745), (0.86, 0.745), (0.90, 0.70),
             (0.95, 0.70), (0.97, 0.735), (1.02, 0.735), (1.04, 0.70), (1.09, 0.70), (1.11, 0.735), (1.16, 0.735), (1.20, 0.745),
             (L - 0.10, 0.745), (L - 0.03, 0.71), (L, 0.66), (L, 0.40), (L - 0.06, 0.36)]
    t = body(outer, L, 0.38, 0.20, mat=fin)
    slots(t, -0.01, 0.50, 0.745, 8, 0.17, 0.07)          # coarse castellations of the KeyMo nut (stand-in)
    return t

# ---------------- Rugged Razor556 ----------------
def razor():
    """Traced from Rugged's render (scaled to 6.4 in x 1.5 in): rear locking collar r 0.74 to x ~0.66, groove to ~0.92,
    scalloped grip band, straight tube, front cap with a toothed rim."""
    L = 6.4
    outer = [(0.0, 0.42), (0.06, 0.66), (0.12, 0.74), (0.64, 0.74), (0.68, 0.65), (0.90, 0.65), (0.95, 0.71),
             (1.95, 0.73), (L - 0.06, 0.74), (L, 0.70), (L, 0.42), (L - 0.08, 0.38)]
    t = body(outer, L, 0.38, 0.19)
    flats(t, 0.08, 0.62, 0.71, 10)                       # collar grip flats (coarse)
    slots(t, L - 0.10, L + 0.01, 0.74, 8, 0.12, 0.08)    # front-cap teeth (coarse stand-in)
    return t

# ---------------- HUXWRX Flow 556 Ti ----------------
def hux():
    """Published 6.8 in x 1.8 in. From HUXWRX's FDE 3/4 photo: stepped rear QD base (smaller, faceted), straight tube with
    shallow longitudinal panels, rounded front rim, front face with a ring of ports round the bore."""
    L, R = 6.8, 0.90
    outer = [(0.0, 0.50), (0.05, 0.66), (0.10, 0.70), (0.55, 0.70), (0.60, 0.80), (0.70, R), (L - 0.22, R),
             (L - 0.08, 0.86), (L, 0.78), (L, 0.30), (L - 0.10, 0.28)]
    t = body(outer, L, 0.45, 0.22, mat='titan')
    flats(t, 0.0, 0.56, 0.67, 8, math.pi / 8)            # rear QD base flats (approx)
    ring_ports(t, L, 0.58, 0.085, 16, 0.35)
    return t

# ---------------- SilencerCo Omega 300 (direct thread) ----------------
def omega():
    """Catalog 6.98 in x 1.57 in. SilencerShop photos: plain straight tube, flat rear with the direct-thread mount,
    front section with three ring grooves and a flat front cap with radial star slots."""
    L, R = 6.98, 0.785
    g = []
    for x in (L - 0.95, L - 0.75, L - 0.55):
        g += [(x, R), (x + 0.02, R - 0.045), (x + 0.08, R - 0.045), (x + 0.10, R)]
    outer = [(0.0, 0.50), (0.03, 0.74), (0.08, R), (L - 1.05, R)] + g + [(L - 0.04, R), (L, R - 0.04), (L, 0.30), (L - 0.06, 0.28)]
    t = body(outer, L, 0.42, 0.17)
    return t

# ---------------- SilencerCo Saker 556 ASR ----------------
def saker():
    """Catalog 6.8 in x 1.5 in (SilencerShop lists 6.4-7.3 in depending on front cap). Photos: rear ASR ratchet collar with a
    side latch, straight tube (waffle texture = detail pass), gently rounded/tapered front end."""
    L, R = 6.8, 0.75
    outer = [(0.0, 0.46), (0.03, 0.70), (0.06, 0.75), (0.62, 0.75), (0.66, 0.71), (0.72, 0.71), (0.76, R),
             (L - 0.55, R), (L - 0.25, 0.72), (L - 0.08, 0.66), (L, 0.55), (L, 0.30), (L - 0.08, 0.28)]
    t = body(outer, L, 0.42, 0.18)
    slots(t, 0.0, 0.30, 0.75, 24, 0.06, 0.035)           # ASR ratchet ring (coarse stand-in)
    return t

# ---------------- CGS Hyperion (titanium, direct thread) ----------------
def hyperion():
    """Published 9.5 in x 1.75 in. CGS photos: flat rear face with the threaded insert and a ring of holes, straight tube
    (milled flutes = detail pass), front end with a castellated crown."""
    L, R = 9.5, 0.875
    outer = [(0.0, 0.55), (0.03, 0.84), (0.08, R), (L - 0.12, R), (L - 0.03, 0.84), (L, 0.80), (L, 0.36), (L - 0.10, 0.32)]
    t = body(outer, L, 0.50, 0.20, mat='titan')
    slots(t, L - 0.22, L + 0.01, 0.875, 12, 0.14, 0.09)  # front crown castellations (coarse stand-in)
    return t

# ---------------- KAC 5.56 MCQ-1 (QDC) ----------------
def mcq():
    """Traced from KAC's side photo (4.43 in; collar reads 1.5 in): rear QDC collar to x ~1.47, narrower neck 1.5-1.9,
    body r ~0.71 (dimples = detail pass), conical nose to a small toothed front."""
    L = 4.43
    outer = [(0.0, 0.36), (0.04, 0.72), (0.07, 0.75), (0.24, 0.75), (0.30, 0.70), (1.46, 0.70), (1.51, 0.58), (1.86, 0.58),
             (1.99, 0.71), (4.10, 0.71), (4.20, 0.56), (4.32, 0.37), (L, 0.24), (L, 0.16), (L - 0.25, 0.15)]
    t = body(outer, L, 0.34, 0.15)
    flats(t, 0.30, 1.44, 0.67, 6)                        # QDC collar flats
    slots(t, 0.0, 0.22, 0.75, 6, 0.12, 0.05)
    return t

V = {'rc2': lambda: socom(6.4, 'flat'), 'sb2': lambda: socom(6.4, 'flat'), 'mini2': lambda: socom(5.0, 'mini'),
     'rc4': lambda: socom(6.3, 'rc4', 'grey'), 'sands': lambda: sandman(6.8), 'sandl': lambda: sandman(8.9),
     'razor': razor, 'hux': hux, 'omega': omega, 'saker': saker, 'hyp': hyperion, 'mcq': mcq}
V[VAR]()
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.z for o in parts for v in o.data.vertices]; zs = [v.co.y for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  dia %.3f  y %.3f..%.3f' % (min(xs), max(xs), max(max(ys) - min(ys), max(zs) - min(zs)), min(ys), max(ys)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
