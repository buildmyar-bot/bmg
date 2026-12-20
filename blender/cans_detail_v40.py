"""v40 DETAIL PASS (approved v40 rough shapes -> detailed): suppressors (12 catalog parts, 12 GLBs).
Not wired into the app. Silhouette + major sub-shapes only: lathe bodies sized to published length/diameter, major steps
(QD collars / locking rings / direct-thread bases), tapered or stepped transitions, front end-cap shape, mount socket at the
rear and a bore at the front. Fine knurl, flutes, welds, small ports, dimples, text: detail pass. No logos or text.
Frame = blender/cans.py: x = 0 at the rear (mount) face, x = L at the front cap, y = 0 on the bore axis, +z right.
Silhouettes follow the v20 side traces (blender/cans/*.json: SureFire SB2, Dead Air Sandman S/L, Rugged Razor556, KAC MCQ-1) and
maker/dealer photos (HUXWRX, SilencerShop for SilencerCo Omega 300 / Saker 556 ASR, CGS Hyperion). Sources in refs.md (v40).
Usage: blender -b --python blender/cans_detail_v40.py -- <out.glb> <rc2|sb2|mini2|rc4|sands|sandl|razor|hux|omega|saker|hyp|mcq>"""
import sys, math
from mathutils import Vector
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


# ======================= DETAIL PASS helpers =======================
import bmesh
from bmg import _obj
def groove(ob, x, R, w=0.025, d=0.012, segs=96):
    """shallow circumferential groove (weld seam / band line) w wide, d deep, starting at x, into radius R"""
    boolean(ob, lathe_x('gr', [(x, R - d), (x, R + 0.3), (x + w, R + 0.3), (x + w, R - d)], segs))
def ring_band(x0, x1, R, h=0.012, segs=96):
    """slightly raised ring (weld bead) on radius R"""
    return lathe_x('wb', [(x0, R - 0.01), (x0 + 0.008, R + h), (x1 - 0.008, R + h), (x1, R - 0.01)], segs)
def sphere(name, c, r, u=10, v=6):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(c)); return _obj(name, bm)

# ---------------- SureFire SOCOM556 (Fast-Attach latch collar) ----------------
def socom(L, front, fin='black'):
    """Approved rough silhouette kept (SB2 side trace). Detail pass: Fast-Attach collar keeps the rounded-octagon flats and gets
    the latch housing with its release button and hinge pin, the index ring groove on the collar; tube gets the front weld band
    and a thin seam line; front face recessed with the flash-hider style notches of the SOCOM end cap.
    MINI2: faceted front rim with notches. RC4: tapered nose with stepped nose rings."""
    if front == 'flat':
        fe = [(L - 0.10, 0.70), (L - 0.03, 0.66), (L, 0.60), (L, 0.50), (L - 0.06, 0.46)]
    elif front == 'mini':
        fe = [(L - 0.12, 0.71), (L - 0.03, 0.66), (L, 0.61), (L, 0.50), (L - 0.06, 0.46)]
    else:
        fe = [(L - 0.80, 0.71), (L - 0.45, 0.65), (L - 0.18, 0.55), (L - 0.04, 0.47), (L, 0.43), (L, 0.36), (L - 0.05, 0.33)]
    outer = [(0.0, 0.37), (0.03, 0.55), (0.12, 0.68), (0.20, 0.75), (0.87, 0.75), (0.93, 0.66), (0.97, 0.70), (1.02, 0.715)] + fe
    t = body(outer, L, 0.36, 0.20 if front != 'rc4' else 0.22, mat=fin)
    flats(t, 0.0, 0.88, 0.715, 8, math.pi / 8)
    if front == 'mini': flats(t, L - 0.12, L + 0.01, 0.69, 6)
    groove(t, 0.74, 0.75, 0.03, 0.012)                    # collar index-ring groove
    if front == 'rc4':
        P(ring_band(L - 1.05, L - 0.98, 0.715, 0.008), fin)
    else:
        P(ring_band(L - 0.42, L - 0.35, 0.712, 0.008), fin)
        groove(t, L - 0.30, 0.71, 0.02, 0.008)
    if front == 'flat':
        slots(t, L - 0.16, L + 0.01, 0.62, 6, 0.15, 0.13, math.pi / 6)
    elif front == 'mini':
        slots(t, L - 0.16, L + 0.01, 0.64, 6, 0.14, 0.12, math.pi / 6)
    else:
        for (x, r) in ((L - 0.62, 0.685), (L - 0.34, 0.615), (L - 0.12, 0.51)):
            groove(t, x, r + 0.004, 0.022, 0.022)
        slots(t, L - 0.10, L + 0.01, 0.45, 4, 0.10, 0.08, math.pi / 4)
    lv = box('lever', 0.10, 0.70, 0.62, 0.80, -0.17, 0.17); bevel(lv, 0.03, 2, 30); P(lv, fin)
    btn = box('btn', 0.40, 0.62, 0.78, 0.835, -0.10, 0.10); bevel(btn, 0.015, 2, 30); P(btn, fin)
    pin = cyl('pin', (0.17, 0, 0.70), 'z', 0.035, 0.36, 16); P(pin, fin)
    return t

