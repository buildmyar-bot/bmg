"""v21 back-up iron sights in Blender, app frame of rearSight()/frontSight(): origin on the rail top, x along the bore (+ muzzle),
y up, +z right; sights shown deployed. Published: Magpul MBUS 3 rear - aperture centre 1.42 in over the rail, ~0.55 in stowed;
MBUS Pro rear - aperture 1.42 in, 0.07 / 0.19 in apertures, 2.1 in long and ~0.38 in tall stowed (magpul.com). Scalarworks PEAK/01
(fixed) and PEAK/02 (folding): no drawings published; A-frame outlines from Scalarworks' photos, aperture/post height 1.42 in to
match (approx). Materials: body, knob, steel. No logos or text."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; VAR = argv[1] if len(argv) > 1 else 'mbus3'
reset()
MATS = {}
COL = {'body': (0.07, 0.07, 0.075), 'knob': (0.05, 0.05, 0.055), 'steel': (0.3, 0.3, 0.32)}
def M(ob, name):
    if name not in MATS: MATS[name] = material(name, COL[name], 0.4, 0.5)
    ob.data.materials.append(MATS[name]); return ob
parts = []
def P(ob, mat, bev=0.0, segs=1):
    clean(ob)
    if bev: bevel(ob, bev, segs, 35)
    finish_normals(ob); M(ob, mat); parts.append(ob); return ob
AY = 1.42                                                       # aperture centre / post tip over the rail
def fluted(name, c, axis, r, ln, n=14):
    k = cyl(name, c, axis, r, ln, 40)
    cs = []
    for i in range(n):
        a = 2 * math.pi * i / n
        if axis == 'z': cs.append(cyl('g', (c[0] + (r + 0.01) * math.cos(a), c[1] + (r + 0.01) * math.sin(a), c[2]), 'z', 0.028, ln + 0.1, 8))
        else: cs.append(cyl('g', (c[0], c[1] + (r + 0.01) * math.cos(a), c[2] + (r + 0.01) * math.sin(a)), 'x', 0.028, ln + 0.1, 8))
    boolean(k, join(cs)); return k
def base(x0, x1, top, w=0.92, slots=()):
    b = prism('base', rounded_poly([(x0, -0.15), (x1, -0.15), (x1, top - 0.05), (x1 - 0.08, top), (x0 + 0.08, top), (x0, top - 0.05)], 0.03, 2), -w / 2, w / 2)
    boolean(b, box('rail', x0 - 0.1, x1 + 0.1, -0.3, 0.0, -0.42, 0.42)); boolean(b, box('lug', -0.09, 0.09, -0.3, 0.02, -0.6, 0.6))
    for (sx0, sx1) in slots: boolean(b, box('sl', sx0, sx1, 0.12, top + 0.1, -w / 2 - 0.1, w / 2 + 0.1))   # PEAK: open lightening cuts across the base
    P(b, 'body', 0.025)
    P(fluted('ck', (0.0, -0.02, w / 2 + 0.08), 'z', 0.2, 0.14), 'knob', 0.01)                              # clamp knob, right side
def aperture_drum(x, y, r=0.17, ln=0.3, holes=(0.035,)):
    d = cyl('ap', (x, y, 0), 'x', r, ln, 40)
    for h in holes: boolean(d, cyl('aph', (x, y, 0), 'x', h, ln + 0.2, 20))
    return d
if VAR in ('mbus3', 'mbuspro'):
    pro = VAR == 'mbuspro'
    base(-0.75 if pro else -0.65, 0.6 if pro else 0.65, 0.22 if pro else 0.33, 0.86 if pro else 0.92)
    lx = -0.3; t = 0.12 if pro else 0.22                       # leaf: plate standing at x = lx, thickness t
    wb, wt = (0.62, 0.5) if pro else (0.86, 0.7)
    if not pro:                                                 # MBUS 3: tall hinge housing over the rear of the base
        hh = prism('hh', rounded_poly([(-0.62, 0.25), (0.3, 0.25), (0.3, 0.48), (0.1, 0.58), (-0.62, 0.58)], [0.02, 0.02, 0.08, 0.1, 0.08], 4), -0.46, 0.46)
        boolean(hh, box('hs', -0.5, 0.05, 0.4, 0.7, -0.3, 0.3)); P(hh, 'body', 0.03)
    sec = rounded_poly([(-wb / 2, 0.2), (wb / 2, 0.2), (wt / 2, AY + 0.12), (0.12, AY + 0.25), (-0.12, AY + 0.25), (-wt / 2, AY + 0.12)], [0.03, 0.03, 0.08, 0.06, 0.06, 0.08], 4)
    leaf = xprism('leaf', sec, lx - t / 2 - 0.15, lx + t / 2 + 0.15)
    tb = 0.3 if pro else 0.34                                   # side view: wedge, thick at the hinge, thin at the aperture
    boolean(leaf, prism('wedge', rounded_poly([(lx - tb / 2, 0.15), (lx + tb / 2, 0.15), (lx + t / 2, AY - 0.25), (lx + t / 2, AY + 0.3), (lx - t / 2, AY + 0.3), (lx - t / 2, AY - 0.25)], [0, 0, 0.1, 0, 0, 0.1], 4), -1, 1), 'INTERSECT')
    if pro:                                                     # MBUS Pro: two triangular windows either side of a centre web (X frame)
        for s in (1, -1):
            boolean(leaf, xprism('w', rounded_poly([(s * 0.06, 0.45), (s * 0.24, 0.45), (s * 0.18, AY - 0.25), (s * 0.06, AY - 0.25)] if s > 0 else
                                                   [(s * 0.24, 0.45), (s * 0.06, 0.45), (s * 0.06, AY - 0.25), (s * 0.18, AY - 0.25)], 0.03, 3), lx - 0.3, lx + 0.3))
    else:                                                       # MBUS 3: open rectangular window under the aperture, windage screw inside
        boolean(leaf, xprism('w', rounded_poly([(-0.22, 0.5), (0.22, 0.5), (0.2, AY - 0.22), (-0.2, AY - 0.22)], 0.06, 4), lx - 0.3, lx + 0.3))
        P(cyl('ws', (lx, AY - 0.36, 0), 'z', 0.07, 0.44, 16), 'steel')
    boolean(leaf, cyl('aph', (lx, AY, 0), 'x', 0.035, 1, 20))
    P(leaf, 'body', 0.02)
    P(cyl('hinge', (lx + 0.05, 0.3, 0), 'z', 0.12, wb + 0.04, 24), 'body', 0.01)
    P(fluted('wk', (lx, AY - 0.02, -wt / 2 - 0.08), 'z', 0.17 if not pro else 0.13, 0.14), 'knob', 0.01)   # windage knob, left
    if not pro: P(fluted('hk', (lx + 0.2, 0.35, -wb / 2 - 0.06), 'z', 0.15, 0.1), 'knob', 0.01)
else:
    front = VAR.endswith('f'); fold = VAR.startswith('peak02')
    x0, x1 = (-0.55, 0.55) if front else (-0.6, 0.6)
    base(x0, x1, 0.25, 0.84, slots=((x0 + 0.15, x0 + 0.27), (x1 - 0.27, x1 - 0.15)) if not fold else ())
    W = 0.62 if not fold else 0.42
    if not fold:                                                # PEAK/01: A-frame tower, big triangular window through the side
        top = AY + (0.0 if front else 0.2)
        tw = prism('tw', rounded_poly([(x0 + 0.12, 0.2), (x1 - 0.12, 0.2), (0.12, top), (-0.12, top)], [0.02, 0.02, 0.06, 0.06], 4), -W / 2, W / 2)
        boolean(tw, prism('win', rounded_poly([(x0 + 0.33, 0.42), (x1 - 0.33, 0.42), (0.0, top - 0.42)], 0.06, 4), -1, 1))
        if front:                                               # ears around the post
            boolean(tw, box('pg', -0.5, 0.5, top - 0.35, top + 0.1, -0.12, 0.12))
            P(cyl('post', (0, top - 0.2, 0), 'y', 0.035, 0.42, 12), 'steel')
        else:
            boolean(tw, cyl('aph', (0, AY, 0), 'x', 0.035, 1, 20))
        P(tw, 'body', 0.02)
        if not front: P(fluted('wk', (0, AY, -W / 2 - 0.07), 'z', 0.14, 0.12), 'knob', 0.01)
        P(fluted('ek', (0.0, 0.42, W / 2 + 0.05), 'z', 0.12, 0.1), 'knob', 0.01) if front else None
    else:                                                       # PEAK/02: slim folding leaf on a hinge block
        lx = -0.15 if not front else 0.15
        hb = prism('hb', rounded_poly([(x0 + 0.15, 0.2), (x1 - 0.15, 0.2), (x1 - 0.2, 0.55), (x0 + 0.2, 0.55)], 0.06, 3), -W / 2, W / 2)
        P(hb, 'body', 0.02)
        P(cyl('hp', (lx, 0.45, 0), 'z', 0.1, W + 0.08, 20), 'steel')
        lf = prism('lf', rounded_poly([(lx - 0.11, 0.4), (lx + 0.11, 0.4), (lx + 0.09, AY + 0.2), (lx - 0.09, AY + 0.2)], 0.04, 3), -0.17, 0.17)
        if front:
            boolean(lf, box('pg', lx - 0.2, lx + 0.2, AY - 0.25, AY + 0.3, -0.07, 0.07)); P(cyl('post', (lx, AY - 0.1, 0), 'y', 0.03, 0.3, 12), 'steel')
        else:
            boolean(lf, cyl('aph', (lx, AY, 0), 'x', 0.035, 1, 20))
        boolean(lf, xprism('lw', rounded_poly([(-0.08, 0.65), (0.08, 0.65), (0.06, AY - 0.3), (-0.06, AY - 0.3)], 0.03, 3), lx - 0.3, lx + 0.3))
        P(lf, 'body', 0.015)
        P(fluted('lk', (x1 - 0.35 if not front else x0 + 0.35, 0.38, -W / 2 - 0.06), 'z', 0.16, 0.1), 'knob', 0.01)
xs = [v.co.x for o in parts for v in o.data.vertices]; ys = [v.co.z for o in parts for v in o.data.vertices]
print('BMG', VAR, 'L %.2f top %.2f' % (max(xs) - min(xs), max(ys)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
