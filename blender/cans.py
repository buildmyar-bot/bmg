"""v20 suppressors in Blender, app frame of can(): x = 0 at the rear (mount) face, x = L at the front cap, y = 0 on the bore, +z right.
One lathe builder (tube + rear mount + front cap) with per-family profiles traced from maker side photos and sized to published
length/diameter, plus deep features (flutes, ratchet teeth, castellations, dimples, ports: 0.05-0.08 in). Materials: tube, mount,
cap, bore. No logos or text. Sources/scales are in refs.md (v20)."""
import sys, math, bmesh
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
from bmg import _obj
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'rc2'
reset()
MATS = {}
COL = {'tube': (0.07, 0.07, 0.075), 'mount': (0.06, 0.06, 0.065), 'cap': (0.08, 0.08, 0.085), 'bore': (0.01, 0.01, 0.01)}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.5, 0.5)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat):
    clean(ob); finish_normals(ob); M(ob, mat); parts.append(ob); return ob
def polyn(rf, n, rot=0.0):
    k = rf / math.cos(math.pi / n); return [(k * math.cos(rot + 2 * math.pi * (i + 0.5) / n), k * math.sin(rot + 2 * math.pi * (i + 0.5) / n)) for i in range(n)]
def flats(ob, x0, x1, rf, n, rot=0.0):
    big = cyl('big', ((x0 + x1) / 2, 0, 0), 'x', 1.2, x1 - x0, 48); boolean(big, xprism('p', polyn(rf, n, rot), x0 - 0.01, x1 + 0.01)); boolean(ob, big)
def rot_x(ob, a):
    ob.rotation_euler = (a, 0, 0); apply_all(ob); return ob
def flutes(ob, x0, x1, R, n, w=0.14, d=0.06, rot=0.0):
    """n long round-ended flutes cut d deep into radius R (each cutter applied on its own)."""
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        for c in (box('f', x0, x1, -w / 2, w / 2, R - d, R + 0.3), cyl('e', (x0, 0, R - d + 0.15), 'z', w / 2, 0.3, 16), cyl('e', (x1, 0, R - d + 0.15), 'z', w / 2, 0.3, 16)):
            boolean(ob, rot_x(c, a))
def teeth(ob, x0, x1, R, n, w, d):
    """n axial slots (ratchet teeth / castellations) d deep, width w, between x0..x1."""
    cs = [rot_x(box('t', x0, x1, -w / 2, w / 2, R - d, R + 0.3), 2 * math.pi * i / n) for i in range(n)]
    boolean(ob, join(cs))
def ring_grooves(x, R, d=0.05, w=0.05):
    return [(x, R), (x, R - d), (x + w, R - d), (x + w, R)]
def front_face(L, R, bore=0.16, rec=0.08):
    """closing segment of a profile: front face recessed rec deep around a bore."""
    return [(L, R - 0.12), (L - rec, R - 0.2), (L - rec, bore), (L - 0.4, bore), (L - 0.4, 0.0)]
def can_lathe(prof):
    return lathe_x('tube', [(0.55, 0.0), (0.55, 0.34), (0.0, 0.34)] + prof, 64)   # rear mount socket, 0.55 deep
def bore(L, r=0.16):
    P(cyl('bore', (L - 0.42, 0, 0), 'x', r * 0.98, 0.02, 24), 'bore')

