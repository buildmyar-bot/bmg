"""v26 laser models (detail pass on the approved v24b/v25 mockups): Holosun LE321 / LE221 / LE420 and Steiner DBAL-I2.
Usage: blender -b --python blender/lasers.py -- <out.glb> <le321|le221|le420|dbal> [render_dir]
Same primitives and fitted layout as lasers_def.py (nothing moved); the main bodies are fused and softened (voxel remesh + smoothing),
then recesses, slots and grooves are cut and the small parts (lenses, coins, selector, knobs, clamp lever) added.
Output frame: x = muzzle, centred on the model; y = 0 at the top of the rail (jaws 0.14 in below it), +z right. Real inches."""
import sys, json, math, bpy
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
import lasers_def as D
argv = sys.argv[sys.argv.index('--') + 1:]; out, LASER = argv[0], argv[1]; REN = argv[2] if len(argv) > 2 else None
P = D.params(LASER); F = json.load(open(__file__.rsplit('/', 1)[0] + '/lasers/%s_fit.json' % LASER))
reset()
COL = {'body': (0.07, 0.07, 0.08), 'knurl': (0.04, 0.04, 0.045), 'screw': (0.03, 0.03, 0.035), 'glass': (0.55, 0.68, 0.8), 'lens': (0.04, 0.06, 0.14),
       'reflector': (0.75, 0.75, 0.78), 'brass': (0.62, 0.46, 0.2), 'amber': (0.85, 0.42, 0.05)}
if LASER == 'dbal': COL['body'] = (0.50, 0.40, 0.27)
MATS = {}
def M(n):
    if n not in MATS: m = material(n, COL[n], 0.3, 0.5); m.diffuse_color = tuple(COL[n]) + (1,); MATS[n] = m
    return MATS[n]
PARTS = []
def keep(ob, mat, smooth=True):
    ob.data.materials.clear(); ob.data.materials.append(M(mat))
    for f in ob.data.polygons: f.use_smooth = True
    ob.name = ob.name; PARTS.append(ob); return ob
def mkbox(n, x0, x1, y0, y1, z0, z1, bev=0.0):
    ob = box(n, x0, x1, y0, y1, z0, z1); clean(ob)
    if bev: bevel(ob, bev, 2, 35)
    return ob
def mkcyl(n, ax, a, b, r, t0, t1, bev=0.0, segs=48):
    tm = (t0 + t1) / 2; c = {'x': (tm, a, b), 'y': (a, tm, b), 'z': (a, b, tm)}[ax]
    ob = cyl(n, c, ax, r, t1 - t0, segs); clean(ob)
    if bev: bevel(ob, bev, 2, 35)
    return ob
def rings(n, ax, a, b, r, t0, t1, cnt, cr):
    """Groove cutters around a cylinder surface (knurl suggestion), joined into one non-overlapping object."""
    cs = []
    for i in range(cnt):
        al = 2 * math.pi * i / cnt; ca, sa = r * math.cos(al), r * math.sin(al)
        if ax == 'x': cs.append(mkcyl(n + str(i), 'x', a + sa, b + ca, cr, t0, t1, 0, 8))
        elif ax == 'y': cs.append(mkcyl(n + str(i), 'y', a + ca, b + sa, cr, t0, t1, 0, 8))
        else: cs.append(mkcyl(n + str(i), 'z', a + ca, b + sa, cr, t0, t1, 0, 8))
    return join(cs)
def cut(ob, cutters): boolean(ob, cutters); clean(ob); return ob
def shift(ob, x=0, y=0, z=0):
    d = V(x, y, z)
    for v in ob.data.vertices: v.co += d
def slot(ob, ax, a, b, w, ln, depth_t, vertical=False):
    """cut a screwdriver slot (box) into the end face of a cylinder"""
def knurled(n, ax, a, b, r, t0, t1, cnt=20, mat='knurl', bev=0.03):
    ob = mkcyl(n, ax, a, b, r, t0, t1, bev); cut(ob, rings(n + 'g', ax, a, b, r, t0 + 0.04, t1 - 0.04, cnt, 0.028)); return keep(ob, mat)
