"""Wave 3 Stage 1 rough mockups: five stripped lowers, built by modifying the site's finished Aero M4E1 lower
(blender/m4e1_lower.py -> rebuilt here as the base), so pin holes, magwell, buffer tower and grip mount stay aligned.
NOT wired into the app.
Run: /workspace/bmg-scratch/rblender -b --python blender/wave3_lowers_rough_v47.py -- <base.glb> <outdir> [names...]
Frame = lower-group frame of m4e1_lower.py: pins at y -0.72, takedown x 0.55, pivot x 6.75, +x muzzle, +z = right side.
Stripped lowers: no pins, selector, trigger or grip. Ambi controls that ship on the Radian, LMT, ADM and Griffin lowers are
shown as simple blocks, placed from photos of the same side. No logos or markings. Feature sizes are approx (from photos)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmg import *
import bpy

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['/tmp/m4e1_src.glb', '/tmp/w3']
BASE, OUT = A[0], A[1]; os.makedirs(OUT, exist_ok=True)

WB, WM = 0.43, 0.545          # half widths: fire-control body, magwell block (approx, from the M4E1 base)

def load_base():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=BASE)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    ob = join(obs) if len(obs) > 1 else obs[0]
    ob.name = 'lower'
    return ob

def rr(name, x0, x1, y0, y1, r, z0, z1):
    return prism(name, rrect(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), r, 4), min(z0, z1), max(z0, z1))

def side_z(s, surf, a, b):
    """z range on side s (-1 left, +1 right) from surf+a to surf+b outward."""
    return (s * (surf + a), s * (surf + b))

def pocket(cuts, name, s, surf, x0, x1, y0, y1, r=0.06, depth=0.035):
    z0, z1 = side_z(s, surf, -depth, 0.3)
    cuts.append(rr(name, x0, x1, y0, y1, r, z0, z1))

def raised(adds, name, s, surf, x0, x1, y0, y1, r=0.05, h=0.07):
    z0, z1 = side_z(s, surf, -0.03, h)
    adds.append(rr(name, x0, x1, y0, y1, r, z0, z1))

def groove_v(cuts, name, s, surf, x, y0, y1, w=0.05, depth=0.03):
    pocket(cuts, name, s, surf, x - w / 2, x + w / 2, y0, y1, w / 2.2, depth)

def poly(name, pts, z0, z1):
    return prism(name, pts, min(z0, z1), max(z0, z1))

def ppocket(cuts, name, s, surf, pts, depth=0.045):
    z0, z1 = side_z(s, surf, -depth, 0.3)
    cuts.append(poly(name, pts, z0, z1))

def praised(adds, name, s, surf, pts, h=0.07):
    z0, z1 = side_z(s, surf, -0.03, h)
    adds.append(poly(name, pts, z0, z1))

def rpts(x0, x1, y0, y1, r, n=4):
    return rrect(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), r, n)

def front_serr(cuts, n, y0, step, x=6.98):
    """Horizontal grip grooves across the magwell's front face; they notch the front edge in side view."""
    for k in range(n):
        y = y0 + k * step
        cuts.append(box('ser', 6.47, 7.6, y - 0.04, y + 0.04, -0.75, 0.75))

def open_guard(cuts, adds):
    """Cut the integrated guard's bottom bridge away, leaving separate front and rear ears (mil-spec open guard)."""
    cuts.append(box('og', 1.98, 3.62, -3.6, -2.66, -1, 1))
    pra = [(1.66, -2.30), (2.02, -2.30), (2.02, -2.86)] + [(1.84 + 0.18 * math.cos(math.radians(a)), -2.86 + 0.18 * math.sin(math.radians(a))) for a in range(0, -181, -20)] + [(1.66, -2.86)]
    fr = [(3.64, -2.30), (3.98, -2.30), (3.98, -2.90)] + [(3.81 + 0.17 * math.cos(math.radians(a)), -2.90 + 0.17 * math.sin(math.radians(a))) for a in range(0, -181, -20)] + [(3.64, -2.90)]
    adds.append(poly('ear_r', pra, -0.15, 0.15))
    adds.append(poly('ear_f', fr, -0.15, 0.15))
    cuts.append(cyl('earh_r', (1.84, -2.86, 0), 'z', 0.062, 1, 16))
    cuts.append(cyl('earh_f', (3.81, -2.90, 0), 'z', 0.062, 1, 16))