def socom(L):
    """SureFire SOCOM556 family, traced from SureFire's SB2 right profile (6.4 in x 1.5 in); RC2 / Mini2 / RC4 = same rear Fast-Attach
    mount and front cap at their published lengths."""
    R = 0.75
    prof = [(0.0, 0.42), (0.04, 0.58), (0.2, 0.73), (0.22, R), (0.72, R)] + \
           [(0.72, 0.70), (0.74, 0.70), (0.74, R), (0.95, R), (0.95, 0.68), (1.0, 0.68), (1.0, R), (L - 0.12, R), (L - 0.02, 0.70)] + front_face(L, 0.77)
    t = can_lathe(prof)
    flats(t, 0.22, 0.70, 0.71, 8, math.pi / 8)               # mount collar wrench flats
    teeth(t, 0.75, 0.94, R, 30, 0.05, 0.06)                   # ratchet teeth of the Fast-Attach latch ring
    boolean(t, box('latch', 0.18, 0.66, -0.22, 0.22, -0.9, -0.62))   # latch pocket (left side)
    for i in range(4): boolean(t, cyl('sp', (L, 0.45 * math.cos(i * math.pi / 2 + math.pi / 4), 0.45 * math.sin(i * math.pi / 2 + math.pi / 4)), 'x', 0.06, 0.16, 16))
    P(t, 'tube')
    P(box('lever', 0.24, 0.6, -0.15, 0.15, -0.72, -0.62), 'mount')
    bore(L)

def sandman(L, fl1, front):
    """Dead Air Sandman-S / -L, traced from Dead Air's side renders (S: 134 px/in from 6.8 in; L: 104 px/in from 8.9 in): castellated
    KeyMo nut, wave-spring rings, ten long flutes on the rear body, plain front section."""
    R = 0.75
    prof = [(0.0, 0.40), (0.05, 0.62), (0.22, 0.765), (0.86, 0.765), (0.88, 0.70)] + ring_grooves(0.92, 0.72, 0.04, 0.04) + \
           [(1.0, 0.72), (1.08, 0.72), (1.1, R)] + ring_grooves(front, R, 0.04, 0.04) + [(L - 0.1, R), (L - 0.02, 0.71)] + front_face(L, 0.77)
    t = can_lathe(prof)
    teeth(t, 0.0, 0.42, 0.765, 8, 0.16, 0.08)                 # nut castellations
    flats(t, 0.42, 0.86, 0.74, 12)                            # nut grip flats
    flutes(t, 1.4, fl1, R, 10, 0.22, 0.075)
    P(t, 'tube'); bore(L)

def razor():
    """Rugged Razor 556, traced from Rugged's product render (length scaled to the published 6.4 in, radius to 1.5 in)."""
    L, R = 6.4, 0.75
    prof = [(0.0, 0.45), (0.05, 0.68), (0.1, R), (0.6, R), (0.6, 0.71), (0.66, 0.71), (0.66, R)] + ring_grooves(3.45, R, 0.04, 0.05) + \
           ring_grooves(4.75, R, 0.04, 0.05) + [(5.6, R), (5.6, 0.71), (5.66, 0.71), (5.66, R), (L - 0.05, R), (L, 0.68)] + front_face(L, 0.8, 0.16, 0.1)
    t = can_lathe(prof)
    flats(t, 0.1, 0.58, 0.72, 10)                              # mount collar flats
    flutes(t, 0.75, 1.15, R, 10, 0.2, 0.06)                    # oval scallops behind the mount
    teeth(t, L - 0.35, L, R, 8, 0.12, 0.1)                     # front-cap tines
    P(t, 'tube'); bore(L)

def mcq():
    """KAC 5.56 MCQ-1, traced from KAC's side photo (110.6 px/in from the published 4.43 in; body reads 1.48 in): flatted QDC collar,
    neck, dimpled body, toothed front cone."""
    L, R = 4.43, 0.745
    prof = [(0.0, 0.5), (0.04, 0.80), (0.27, 0.80), (0.29, R), (1.45, R), (1.5, 0.62), (1.88, 0.62), (1.98, R), (4.15, R), (4.25, 0.5),
            (L, 0.22), (L, 0.15), (L - 0.3, 0.15), (L - 0.3, 0.0)]
    t = can_lathe(prof)
    flats(t, 0.3, 1.43, 0.7, 6)
    teeth(t, 0.0, 0.25, 0.80, 6, 0.14, 0.07)
    sp = []
    for j in range(7):
        x = 2.15 + j * 0.28
        for i in range(14):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / 14
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.075)
            bmesh.ops.translate(bm, verts=bm.verts, vec=V(x, (R + 0.015) * math.cos(a), (R + 0.015) * math.sin(a))); sp.append(_obj('d', bm))
    boolean(t, join(sp))
    teeth(t, 4.2, L + 0.01, 0.6, 8, 0.1, 0.12)
    P(t, 'tube')