# ---------------- Dead Air Sandman-S / Sandman-L (KeyMo) ----------------
def sandman(L, fin='black'):
    """Approved rough silhouette kept. Detail pass: signature longitudinal body flutes (10, round-ended), KeyMo nut
    castellations with grip flats on its front half, front weld seam."""
    outer = [(0.0, 0.40), (0.06, 0.58), (0.16, 0.68), (0.26, 0.745), (0.86, 0.745), (0.90, 0.70),
             (0.95, 0.70), (0.97, 0.735), (1.02, 0.735), (1.04, 0.70), (1.09, 0.70), (1.11, 0.735), (1.16, 0.735), (1.20, 0.745),
             (L - 0.10, 0.745), (L - 0.03, 0.71), (L, 0.66), (L, 0.40), (L - 0.06, 0.36)]
    t = body(outer, L, 0.38, 0.20, mat=fin)
    slots(t, -0.01, 0.50, 0.745, 8, 0.17, 0.07)
    flats(t, 0.52, 0.85, 0.715, 12)
    f1 = 4.8 if L < 7.5 else 4.75
    w, d = 0.20, 0.06
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.2
        for c in (box('f', 1.45, f1, -w / 2, w / 2, 0.745 - d, 1.1), cyl('e', (1.45, 0, 0.745 - d + 0.18), 'z', w / 2, 0.36, 12), cyl('e', (f1, 0, 0.745 - d + 0.18), 'z', w / 2, 0.36, 12)):
            boolean(t, rot_x(c, a))
    groove(t, L - 0.32, 0.745, 0.02, 0.008)
    return t

# ---------------- Rugged Razor556 ----------------
def razor():
    """Approved rough silhouette kept. Detail pass: Dual Taper locking collar with rounded-oblong grip recesses, scalloped grip
    band behind the collar, body weld seam grooves, toothed front end cap."""
    L = 6.4
    outer = [(0.0, 0.42), (0.06, 0.66), (0.12, 0.74), (0.64, 0.74), (0.68, 0.65), (0.90, 0.65), (0.95, 0.71),
             (1.95, 0.73), (L - 0.06, 0.74), (L, 0.70), (L, 0.42), (L - 0.08, 0.38)]
    t = body(outer, L, 0.38, 0.19)
    cs = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        cs.append(rot_x(box('gp', 0.16, 0.56, -0.085, 0.085, 0.705, 1.1), a))
        cs.append(rot_x(cyl('ge', (0.16, 0, 0.9), 'z', 0.085, 0.4, 12), a))
        cs.append(rot_x(cyl('ge', (0.56, 0, 0.9), 'z', 0.085, 0.4, 12), a))
    boolean(t, cs)
    groove(t, 0.60, 0.74, 0.025, 0.02)
    w = 0.16
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        for c in (box('sc', 1.02, 1.82, -w / 2, w / 2, 0.70, 1.1), cyl('e', (1.02, 0, 0.86), 'z', w / 2, 0.3, 12), cyl('e', (1.82, 0, 0.86), 'z', w / 2, 0.3, 12)):
            boolean(t, rot_x(c, a))
    for x in (3.45, 4.75, 5.62):
        groove(t, x, 0.735, 0.03, 0.012)
    slots(t, L - 0.30, L + 0.01, 0.74, 8, 0.12, 0.09)
    return t