def coin(n, ax, a, b, r, t0, t1, vertical_slot=False, mat='brass'):
    """slotted disc about axis ax"""
    ob = mkcyl(n, ax, a, b, r, t0, t1, 0.012, 32); tm = t1 + 0.0
    w, ln = 0.07, r * 2.2
    if ax == 'y':
        s = mkbox(n + 's', a - ln / 2, a + ln / 2, t1 - 0.04, t1 + 0.05, b - w / 2, b + w / 2)
    else:
        s = mkbox(n + 's', a - w / 2, a + w / 2, b - ln / 2, b + ln / 2, t1 - 0.04, t1 + 0.05)
    return ob, s

def mount(P, lever_sign=-1):
    """QD rail clamp: base plate with the rail slot cut underneath, a pivot pin and a slim lever on the -z side."""
    mz, my0 = P['mz'], P['my0']
    base = mkbox('mnt', P['mx0'], P['mx1'], my0, 0.02, -mz, mz, 0.04)
    cut(base, mkbox('rail', P['mx0'] - 0.1, P['mx1'] + 0.1, my0 - 0.05, my0 + 0.14, -0.43, 0.43)); keep(base, 'body')
    ln = min(1.0, P['lx1'] - P['lx0']); x1 = P['lx1'] if P['lx1'] < P['mx1'] + 0.2 else P['mx1'] + 0.1
    lev = mkbox('lev', x1 - ln, x1, my0 + 0.1, my0 + 0.3, -mz - 0.17, -mz - 0.06, 0.035); keep(lev, 'knurl')
    pin = mkcyl('pin', 'z', x1 - 0.1, my0 + 0.2, 0.08, -mz - 0.19, -mz - 0.04, 0.02, 24); keep(pin, 'screw')
    pin2 = mkcyl('pin2', 'z', P['mx0'] + 0.15, my0 + 0.22, 0.07, mz - 0.02, mz + 0.06, 0.015, 24); keep(pin2, 'screw')