def hux():
    """HUXWRX Flow 556 Ti: published 6.8 in x 1.8 in; shape from HUXWRX renders (approx): rounded rear, eight long shallow panels,
    front face with a ring of 18 ports around the bore."""
    L, R = 6.8, 0.9
    prof = [(0.0, 0.5), (0.08, 0.78), (0.3, R), (L - 0.2, R), (L - 0.05, 0.84), (L, 0.76), (L, 0.2), (L - 0.12, 0.2), (L - 0.12, 0.0)]
    t = can_lathe(prof)
    flutes(t, 1.0, 5.9, R, 8, 0.36, 0.08)
    boolean(t, join([cyl('p', (L, 0.58 * math.cos(2 * math.pi * i / 18), 0.58 * math.sin(2 * math.pi * i / 18)), 'x', 0.088, 1.4, 20) for i in range(18)]))
    P(t, 'tube'); bore(L + 0.3, 0.2)

def asr(L, R, knurl_rear):
    """SilencerCo ASR-mount cans (Omega 300, Saker 556 ASR): published lengths/diameters; mount collar with a ratchet ring and a
    wrench-flat front cap (approx; SilencerCo's site refused the fetch)."""
    prof = [(0.0, 0.45), (0.05, R - 0.06), (0.1, R), (0.95, R), (0.95, R - 0.05), (1.0, R - 0.05), (1.0, R), (L - 0.5, R), (L - 0.5, R - 0.05),
            (L - 0.46, R - 0.05), (L - 0.46, R), (L - 0.05, R), (L, R - 0.06)] + front_face(L, R + 0.02)
    t = can_lathe(prof)
    teeth(t, 0.12, 0.92, R, 36 if knurl_rear else 24, 0.045, 0.05)
    flats(t, L - 0.44, L - 0.02, R - 0.04, 8)
    P(t, 'tube'); bore(L)

def hyperion():
    """CGS Hyperion: published 9.5 in x 1.75 in, titanium; milled rear pockets from CGS photos (approx)."""
    L, R = 9.5, 0.875
    prof = [(0.0, 0.5), (0.05, 0.8), (0.12, R), (0.8, R), (0.8, R - 0.05), (0.85, R - 0.05), (0.85, R), (L - 0.1, R), (L, R - 0.08)] + front_face(L, R + 0.02)
    t = can_lathe(prof)
    teeth(t, 0.12, 0.78, R, 12, 0.12, 0.06)
    flutes(t, 1.1, 3.6, R, 6, 0.42, 0.11, math.pi / 6)
    flutes(t, 3.9, 4.5, R, 6, 0.42, 0.11, math.pi / 6)
    P(t, 'tube'); bore(L)

V2 = {'rc2': lambda: socom(6.4), 'sb2': lambda: socom(6.4), 'mini2': lambda: socom(5.0), 'rc4': lambda: socom(6.3),
      'sands': lambda: sandman(6.8, 4.8, 5.0), 'sandl': lambda: sandman(8.9, 4.75, 5.4), 'razor': razor, 'mcq': mcq, 'hux': hux,
      'omega': lambda: asr(6.98, 0.785, False), 'saker': lambda: asr(6.8, 0.75, True), 'hyp': hyperion}
V2[VAR]()
xs = [v.co.x for o in parts for v in o.data.vertices]; zs = [v.co.z for o in parts for v in o.data.vertices]
print('BMG', VAR, 'x %.3f..%.3f  dia %.3f' % (min(xs), max(xs), max(zs) - min(zs)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