# ---------------- HUXWRX Flow 556 Ti (rebuilt after Chad's review, multi-angle SilencerShop studio photos) ----------------
def hux():
    """Published 6.8 in x 1.8 in. Side-profile trace (SilencerShop vertical studio shot, scaled to 6.8 in):
    rear QD base r ~0.685 from x 0 to ~0.45 with wrench flats, faceted shoulder tapering out to the body by x ~0.80,
    straight body r 0.90 (subtle printed panel texture = detail pass), front ogive from x ~6.0 rounding down to the
    chamfered front, tri-lobe flash-hider cap protruding to x 6.8. Front: ring of ~16 shaped teardrop vents cut into the
    ogive around the recessed tri-lobe centre."""
    L, R = 6.8, 0.90
    outer = [(0.0, 0.50), (0.02, 0.66), (0.06, 0.685), (0.42, 0.685), (0.50, 0.72), (0.62, 0.80), (0.74, 0.865),
             (0.84, R), (L - 0.82, R), (L - 0.62, 0.885), (L - 0.45, 0.845), (L - 0.30, 0.775), (L - 0.18, 0.67),
             (L - 0.10, 0.55), (L - 0.06, 0.47), (L - 0.06, 0.30), (L - 0.12, 0.28)]
    t = body(outer, L - 0.06, 0.45, 0.22, front_bore=0.40, mat='titan')
    flats(t, 0.0, 0.44, 0.655, 8, math.pi / 8)            # rear QD base wrench flats (approx count)
    lobe = []
    for i in range(3):
        a0 = math.pi / 2 + 2 * math.pi * i / 3
        for k in range(9):
            a = a0 + 2 * math.pi * k / 27
            rr = 0.42 + 0.10 * math.cos(3 * (a - math.pi / 2))
            lobe.append((rr * math.cos(a), rr * math.sin(a)))
    cap = xprism('trilobe', lobe, L - 0.30, L); bevel(cap, 0.02, 2, 30)
    boolean(cap, cyl('bore', (L - 0.15, 0, 0), 'x', 0.155, 0.6, 32))
    P(cap, 'titan')
    cs = []
    n = 16
    for i in range(n):
        c = cyl('v', (0, 0, 0.92), 'z', 0.075, 0.50, 20)
        c.scale = (4.2, 1.0, 1.0)
        apply_all(c)
        c.rotation_euler = (0, math.radians(-32), 0); apply_all(c)
        c.location = Vector((L - 0.40, 0, 0)); apply_all(c)
        rot_x(c, 2 * math.pi * i / n + math.pi / n)
        cs.append(c)
    boolean(t, cs)
    for x in (1.35, 2.75, 4.15, 5.45):                    # subtle printed contour bands
        groove(t, x, R, 0.035, 0.010)
    return t