def holo():
    p = P; hb = 0.12; xfA, xfB = p['aXf'], p['bXf']
    S = {s['name']: s for s in D.holo(p)}
    def mk(name, bev):
        s = S[name]
        if s['kind'] == 'box': x0, x1, y0, y1, z0, z1 = s['b']; return mkbox(name, x0, x1, y0, y1, z0, z1, bev)
        a, b = s['c']; return mkcyl(name, s['ax'], a, b, s['r'], s['t'][0], s['t'][1], bev)
    names = [('house', 0.12), ('lobeB', 0.1), ('lobeA', 0.1), ('bridge', 0.05), ('tubeA', 0.04), ('bezA', 0.03), ('coin', 0.05), ('btn', 0.05), ('cap', 0.04)]
    if not p.get('knurlB'): names += [('tubeB', 0.04), ('bezB', 0.03)]
    grp = join([mk(n, b) for n, b in names if n in S])
    organic(grp, 0.03, 8, 0.9, 0.5); clean(grp)
    cuts = []
    ra, rb = p['aR'] - 0.09, p['bR'] - 0.08
    cuts.append(mkcyl('rA', 'x', p['aCy'], p['aCz'], ra, xfA - 0.45, xfA + 0.3))
    if not p.get('knurlB'): cuts.append(mkcyl('rB', 'x', p['bCy'], p['bCz'], rb, xfB - 0.5, xfB + 0.3))
    tr = p['tr']
    cuts.append(mkcyl('rcoin', 'y', p['cx'], p['cz'], tr - 0.06, p['ctop'] - 0.05, p['ctop'] + 0.3))
    cuts.append(mkcyl('rbtn', 'y', p['bx'], p['bz'], tr - 0.06, p['ctop'] - 0.09, p['ctop'] + 0.3))
    cuts.append(mkcyl('rcap', 'z', p['sx'], p['sy'], p['sr'] - 0.06, p['hz1'] + 0.07, p['hz1'] + 0.4))
    cut(grp, cuts); keep(grp, 'body')
    # lenses
    keep(mkcyl('lensA', 'x', p['aCy'], p['aCz'], ra, xfA - 0.33, xfA - 0.29, 0.01), 'lens')
    keep(mkcyl('glA', 'x', p['aCy'], p['aCz'], ra, xfA - 0.14, xfA - 0.12), 'glass')
    if not p.get('knurlB'):
        keep(mkcyl('glB', 'x', p['bCy'], p['bCz'], rb, xfB - 0.1, xfB - 0.08), 'glass')
        refl = lathe_x('reflB', [(xfB - 0.5, 0.01), (xfB - 0.5, 0.12), (xfB - 0.1, rb - 0.01), (xfB - 0.1, rb - 0.035), (xfB - 0.46, 0.08), (xfB - 0.46, 0.01)], 40)
        shift(refl, 0, p['bCy'], p['bCz']); keep(refl, 'reflector')
    else:   # LE221: knurled end cap on the second tube
        cap = join([mkcyl('kt', 'x', p['bCy'], p['bCz'], p['bR'], p['hx1'] - 0.3, xfB - 0.22, 0.03), mkcyl('kb', 'x', p['bCy'], p['bCz'], p['bR'] + 0.07, xfB - 0.25, xfB, 0.03)])
        cut(cap, rings('kgr', 'x', p['bCy'], p['bCz'], p['bR'] + 0.07, xfB - 0.2, xfB - 0.02, 24, 0.03)); keep(cap, 'knurl')
        keep(mkcyl('kface', 'x', p['bCy'], p['bCz'], p['bR'] - 0.12, xfB - 0.02, xfB + 0.0, 0.01), 'body')
    # turrets
    z0 = p['ctop'] - 0.05; c, s = coin('coinI', 'y', p['cx'], p['cz'], tr - 0.08, z0, p['ctop'] - 0.005)
    cut(c, s); keep(c, 'brass')
    pad = mkcyl('pad', 'y', p['bx'], p['bz'], tr - 0.08, p['ctop'] - 0.09, p['ctop'] - 0.05 + 0.0, 0.01, 32)
    pad2 = mkcyl('pad', 'y', p['bx'], p['bz'], tr - 0.08, p['ctop'] - 0.09, p['ctop'] - 0.045, 0.01, 32)
    dm = []
    for i in range(7):
        ox, oz = (0, 0) if i == 0 else (0.13 * math.cos(math.pi / 3 * i), 0.13 * math.sin(math.pi / 3 * i))
        dm.append(mkcyl('dm%d' % i, 'y', p['bx'] + ox, p['bz'] + oz, 0.035, p['ctop'] - 0.075, p['ctop'] - 0.03, 0, 10))
    bpy.data.objects.remove(pad); cut(pad2, join(dm)); keep(pad2, 'knurl')
    cc, cs = coin('capI', 'z', p['sx'], p['sy'], p['sr'] - 0.08, p['hz1'] + 0.065, p['hz1'] + 0.115)
    cs2 = mkbox('cs', p['sx'] - 0.035, p['sx'] + 0.035, p['sy'] - (p['sr'] - 0.08) * 1.1, p['sy'] + (p['sr'] - 0.08) * 1.1, p['hz1'] + 0.075, p['hz1'] + 0.2)
    bpy.data.objects.remove(cs); cut(cc, cs2); keep(cc, 'brass')
    # flip cover (open, resting on the +z flank of tube A) and its hinge pin
    cr = min(p['aR'] * 0.85, 0.46); cx0 = xfA - 0.2 - cr - 0.12; zf = p['aCz'] + p['aR']
    keep(mkcyl('flip', 'z', cx0, p['aCy'] - 0.02, cr, zf - 0.05, zf + 0.06, 0.04, 40), 'body')
    keep(mkcyl('flipb', 'z', cx0 - cr + 0.02, p['aCy'] + 0.02, 0.1, zf - 0.04, zf + 0.09, 0.03, 24), 'body')
    keep(mkcyl('flipp', 'y', cx0 - cr - 0.02, zf + 0.02, 0.045, p['aCy'] - cr * 0.5, p['aCy'] + cr * 0.5, 0.01, 16), 'screw')
    # rear: knob with grooves, selector, window
    knurled('knob', 'x', p['ky'], p['kz'], p['kr'], p['kx0'], p['hx0'] + 0.1, 22)
    sy, sz = p['hy1'] * 0.55, p['bCz']
    keep(mkcyl('sel', 'x', sy, sz, 0.26, p['hx0'] - 0.08, p['hx0'] + 0.1, 0.03), 'body')
    keep(mkbox('fin', p['hx0'] - 0.13, p['hx0'] - 0.05, sy - 0.045, sy + 0.045, sz - 0.04, sz + 0.34, 0.025), 'body')
    keep(mkcyl('win', 'x', p['hy1'] - 0.3, (p['aCz'] + p['bCz']) / 2, 0.09, p['hx0'] - 0.03, p['hx0'] + 0.1, 0.01, 24), 'amber' if LASER == 'le221' else 'glass')
    mount(p)

