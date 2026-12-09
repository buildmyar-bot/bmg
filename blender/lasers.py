"""v22 aiming lasers / illuminators in Blender, app frame of laserBox(): x centred (+x muzzle), y = 0 on the rail top, +z right.
Overall L x W x H from the makers' spec tables: Holosun LE321-GR 3.7 x 2.24 x 1.46 in, LE221-GR 3.43 x 1.77 x 1.34 in, LE420-GR
3.66 x 3.07 x 1.46 in (holosun.com); Steiner DBAL-I2 3.82 x 2.76 x 1.71 in (steiner-optics.com spec table, 504xx models, approx).
Holosun housings are moulded: the lobes (rear battery housing, top ridge, emitter shrouds, side cap boss) are fused with a voxel
remesh + Laplacian smooth (organic()), then the bores, panels and hardware are cut / added crisp. Feature layout (side battery
cap, flip cover on the laser aperture, deep-bezel illuminator, top bosses, QD clamp + tension lever) follows the makers' 3/4 photos,
which show the cap side facing +z: approx. Materials: body, knurl, glass, lens, reflector, screw. No text."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'le321'
reset()
MATS = {}
COL = {'body': (0.06, 0.06, 0.065), 'knurl': (0.05, 0.05, 0.055), 'glass': (0.6, 0.65, 0.7), 'lens': (0.1, 0.13, 0.22), 'reflector': (0.75, 0.75, 0.75), 'screw': (0.15, 0.15, 0.16)}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.5, 0.4)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=2, smooth=True):
    clean(ob)
    if bev: bevel(ob, bev, segs, 35)
    if smooth: finish_normals(ob)
    else:
        for p in ob.data.polygons: p.use_smooth = True
    M(ob, mat); parts.append(ob); return ob
def ring_cuts(name, c, r, ln, n=24, cr=0.03):
    return join([cyl(name, (c[0], c[1] + r * math.sin(2 * math.pi * i / n), c[2] + r * math.cos(2 * math.pi * i / n)), 'x', cr, ln, 8) for i in range(n)])
def fluted(name, c, axis, r, ln, n=16):
    k = cyl(name, c, axis, r, ln, 40)
    if axis == 'y': cs = [cyl('g', (c[0] + (r + 0.012) * math.cos(2 * math.pi * i / n), c[1], c[2] + (r + 0.012) * math.sin(2 * math.pi * i / n)), 'y', 0.03, ln + 0.1, 8) for i in range(n)]
    else: cs = [cyl('g', (c[0] + (r + 0.012) * math.cos(2 * math.pi * i / n), c[1] + (r + 0.012) * math.sin(2 * math.pi * i / n), c[2]), 'z', 0.03, ln + 0.1, 8) for i in range(n)]
    boolean(k, join(cs)); return k
def clamp(x0, x1, lever_side=-1):
    """Integrated QD rail clamp: jaw block under the housing and a flat tension lever lying along the side."""
    cl = prism('cl', rounded_poly([(x0, -0.15), (x1, -0.15), (x1, 0.34), (x0, 0.34)], 0.06, 3), -0.5, 0.5)
    boolean(cl, box('rc', x0 - 1, x1 + 1, -0.3, 0.0, -0.42, 0.42)); boolean(cl, box('rs', -0.09, 0.09, -0.3, 0.05, -0.6, 0.6))
    P(cl, 'body', 0.03)
    zl = lever_side * 0.56
    lv = prism('lv', rounded_poly([(x0 + 0.05, -0.08), (x1 + 0.35, -0.02), (x1 + 0.35, 0.16), (x0 + 0.05, 0.2)], [0.1, 0.08, 0.08, 0.1], 4), *sorted((zl, zl + lever_side * 0.09)))
    boolean(lv, join([box('lr', x1 + 0.05 + k * 0.07, x1 + 0.08 + k * 0.07, -0.1, 0.3, *sorted((zl + lever_side * 0.07, zl + lever_side * 0.12))) for k in range(4)]))
    P(lv, 'body', 0.02)
    P(cyl('lp', (x0 + 0.2, 0.06, zl + lever_side * 0.1), 'z', 0.09, 0.06, 20), 'screw', 0.01)

if VAR != 'dbal':
    # ---------------- Holosun family ----------------
    S = {'le321': dict(L=3.7, W=2.24, H=1.46, em=[('laser', 0.5, 0.42), ('illum', -0.5, 0.46)]),
         'le221': dict(L=3.43, W=1.77, H=1.34, em=[('illum', 0.42, 0.36), ('laser', -0.33, 0.34)]),
         'le420': dict(L=3.66, W=3.07, H=1.46, em=[('laser', 0.95, 0.42), ('illum', 0.0, 0.46), ('light', -0.98, 0.5)])}[VAR]
    L, W, Ht = S['L'], S['W'], S['H']
    xf = L / 2                                                  # emitter fronts
    xr = -L / 2 + 0.12                                          # housing rear (rear knurled port adds 0.12)
    xh = xf - 0.95                                              # housing front; shrouds run forward from here
    yb, yt = 0.28, Ht - 0.1                                     # housing bottom / top (top bosses add 0.1)
    yc = 0.82 if Ht > 1.4 else 0.76                             # emitter axis height
    zR = W / 2 - 0.12; zL = -W / 2                              # right face (+ cap boss 0.12) / left face
    prim = [box('h', xr, xh + 0.2, yb, yt - 0.18, zL + 0.05, zR - 0.02),
            cyl('ridge', ((xr + xh) / 2 - 0.1, yt - 0.3, zL + 0.45), 'x', 0.3, xh - xr - 0.2, 24),   # raised ridge along the left top
            cyl('hump', (xr + 0.75, yt - 0.33, zR - 0.55), 'y', 0.42, 0.6, 32),                   # rear top hump (coin cap)
            cyl('capboss', (xr + 0.55, yc + 0.02, zR - 0.1), 'z', 0.36, 0.3, 32)]                 # side battery-cap boss
    for kind, z, r in S['em']:
        prim.append(cyl('sh', ((xh - 0.4 + xf - 0.35) / 2, yc, z), 'x', r + 0.06, xf - 0.35 - xh + 0.4, 32))   # emitter shroud
    body = join(prim)
    organic(body, 0.028, 14, 0.9, 0.3)
    # side panel recess on the right face, behind the shroud, and a front-to-back parting groove
    boolean(body, prism('pn', rounded_poly([(xr + 1.0, yb + 0.15), (xh - 0.2, yb + 0.15), (xh - 0.2, yt - 0.45), (xr + 1.0, yt - 0.45)], 0.12, 4), zR - 0.05, zR + 0.4))
    boolean(body, xprism('pg', [(zL - 0.3, yb + 0.06), (zR + 0.3, yb + 0.06), (zR + 0.3, yb + 0.1), (zL - 0.3, yb + 0.1)], xr - 0.2, xh - 0.1))
    for kind, z, r in S['em']:
        boolean(body, cyl('bo', (xf, yc, z), 'x', r - 0.02, 1.0, 40))
    P(body, 'body', smooth=False)
    # emitter heads
    for kind, z, r in S['em']:
        x0 = xf - 0.42
        hd = cyl('hd', ((x0 + xf) / 2, yc, z), 'x', r + 0.05, xf - x0, 48)
        boolean(hd, cyl('hb', (xf, yc, z), 'x', r - 0.06, 0.6 if kind != 'laser' else 0.3, 48))      # deep bezel bore
        if kind != 'laser': boolean(hd, ring_cuts('rc', (xf - 0.2, yc, z), r + 0.065, 0.28, 28, 0.028))  # grip ribs on the bezel
        P(hd, 'body', 0.015)
        if kind == 'laser':
            P(cyl('lw', (xf - 0.14, yc, z), 'x', r - 0.06, 0.02, 40), 'lens')
            for dz in (-0.12, 0.12): P(cyl('ap', (xf - 0.12, yc + 0.05, z + dz), 'x', 0.07, 0.02, 20), 'glass')
            # flip cover, opened out to the side (hinge on the outboard top edge), with a thumb tab
            s = 1 if z >= 0 else -1; zc = z + s * (r + 0.1)
            if s < 0: pass
            cx = xf - r - 0.05; cy = yc - 0.25                      # swung out and down against the side of the head
            cv = cyl('cv', (cx, cy, zc), 'z', r + 0.07, 0.08, 48)
            boolean(cv, cyl('cvr', (cx, cy, zc + s * 0.05), 'z', r - 0.02, 0.06, 48))       # dished inside
            tab = prism('tab', rounded_poly([(cx - 0.15, cy - r - 0.25), (cx + 0.15, cy - r - 0.25), (cx + 0.1, cy - r + 0.1), (cx - 0.1, cy - r + 0.1)], 0.06, 3), *sorted((zc - 0.04, zc + 0.04)))
            boolean(cv, tab, 'UNION'); P(cv, 'body', 0.02)
            P(cyl('hg', (xf - 0.05, yc + r * 0.55, z + s * (r + 0.04)), 'y', 0.07, 0.3, 16), 'body', 0.01)        # hinge knuckle
        else:
            rf = lathe_x('rf', [(xf - 0.42, 0.06), (xf - 0.08, r - 0.07), (xf - 0.1, r - 0.05), (xf - 0.44, 0.08)], 40); rf.location = V(0, yc, z); apply_all(rf)
            P(rf, 'reflector' if kind == 'light' else 'lens')
            P(cyl('gl', (xf - 0.09, yc, z), 'x', r - 0.06, 0.015, 40), 'glass')
    # side battery cap (raised, rounded, coin slot) on the right face
    cap = cyl('cap', (xr + 0.55, yc + 0.02, zR + 0.06), 'z', 0.27, 0.12, 40)
    boolean(cap, box('slot', xr + 0.38, xr + 0.72, yc - 0.005, yc + 0.045, zR + 0.08, zR + 0.3)); P(cap, 'screw', 0.03, 3)
    # top: coin-slot cap on the hump, fluted selector knob on the ridge, small momentary button near the front
    tc = cyl('tc', (xr + 0.75, yt + 0.02, zR - 0.55), 'y', 0.24, 0.12, 40)
    boolean(tc, box('ts', xr + 0.6, xr + 0.9, yt + 0.05, yt + 0.2, zR - 0.575, zR - 0.525)); P(tc, 'screw', 0.03, 3)
    P(fluted('kn', (xh - 0.55, yt + 0.0, zL + 0.5), 'y', 0.27, 0.2), 'knurl', 0.02)
    P(cyl('bt', (xh - 0.05, yt - 0.02, zL + 0.75), 'y', 0.09, 0.22, 20), 'screw', 0.02)
    # rear knurled remote-cable port
    rp = cyl('rp', (xr - 0.06, yc + 0.18, zR - 0.45), 'x', 0.17, 0.14, 32); boolean(rp, ring_cuts('rpc', (xr - 0.06, yc + 0.18, zR - 0.45), 0.18, 0.2, 18, 0.025)); P(rp, 'knurl', 0.01)
    clamp(-0.7, 0.4, -1)
else:
    # ---------------- Steiner DBAL-I2: squared housing, stepped front, angled top, battery tube on the left ----------------
    L, W, Ht = 3.82, 2.76, 1.71
    xr, xf = -L / 2, L / 2 - 0.07; yb, yt = 0.3, Ht - 0.14
    zL, zR = -W / 2 + 0.42, W / 2                               # main housing; the battery tube adds 0.42 on the left
    hs = prism('hs', [(xr, yb), (xf - 0.35, yb), (xf - 0.35, yt - 0.45), (xf - 0.75, yt - 0.45), (xf - 0.95, yt), (xr + 0.55, yt), (xr, yt - 0.35)], zL, zR)
    bevel(hs, 0.07, 3, 30)
    lo = prism('lo', [(xf - 0.4, yb), (xf, yb), (xf, yb + 0.62), (xf - 0.4, yb + 0.62)], zL + 0.08, zR - 0.08); bevel(lo, 0.06, 3, 30)  # lower front step
    boolean(hs, lo, 'UNION')
    for s in (1,):                                              # right side panel recess
        boolean(hs, prism('pn', rounded_poly([(xr + 0.4, yb + 0.15), (xf - 0.6, yb + 0.15), (xf - 0.6, yt - 0.25), (xr + 0.4, yt - 0.25)], 0.08, 3), zR - 0.04, zR + 0.3))
    em = [(zR - 0.48, 0.28), (zR - 1.18, 0.24)]                 # IR illuminator (focus head), laser aperture block
    for z, r in em: boolean(hs, cyl('bo', (xf, yb + 0.31, z), 'x', r - 0.04, 0.5, 40))
    P(hs, 'body')
    for i, (z, r) in enumerate(em):                             # knurled aperture covers / focus rings
        k = cyl('kr', (xf + 0.07, yb + 0.31, z), 'x', r + 0.06, 0.18, 48); boolean(k, cyl('kb', (xf + 0.07, yb + 0.31, z), 'x', r - 0.05, 0.4, 48))
        boolean(k, ring_cuts('kc', (xf + 0.07, yb + 0.31, z), r + 0.07, 0.24, 26, 0.025)); P(k, 'knurl', 0.012)
        P(cyl('kl', (xf - 0.06, yb + 0.31, z), 'x', r - 0.05, 0.015, 40), 'lens' if i else 'glass')
    # upper front face: two small visible/IR laser windows
    for z in (zR - 0.55, zR - 0.95):
        w_ = cyl('lw', (xf - 0.36, yt - 0.7, z), 'x', 0.11, 0.08, 24); boolean(w_, cyl('lwh', (xf - 0.3, yt - 0.7, z), 'x', 0.06, 0.1, 20)); P(w_, 'body', 0.01)
    # battery tube along the left side with a knurled cap at the rear
    bt = cyl('bt', (-0.15, yb + 0.42, -W / 2 + 0.38), 'x', 0.38, L - 0.9, 40); P(bt, 'body', 0.03)
    bc = cyl('bc', (xr + 0.32, yb + 0.42, -W / 2 + 0.38), 'x', 0.38, 0.22, 40); boolean(bc, ring_cuts('bcc', (xr + 0.32, yb + 0.42, -W / 2 + 0.38), 0.39, 0.3, 24, 0.03)); P(bc, 'knurl', 0.015)
    # angled top: rotary mode selector with a pointer fin, two guarded toggle switches, adjuster screws
    rk = fluted('rk', (xr + 0.35, yt - 0.02, zR - 0.5), 'y', 0.3, 0.16, 18)
    boolean(rk, box('fin', xr + 0.1, xr + 0.6, yt + 0.04, yt + 0.08, zR - 0.54, zR - 0.46), 'UNION'); P(rk, 'knurl', 0.015)
    for k, z in enumerate((zR - 1.05, zR - 1.45)):
        g = prism('gd', rounded_poly([(xr + 0.5, yt - 0.05), (xr + 0.95, yt - 0.05), (xr + 0.95, yt + 0.06), (xr + 0.5, yt + 0.06)], 0.04, 2), z - 0.17, z + 0.17)
        boolean(g, box('gc', xr + 0.55, xr + 0.9, yt - 0.02, yt + 0.2, z - 0.1, z + 0.1)); P(g, 'body', 0.01)
        P(bar('tg', (xr + 0.72, yt - 0.02), (xr + 0.62 + 0.2 * k, yt + 0.09), 0.035, 0.07, 0.03), 'screw', 0.0)
    for x, z in ((xf - 1.3, zR - 0.6), (xf - 1.3, zR - 1.2)):
        sc = cyl('adj', (x, yt + 0.01, z), 'y', 0.14, 0.1, 24); boolean(sc, box('as', x - 0.1, x + 0.1, yt + 0.03, yt + 0.2, z - 0.02, z + 0.02)); P(sc, 'screw', 0.01)
    clamp(-0.75, 0.55, 1)
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.y for o in parts for v in o.data.vertices]; zs = [v.co.z for o in parts for v in o.data.vertices]
print('BMG', VAR, 'L %.2f W %.2f H %.2f' % (max(xs) - min(xs), max(ys) - min(ys), max(zs)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