# ---------------- SilencerCo Omega 300 with Anchor Brake (rebuilt) ----------------
def omega():
    """Catalog 6.98 in x 1.57 in (SilencerShop lists 7.08 in). Side-profile trace: rear direct-thread / Bravo base ring
    (stepped, spanner notches) x 0-0.22, smooth tube, Anchor Brake at the front ~1.02 in long: three separate discs
    (r ~0.745) stacked on a central core (r ~0.50) with deep open gaps between them, joined by posts; front disc face
    with radial brake slots and holes."""
    L, R = 6.98, 0.785
    B0 = L - 1.02
    outer = [(0.0, 0.50), (0.02, 0.76), (0.05, 0.78), (0.20, 0.78), (0.22, R), (B0, R), (B0, 0.50)]
    prof = [(0.0, 0.42)] + outer + [(B0 + 0.02, 0.50), (B0 + 0.02, 0.0), (0.55, 0.0), (0.55, 0.42)]
    t = P(lathe_x('tube', prof, 96), 'black')
    slots(t, -0.01, 0.20, 0.78, 8, 0.10, 0.045)          # rear wrench notches, a touch crisper
    groove(t, 0.30, R, 0.02, 0.008)                       # rear weld seam
    groove(t, B0 - 0.06, R, 0.02, 0.008)                  # seam where the Anchor Brake is welded on
    core = lathe_x('core', [(B0 - 0.01, 0.0), (L, 0.0), (L, 0.50), (B0 - 0.01, 0.50)], 64)
    boolean(core, cyl('bore', (L - 0.25, 0, 0), 'x', 0.17, 0.55, 32))
    P(core, 'black')
    Rd = 0.745
    discs = [(L - 0.17, L), (L - 0.52, L - 0.35), (L - 0.87, L - 0.70)]
    dl = []
    for a, b in discs:
        dl.append(lathe_x('disc', [(a, 0.45), (a, Rd - 0.015), (a + 0.015, Rd), (b - 0.015, Rd), (b, Rd - 0.015), (b, 0.45)], 96))
    cs = [rot_x(box('rs', L - 0.05, L + 0.01, -0.035, 0.035, 0.20, Rd - 0.06), 2 * math.pi * i / 6) for i in range(6)]
    cs += [cyl('h', (L - 0.02, 0.60 * math.cos(2 * math.pi * (i + 0.5) / 6), 0.60 * math.sin(2 * math.pi * (i + 0.5) / 6)), 'x', 0.045, 0.12, 16) for i in range(6)]
    boolean(dl[0], cs)
    for d in dl: P(d, 'black')
    for (a, b) in ((L - 0.70, L - 0.52), (L - 0.35, L - 0.17)):
        for i in range(4):
            P(rot_x(box('post', a - 0.01, b + 0.01, 0.42, 0.60, -0.05, 0.05), 2 * math.pi * i / 4 + math.pi / 4), 'black')
    return t

# ---------------- SilencerCo Saker 556 ASR ----------------
def saker():
    """Catalog 6.8 in x 1.5 in (SilencerShop lists 6.4-7.3 in depending on front cap). Photos: rear ASR ratchet collar with a
    side latch, straight tube (waffle texture = detail pass), gently rounded/tapered front end."""
    L, R = 6.8, 0.75
    outer = [(0.0, 0.46), (0.03, 0.70), (0.06, 0.75), (0.62, 0.75), (0.66, 0.71), (0.72, 0.71), (0.76, R),
             (L - 0.55, R), (L - 0.25, 0.72), (L - 0.08, 0.66), (L, 0.55), (L, 0.30), (L - 0.08, 0.28)]
    t = body(outer, L, 0.42, 0.18)
    slots(t, 0.0, 0.30, 0.75, 24, 0.06, 0.035)           # ASR ratchet ring
    groove(t, 0.36, 0.75, 0.03, 0.015); groove(t, 0.50, 0.75, 0.03, 0.015)   # ASR collar grooves
    lt = box('latch', 0.30, 0.66, 0.66, 0.80, -0.09, 0.09); bevel(lt, 0.02, 2, 30); P(lt, 'black')   # ASR side latch (top)
    cs = []                                               # waffle texture: shallow square pockets, staggered rows
    rows = 14; x0, x1 = 0.95, L - 0.75
    for j in range(rows):
        x = x0 + (x1 - x0) * (j + 0.5) / rows
        for i in range(16):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / 16
            cs.append(rot_x(box('w', x - 0.075, x + 0.075, -0.075, 0.075, R - 0.018, R + 0.2), a))
    boolean(t, cs)
    groove(t, L - 0.62, R, 0.02, 0.008)
    return t