def dbal():
    p = P; S = {s['name']: s for s in D.dbal(p)}
    def mk(name, bev):
        s = S[name]
        if s['kind'] == 'box': x0, x1, y0, y1, z0, z1 = s['b']; return mkbox(name, x0, x1, y0, y1, z0, z1, bev)
        a, b = s['c']; return mkcyl(name, s['ax'], a, b, s['r'], s['t'][0], s['t'][1], bev)
    # tan body group: blocks, right port tube, tan turret pad
    grp = join([mk('rear', 0.12), mk('front', 0.12), mk('portR', 0.04), mk('turB', 0.05)])
    organic(grp, 0.03, 8, 0.9, 0.5); clean(grp)
    rR = p['pRr'] - 0.09; xR = p['hx1'] + p['pRp']
    cuts = [mkcyl('rR', 'x', p['pRy'], p['pRz'], rR, xR - 0.35, xR + 0.3),
            mkcyl('rT2', 'y', p['t2x'], p['t2z'], p['t2r'] - 0.06, p['fh'] + 0.1 - 0.04, p['fh'] + 0.4)]
    cut(grp, cuts); keep(grp, 'body')
    keep(mkcyl('lensR', 'x', p['pRy'], p['pRz'], rR, xR - 0.31, xR - 0.27, 0.01), 'lens')
    keep(mkcyl('glR', 'x', p['pRy'], p['pRz'], rR, xR - 0.12, xR - 0.1), 'glass')
    keep(mkcyl('bezR', 'x', p['pRy'], p['pRz'], p['pRr'] + 0.04, xR - 0.14, xR + 0.0, 0.03), 'body') if False else None
    ring = mkcyl('bezRr', 'x', p['pRy'], p['pRz'], p['pRr'] + 0.05, xR - 0.16, xR, 0.03)
    cut(ring, mkcyl('bezRc', 'x', p['pRy'], p['pRz'], rR, xR - 0.2, xR + 0.1)); keep(ring, 'body')
    # black ports L and C: bezel with lens
    for nm in 'LC':
        y, z, r, pr = p['p%sy' % nm], p['p%sz' % nm], p['p%sr' % nm], p['p%sp' % nm]; xe = p['hx1'] + pr
        tube = mkcyl('pt' + nm, 'x', y, z, r, p['hx1'] - 0.1, xe, 0.03)
        cut(tube, mkcyl('pc' + nm, 'x', y, z, r - 0.07, xe - 0.22, xe + 0.2)); keep(tube, 'screw')
        bz = mkcyl('pb' + nm, 'x', y, z, r + 0.05, xe - 0.1, xe, 0.02)
        cut(bz, mkcyl('pbc' + nm, 'x', y, z, r - 0.05, xe - 0.2, xe + 0.2)); keep(bz, 'screw')
        keep(mkcyl('pl' + nm, 'x', y, z, r - 0.07, xe - 0.2, xe - 0.17, 0.008), 'lens')
        keep(mkcyl('pg' + nm, 'x', y, z, r - 0.07, xe - 0.08, xe - 0.07), 'glass')
    # knurled disc between the ports on the front face
    dz = (p['pCz'] + p['pRz']) / 2; keep_d = knurled('disc', 'x', 0.66, dz, 0.3, p['hx1'] - 0.12, p['hx1'] + 0.14, 28, 'body', 0.03)
    # side adjusters (knurled, black)
    for s, nm in ((1, 'R'), (-1, 'L')):
        knurled('aA' + nm, 'z', p['aax'], p['aay'], p['aar'], *sorted((s * (p['hw'] - 0.1), s * (p['hw'] + 0.14))), 24)
        knurled('aB' + nm, 'z', p['abx'], p['aby'], p['abr'], *sorted((s * (p['hw'] - 0.1), s * (p['hw'] + 0.12))), 16)
    # turrets: A knurled black, C black cap with slotted insert
    knurled('turA', 'y', p['t1x'], p['t1z'], p['t1r'], p['fh'] - 0.1, p['fh'] + 0.12, 20, 'screw')
    tc = mkcyl('turC', 'y', p['t3x'], p['t3z'], p['t3r'], p['fh'] - 0.1, p['fh'] + 0.12, 0.03)
    cut(tc, mkcyl('turCr', 'y', p['t3x'], p['t3z'], p['t3r'] - 0.06, p['fh'] + 0.08, p['fh'] + 0.3)); keep(tc, 'screw')
    ci, sl = coin('turCi', 'y', p['t3x'], p['t3z'], p['t3r'] - 0.08, p['fh'] + 0.08 - 0.04, p['fh'] + 0.115)
    cut(ci, sl); keep(ci, 'knurl')
    ci2, sl2 = coin('turBi', 'y', p['t2x'], p['t2z'], p['t2r'] - 0.09, p['fh'] + 0.1 - 0.04, p['fh'] + 0.095)
    bpy.data.objects.remove(sl2); keep(ci2, 'body')
    # tether loop (black cord) on the right port, a short loop on the left rear
    for (x, y, z, R) in ((xR - 0.1, p['pRy'] + p['pRr'] + 0.1, p['pRz'], 0.2),):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.03, major_segments=32, minor_segments=8, location=V(x, y, z), rotation=(math.pi / 2, 0, 0))
        t = bpy.context.active_object; t.name = 'tether'; keep(t, 'screw')
    mount(p)