def build(kind):
    ob = load_base()
    cuts, adds = [], []
    L, R = -1, 1
    if kind in ('anderson', 'lmt'):
        open_guard(cuts, adds)
    if kind == 'anderson':
        for x in (3.40, 4.06):
            praised(adds, 'bcb', L, WB, rpts(x - 0.075, x + 0.075, -1.04, -0.50, 0.06), 0.05)
        for s in (L, R):
            pocket(cuts, 'pan', s, WM, 4.30, 6.62, -2.30, -0.98, 0.10, 0.025)
    if kind == 'lmt':
        raised(adds, 'fence_r', R, WM, 3.98, 4.62, -1.72, -1.02, 0.08, 0.05)
        adds.append(cyl('btn_r', (4.30, -1.36, R * (WM + 0.06)), 'z', 0.15, 0.06, 24))
        raised(adds, 'br_r', R, WM, 3.62, 4.75, -0.98, -0.70, 0.12, 0.08)
        raised(adds, 'bc_l', L, WM, 3.58, 4.02, -1.25, -0.50, 0.06, 0.09)
        raised(adds, 'mr_l', L, WM, 4.10, 4.72, -1.62, -1.40, 0.08, 0.07)
    if kind == 'radian':
        for s in (L, R):
            pocket(cuts, 'p1', s, WM, 4.22, 5.45, -1.58, -0.92, 0.10, 0.05)
            pocket(cuts, 'p2', s, WM, 4.22, 5.45, -2.40, -1.70, 0.10, 0.05)
            pocket(cuts, 'p3', s, WM, 5.72, 6.42, -2.42, -0.92, 0.08, 0.05)
        front_serr(cuts, 6, -2.42, 0.21)
        raised(adds, 'bc_l', L, WM, 3.58, 4.00, -1.22, -0.50, 0.06, 0.10)
        raised(adds, 'mr_l', L, WM, 4.10, 4.85, -1.62, -1.40, 0.08, 0.08)
        pocket(cuts, 'rec_r', R, WM, 4.02, 4.60, -1.80, -1.02, 0.06, 0.035)
        adds.append(cyl('btn_r', (4.31, -1.40, R * (WM + 0.02)), 'z', 0.15, 0.06, 24))
        raised(adds, 'br_r', R, WM, 3.62, 5.05, -0.98, -0.70, 0.12, 0.09)
    if kind == 'adm':
        for s in (L, R):
            ppocket(cuts, 'a1', s, WM, [(4.25, -0.95), (5.30, -0.95), (5.30, -1.30), (4.75, -1.62), (4.25, -1.62)], 0.05)
            ppocket(cuts, 'a2', s, WM, [(4.25, -1.85), (4.62, -1.85), (5.05, -2.12), (5.05, -2.42), (4.25, -2.42)], 0.05)
            ppocket(cuts, 'a3', s, WM, [(5.55, -1.02), (6.40, -1.02), (6.40, -2.42), (5.55, -2.42)], 0.05)
            ppocket(cuts, 'a4', s, WM, [(5.25, -1.70), (5.50, -1.70), (5.50, -2.42), (5.25, -2.42)], 0.04)
        front_serr(cuts, 5, -2.30, 0.20)
        raised(adds, 'bc_l', L, WM, 3.58, 4.00, -1.22, -0.50, 0.06, 0.10)
        raised(adds, 'mr_l', L, WM, 4.10, 4.80, -1.60, -1.40, 0.07, 0.08)
        pocket(cuts, 'rec_r', R, WM, 4.02, 4.58, -1.80, -1.02, 0.08, 0.035)
        adds.append(cyl('btn_r', (4.30, -1.40, R * (WM + 0.02)), 'z', 0.15, 0.06, 24))
        raised(adds, 'br_r', R, WM, 3.62, 4.85, -0.98, -0.70, 0.12, 0.09)
    if kind == 'griffin':
        groove_v(cuts, 'g1', L, WM, 4.95, -2.35, -0.92, 0.06, 0.04)
        groove_v(cuts, 'g2', L, WM, 5.85, -2.40, -0.92, 0.06, 0.04)
        raised(adds, 'bc_l', L, WM, 3.58, 4.00, -1.22, -0.50, 0.06, 0.10)
        raised(adds, 'mr_l', L, WM, 4.10, 4.70, -1.55, -1.36, 0.07, 0.07)
        raised(adds, 'fence_r', R, WM, 4.02, 4.60, -1.80, -1.02, 0.14, 0.05)
        adds.append(cyl('btn_r', (4.31, -1.40, R * (WM + 0.06)), 'z', 0.14, 0.06, 24))
    if cuts: boolean(ob, cuts, 'DIFFERENCE')
    if adds:
        for a in adds: bevel(a, 0.012, 2)
        boolean(ob, adds, 'UNION')
    clean(ob)
    try: ob.data.normals_split_custom_set(None)
    except Exception: pass
    finish_normals(ob)
    ob.data.materials.clear()
    ob.data.materials.append(material('anoGray', (0.16, 0.165, 0.17), 0.25, 0.55, 0.1))
    export_glb(os.path.join(OUT, 'lower_%s_rough.glb' % kind), [ob])
    print('WROTE', kind, tris(ob))

for k in (A[2:] or ['radian', 'lmt', 'adm', 'griffin', 'anderson']):
    build(k)