# ---------------- CGS Hyperion (titanium, direct thread) (rebuilt) ----------------
def hyperion():
    """Published 9.5 in x 1.75 in (CGS; full-size, not Hyperion K). Side trace of the SilencerShop vertical studio shot
    (x = 0 at the rear end of the 5/8x24 threaded boss): threaded boss x 0-0.5 r ~0.33, stepped rear base to the body,
    rear section x ~0.7-3.7 with longitudinal angular flutes/scallops (chevron ends), smooth middle, raised stepped
    block band x ~5.9-6.5, smooth front section, front end cap with a notched rim. The studio photos show the fluted
    section on the rear half, next to the threaded mount."""
    L, R = 9.5, 0.875
    prof = [(0.0, 0.20), (0.0, 0.31), (0.47, 0.31), (0.50, 0.40), (0.53, 0.80), (0.58, R), (L - 0.10, R),
            (L - 0.02, 0.84), (L, 0.80), (L, 0.20), (L - 0.45, 0.18), (L - 0.45, 0.0), (0.55, 0.0), (0.55, 0.20)]
    t = P(lathe_x('tube', prof, 96), 'titan')
    cs = []
    for i in range(8):
        c = box('fl', 0.95, 3.62, -0.20, 0.20, R - 0.055, R + 0.3)
        rot_x(c, 2 * math.pi * i / 8); cs.append(c)
    boolean(t, cs)
    for k in range(3):                                    # threaded-boss thread lines (coarse)
        groove(t, 0.08 + k * 0.13, 0.31, 0.03, 0.012, 48)
    groove(t, 3.85, R, 0.02, 0.008)
    band = lathe_x('band', [(5.88, R - 0.02), (5.90, R + 0.025), (6.45, R + 0.025), (6.47, R - 0.02)], 96)
    cs = [rot_x(box('bg', 5.80, 6.55, -0.045, 0.045, R - 0.005, R + 0.3), 2 * math.pi * (i + 0.5) / 12) for i in range(12)]
    boolean(band, cs); P(band, 'titan')
    slots(t, L - 0.16, L + 0.01, 0.875, 12, 0.12, 0.07)
    return t

# ---------------- KAC 5.56 MCQ-1 (QDC) (rebuilt) ----------------
def mcq():
    """Traced from KAC's side photo scaled to 4.43 in OAL: rear QDC collar (crenellated rear rim, sculpted recessed
    flats/windows) dia ~1.50-1.61 to x ~1.42, thin ring, narrower neck dia ~1.24 from ~1.50 to ~1.88, tapered shoulder
    to the body dia ~1.52 at ~2.0, straight dimpled body (dimples = detail pass) to ~4.08, short blunt chamfered PRT
    nose over the last ~0.35 in down to a small slotted front ~0.45 dia."""
    L = 4.43
    outer = [(0.0, 0.40), (0.03, 0.78), (0.06, 0.805), (0.20, 0.80), (0.24, 0.75), (1.36, 0.75), (1.40, 0.72), (1.45, 0.745),
             (1.48, 0.745), (1.50, 0.62), (1.86, 0.62), (2.00, 0.76), (4.08, 0.76),
             (4.16, 0.70), (4.24, 0.59), (4.31, 0.47), (4.38, 0.33), (L, 0.24), (L, 0.16), (L - 0.25, 0.15)]
    t = body(outer, L, 0.36, 0.15)
    slots(t, -0.01, 0.14, 0.805, 6, 0.16, 0.05)
    cs = [rot_x(box('win', 0.40, 1.22, -0.20, 0.20, 0.725, 1.0), 2 * math.pi * i / 6) for i in range(6)]
    boolean(t, cs)
    sp = []
    for j in range(6):
        x = 2.18 + j * 0.31
        for i in range(14):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / 14
            sp.append(sphere('d', (x, 0.775 * math.cos(a), 0.775 * math.sin(a)), 0.07, 8, 5))
    boolean(t, sp)
    cs = [rot_x(box('ps', L - 0.30, L + 0.01, -0.035, 0.035, 0.17, 0.9), 2 * math.pi * i / 3 + math.pi / 2) for i in range(3)]
    boolean(t, cs)
    return t

V = {'rc2': lambda: socom(6.4, 'flat'), 'sb2': lambda: socom(6.4, 'flat'), 'mini2': lambda: socom(5.0, 'mini'),
     'rc4': lambda: socom(6.3, 'rc4', 'grey'), 'sands': lambda: sandman(6.8), 'sandl': lambda: sandman(8.9),
     'razor': razor, 'hux': hux, 'omega': omega, 'saker': saker, 'hyp': hyperion, 'mcq': mcq}
V[VAR]()
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.z for o in parts for v in o.data.vertices]; zs = [v.co.y for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  dia %.3f  y %.3f..%.3f' % (min(xs), max(xs), max(max(ys) - min(ys), max(zs) - min(zs)), min(ys), max(ys)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
