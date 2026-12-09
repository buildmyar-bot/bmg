"""Aero Precision M4E1 stripped lower (APAR600001C) -> GLB for BMG.
Run: blender -b --python blender/m4e1_lower.py -- <out.glb>
Side silhouette + trigger-guard opening come from m4e1_lower_profile.json, traced from Aero's left-side product photo with
trace_profile.py (scale 121.3 px/in set by the 6.20" takedown->pivot pin spacing; pins at x 0.55 / 6.75, 0.72" below bore).
Widths/depths are from the bottom and 3/4 product photos and mil-spec lower dimensions (see refs.md, v7/v8)."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *

out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/m4e1_lower.glb'
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm4e1_lower_profile.json')))
S = [tuple(p) for p in P['outer']]
# Trace cleanup: the photo trace is noisy along the guard. Trigger-guard opening = clean rounded pentagon fitted to the traced
# hole (x 2.03..3.83, top -1.78, sides down to -2.70, apex (2.82,-3.0)); outer guard bottom = straight V (apex (2.78,-3.17)).
GUARD = rounded_poly([(3.83, -1.78), (2.03, -1.78), (2.03, -2.70), (2.82, -3.00), (3.83, -2.74)], [0.2, 0.2, 0.12, 0.08, 0.12], 6)
i0 = next(i for i, p in enumerate(S) if abs(p[0] - 3.9718) < 1e-3); i1 = next(i for i, p in enumerate(S) if abs(p[0] - 1.7047) < 1e-3)
S = S[:i0 + 1] + rounded_poly([S[i0], (2.78, -3.17), S[i1]], [0, 0.1, 0], 4)[1:-1] + S[i1:]
reset()

W_BODY, W_MW, W_TANG, W_GUARD = 0.43, 0.53, 0.43, 0.29                  # half widths (z)
# v10 real frame: the lower is modelled in the lower-group frame (pins at y -0.72); the app places the group 0.15" lower, so the
# bore / receiver-extension axis is at BY = +0.15 here (pins 0.87" below the bore). Ring = r 0.66 about that axis (traced top 0.80).
BY, R_RING = 0.15, 0.66
MOUTH = lambda x: -2.55 + (x - 6.47) * (0.44 / 2.5)                        # angled magwell mouth (front higher)

def piece(name, region, hw, bev=None, segs=2, draft=0.0, yref=0.0):
    """Silhouette extruded to half-width hw (plus forging draft below yref), kept only inside a side-plane region polygon."""
    s = prism(name, S, -hw, hw, draft, yref); r = prism(name + '_r', region, -2, 2)
    boolean(s, r, 'INTERSECT')
    if bev: bevel(s, bev, segs)
    return s

# --- main solids ---
# Regions are laid out so neighbouring pieces either overlap with different widths or meet on a shared plane (x = -0.02, y = -1.15,
# y = -1.66, x = 1.60, x = 3.92); near-coincident faces make the exact solver leave internal faces.
MW_BOT = lambda x: MOUTH(x) + 0.27                                          # magwell block stops here; the flare piece owns the mouth
body  = piece('body',  [(-0.02, 1.5), (7.3, 1.5), (7.3, -1.66), (0.46, -1.66), (0.46, -3), (-1, -3), (-1, -1.15), (-0.02, -1.15)], W_BODY)
mw    = piece('mw',    [(3.48, -0.60), (6.40, -0.60), (6.40, -1.15), (7.3, -1.50), (7.3, MW_BOT(7.3)), (3.92, MW_BOT(3.92)), (3.92, -1.78), (3.48, -1.64)], W_MW, draft=0.021, yref=-0.60)
tang  = piece('tang',  [(0.46, -1.66), (1.60, -1.66), (1.60, -3.2), (0.46, -3.2)], W_TANG)
# grip tang: the sloped bottom face is a flat machined pad with big rounded edges (bottom photo)
boolean(tang, bar('tang_b', (0.2, -1.805), (1.9, -2.902), W_TANG, 3, 0.16, 5), 'INTERSECT')
guard = piece('guard', [(1.60, -1.58), (3.92, -1.58), (3.92, -3.5), (1.60, -3.5)], W_GUARD, draft=0.018, yref=-1.58)
# flared magwell: the side walls splay from just inside W_MW (0.45" above the mouth) out to 0.585 at the mouth
flare = hull('flare', [(x, MOUTH(x) + dy, s * hw) for x in (3.92, 7.3) for dy, hw in ((0.45, W_MW - 0.03), (0.02, 0.585), (-0.4, 0.585)) for s in (-1, 1)])
boolean(flare, prism('flare_s', S, -1, 1), 'INTERSECT')
# buffer-tube ring (x <= -0.02): round about the bore (r 0.80) on top, flats at +-0.76, tapering into the body width at y -1.15
ring = prism('ring', [p for p in S], -0.8, 0.8); boolean(ring, box('rr', -1, -0.02, -1.15, 0.5, -2, 2), 'INTERSECT')
boolean(ring, box('rtop', -0.56, -0.02, 0.45, 1.0, -0.8, 0.8), 'UNION')   # above the traced deck: the round ring (top = BY + R_RING = 0.81, traced 0.80) sets the shape
sec = [(R_RING * math.cos(a), BY + R_RING * math.sin(a)) for a in [i * math.pi / 32 for i in range(-4, 37)]] + [(-0.43, -1.15), (0.43, -1.15)]
boolean(ring, hull('rc', [(x, yy, zz) for x in (-1.5, 0.5) for zz, yy in sec]), 'INTERSECT')
# left magazine-side pillar (rounded top, runs down into the flare) and right mag-button fence
pil = [(4.96, -2.62), (4.96, -1.12)] + [(4.67 + 0.29 * math.cos(math.radians(a)), -1.12 + 0.2 * math.sin(math.radians(a))) for a in range(0, 181, 20)] + [(4.38, -2.70)]
pillar = prism('pillar', pil, -(W_MW + 0.035), -(W_MW - 0.05), draft=0.021, yref=-0.60)

lower = body
for p in (mw, tang, guard, flare, ring, pillar): boolean(lower, p, 'UNION')
clean(lower)

# --- cuts ---
cuts = []
# upper-receiver lugs sit between the lower's ears: front pivot slot, rear takedown slot
cuts += [box('c_fslot', 6.36, 7.3, -1.03, 1, -0.255, 0.255), box('c_rslot', 0.18, 0.93, -0.98, 1, -0.228, 0.228)]
# fire-control pocket (open top), trigger slot through the floor, magwell (through, narrower at the top), flared mouth
cuts += [box('c_fcg', 0.92, 3.80, -1.62, 1, -0.33, 0.33), box('c_trig', 2.55, 3.62, -2.2, -1.4, -0.13, 0.13)]
cuts += [box('c_mw', 3.97, 6.41, -3.8, -1.0, -0.45, 0.45), box('c_mwt', 3.97, 6.41, -1.1, 1, -0.40, 0.40)]
f0, f1 = 3.97 - 0.07, 6.41 + 0.07
cuts += [hull('c_mouth', [(x, MOUTH(x) - 0.08 + dy, s * zz) for x, dy, zz in [(f0, 0, 0.555), (f1, 0, 0.555)] for s in (-1, 1)] +
                         [(x, MOUTH(x) + 0.34, s * 0.45) for x in (3.97, 6.41) for s in (-1, 1)] +
                         [(x, MOUTH(x) - 0.3, s * 0.555) for x in (f0, f1) for s in (-1, 1)])]
cuts += [prism('c_guard', GUARD, -1, 1)]
# buffer-tube bore (1-3/16-16 thread major dia.) through the ring into the receiver, entrance chamfer, thread grooves
cuts += [cyl('c_bore', (0.2, BY, 0), 'x', 0.594, 1.6, 48), hull('c_chamf', [(-0.70, BY, 0)] + [(-0.60, BY + 0.645 * math.cos(a), 0.645 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]] + [(-0.47, BY + 0.57 * math.cos(a), 0.57 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]])]
# pin holes (through): pivot, takedown, trigger + hammer pins, selector, bolt-catch plunger
for i, (x, y, r) in enumerate([(6.75, -0.72, 0.126), (0.555, -0.72, 0.126), (3.25, -1.08, 0.08), (2.41, -1.40, 0.08), (1.35, -1.18, 0.19), (3.74, -1.28, 0.085)]):
    cuts.append(cyl('c_pin%d' % i, (x, y, 0), 'z', r, 2, 24 if r > 0.1 else 16))
# left: bolt-catch recess (open top) + slot, magazine-catch relief slot through the pillar
cuts += [box('c_bc', 3.48, 3.97, -1.07, 1, -0.8, -0.445), box('c_bcs', 3.68, 3.82, -1.07, 1, -0.8, -0.30)]
cuts += [box('c_mwl', 3.40, 3.97, -1.90, -1.07, -1, -W_BODY)]   # left: no block step behind the pillar (flush to the body, as photographed)
cuts += [prism('c_mcs', rrect(3.52, 4.96, -1.35, -1.19, 0.078, 4), -0.8, -0.48)]
# right: magazine-button counterbore in the fence, logo-free side panel pocket
# right: recessed magazine-button pocket with sloped walls (0.55 x 0.70 at the face, 0.05 deep), button counterbore + hole
pk = lambda x0, x1, y0, y1, z: [(x, y, z) for x, y in rrect(x0, x1, y0, y1, 0.07, 3)]
cuts += [hull('c_mbp', pk(3.51, 4.06, -1.60, -0.90, W_MW + 0.05) + pk(3.585, 3.985, -1.50, -1.00, W_MW - 0.05))]
cuts += [cyl('c_mb', (3.785, -1.25, 0.5), 'z', 0.15, 0.1, 28), cyl('c_mbh', (3.785, -1.25, 0.3), 'z', 0.09, 0.8, 16)]
# sloped facet along the magwell block's top edges and down its rear edge (the forging's big chamfer from the body to the block)
for sg in (-1, 1):
    cuts.append(hull('c_mtop%d' % sg, [(x, y, sg * zz) for x in (3.40, 6.42) for y, zz in ((-0.585, 0.445), (-0.585, 0.70), (-0.86, 0.70))]))
    cuts.append(hull('c_mrear%d' % sg, [(x, y, sg * zz) for y in (-0.55, -1.62) for x, zz in ((3.465, 0.445), (3.465, 0.70), (3.70, 0.70))]))
MWZ = lambda y: W_MW + 0.021 * (-0.60 - y)     # drafted magwell side
cuts += [hull('c_rp', [(x, y, z) for x, y in rrect(4.22, 6.30, -2.12, -0.80, 0.12, 5) for z in (MWZ(y) - 0.022, 1)])]
# grip tang bottom face: grip screw + upper tension set screw, perpendicular to the sloped face
n = (-0.54, -0.84, 0)
cuts += [cyl('c_gs', (1.0 - 0.54 * 0.0, -2.31, 0), n, 0.11, 0.9, 20), cyl('c_ts', (0.62, -2.06, 0), n, 0.05, 0.9, 12)]
boolean(lower, cuts, 'DIFFERENCE')
clean(lower)
for p_ in lower.data.polygons: p_.use_smooth = True
bevel(lower, 0.03, 2, 30, harden=True)   # edge break / fillet on every hard edge; hardened normals keep flat faces flat, bevels round
# receiver-extension threads (1-3/16-16): a separate threaded sleeve inside the bore (no boolean; 16 TPI = 0.0625" pitch)
prof = [(-0.50, 0.600)]
for i in range(7): x = -0.48 + i * 0.0625; prof += [(x, 0.594), (x + 0.031, 0.562), (x + 0.0625, 0.594)]
prof += [(prof[-1][0], 0.600)]
thr = lathe_x('thr', prof, 48)
for v in thr.data.vertices: v.co += V(0, BY, 0)
for p_ in thr.data.polygons: p_.use_smooth = False
lower = join([lower, thr])
lower.name = 'm4e1_lower'
lower.data.materials.append(material('anoBlack', (0.018, 0.019, 0.021), 0.35, 0.46, 0.3))
print('TRIS', tris(lower), 'VERTS', len(lower.data.vertices))
export_glb(out, [lower])
print('WROTE', out)