(holo if LASER != 'dbal' else dbal)()

if REN:
    from mathutils import Vector
    DIMS = {'main': (1300, 1200), 'f1': (1000, 1000), 'r3': (1000, 1000), 'r4': (1000, 1000)}
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
    sc.render.film_transparent = True
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    def shot(name, az, el, s, tx, ty, W, H):
        a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)))
        cam.location = V(*(d * 30)); cam.rotation_euler = (-cam.location).to_track_quat('-Z', 'Y').to_euler()
        Mx = max(W, H); cam.data.ortho_scale = Mx / s; cam.data.clip_end = 100; cam.data.shift_x = (W / 2 - tx) / Mx; cam.data.shift_y = (ty - H / 2) / Mx
        sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.filepath = REN + '/' + LASER + '_' + name + '.png'; bpy.ops.render.render(write_still=True)
    for k, c in F['cams'].items():
        W, H = (int(c[5]), int(c[6])) if len(c) > 6 else DIMS[k]; shot(k, c[0], c[1], c[2], c[3], c[4], W, H)

# recentre: x on the bbox middle, y so the rail top is 0 (jaws 0.14 below it)
xs = [v.co.x for o in PARTS for v in o.data.vertices]; dx = -(min(xs) + max(xs)) / 2; dy = -(P['my0'] + 0.14)
for o in PARTS: shift(o, dx, dy, 0)
for o in PARTS: finish_normals(o)
print('BMG', LASER, 'TRIS', sum(tris(o) for o in PARTS), 'X', round(min(xs) + dx, 3), round(max(xs) + dx, 3), 'objs', len(PARTS))
export_glb(out, PARTS)
