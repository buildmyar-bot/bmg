"""v39 DETAIL PASS lasers: builds on blender/lasers_mock_v39.py (incl. DBAL-I2 v3 cap fix). Original header:
v39 ROUGH laser mockups: Holosun LE321-GR, LE221-GR, LE420-GR, Steiner DBAL-I2. Not wired into the app.
Silhouette + major sub-shapes only: the v24b/v25 fitted primitives (blender/lasers_def.py + blender/lasers/*_fit.json, published L x W x H)
fused into one smooth moulded housing (voxel remesh + smoothing), with plain emitter bezels + recessed lenses, top turrets, side battery
cap, rear knob, QD mount block + lever. No knurl, slots, flip covers, screws or text (detail pass). No logos.
Frame: x +muzzle, centred; y = 0 at the rail top (mount shifted up so the clamp jaws sit 0.14 below it, as lasers.py); +z right.
Usage: blender -b --python blender/lasers_mock_v39.py -- <out.glb> <le321|le221|le420|dbal>"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bmg import *
import lasers_def as D
argv = sys.argv[sys.argv.index('--') + 1:]; out, LASER = argv[0], argv[1]
P = D.params(LASER)
if LASER == 'dbal':
    # v3 (Chad): battery cap sits back behind both emitter tubes and clear of them.
    # front ends (past housing front hx1): left laser tube 0.278, battery cap 0.606 -> 0.13, illuminator 0.722
    P['pCp'] = 0.13
    # lateral: fitted cap overlapped the illuminator (centre dist 0.682 < radii 0.396 + 0.464). Shrink cap radius
    # 0.396 -> 0.33, move cap 0.05 toward the left laser tube, move illuminator 0.10 outward (-z).
    import math as _m
    _dy, _dz = P['pLy'] - P['pCy'], P['pLz'] - P['pCz']; _n = _m.hypot(_dy, _dz)
    P['pCy'] += 0.05 * _dy / _n; P['pCz'] += 0.05 * _dz / _n
    P['pCr'] = 0.33
    P['pRz'] -= 0.10
if LASER == 'le221':
    # Chad (Dec 20): the two top knobs are too tall and skinny. Reference photos show low, wide, flat-topped turrets.
    # radius 0.176 -> 0.29 (diameter 0.352 -> 0.58); tops: coin ctop 1.34 -> hy1 + 0.17, button ctop - 0.04 -> hy1 + 0.14.
    P['tr'] = 0.29
    P['ctop'] = P['hy1'] + 0.17
reset()
tan = LASER == 'dbal'
COL = {'body': (0.50, 0.40, 0.27) if tan else (0.06, 0.06, 0.065), 'dark': (0.03, 0.03, 0.035), 'lens': (0.05, 0.07, 0.12),
       'glass': (0.55, 0.62, 0.7), 'mount': (0.05, 0.05, 0.055)}
MATS = {}
COL.update({'knurl': (0.035, 0.035, 0.04), 'screw': (0.025, 0.025, 0.03), 'reflector': (0.75, 0.75, 0.78), 'brass': (0.62, 0.46, 0.2),
            'amber': (0.85, 0.42, 0.05), 'rubber': (0.02, 0.02, 0.02)})
def M(n):
    if n not in MATS: MATS[n] = material(n, COL[n], 0.3, 0.45)
    return MATS[n]
parts = []
def tube_groove(cy, cz, r, xf):
    import bmesh
    g = cyl('grv', (xf - 0.012, cy, cz), 'x', r - 0.05, 0.05, 64)
    boolean(g, cyl('grv_in', (xf - 0.012, cy, cz), 'x', r - 0.10, 0.08, 64))
    return g
def P_(ob, m):
    clean(ob)
    for f in ob.data.polygons: f.use_smooth = True
    ob.data.materials.clear(); ob.data.materials.append(M(m)); parts.append(ob); return ob

specs = D.FAM[LASER](P)
if LASER == 'le221':   # dimpled button top: was ctop - 0.04, now 0.03 below the coin top
    for s_ in specs:
        if s_['name'] == 'btn': s_['t'] = (s_['t'][0], P['ctop'] - 0.03)
fuse, keep = [], []
for s in specs:
    n = s['name']
    if s['kind'] == 'box':
        x0, x1, y0, y1, z0, z1 = s['b']; ob = box(n, x0, x1, y0, y1, z0, z1)
    else:
        a, b = s['c']; t0, t1 = s['t']; tm = (t0 + t1) / 2
        c = {'x': (tm, a, b), 'y': (a, tm, b), 'z': (a, b, tm)}[s['ax']]
        ob = cyl(n, c, s['ax'], s['r'], t1 - t0, 64)
    clean(ob)
    if s['bev'] and not n.startswith('lens'): bevel(ob, min(s['bev'], 0.05), 3, 35)
    if n.startswith('lens'):
        keep.append((ob, s))
    elif n.startswith('mnt'):
        keep.append((ob, s))
    else:
        fuse.append(ob)
if LASER == 'dbal':
    # DBAL-I2 is a machined slab with crisp steps: exact boolean union of the fitted primitives, then small edge bevels
    import bpy
    body = fuse[0]
    for o in fuse[1:]:
        m = body.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.object = o; m.solver = 'EXACT'
        bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(o)
    clean(body)
else:
    body = join(fuse); apply_all(body)
if LASER == 'dbal':
    bevel(body, 0.025, 3, 30); apply_all(body); clean(body)
else:
    organic(body, 0.022, 10, 0.9, 0.6); apply_all(body)
P_(body, 'body')

# lenses: dark recessed discs just inside each bezel front, plus a thin glass face
for ob, s in keep:
    n = s['name']
    if n.startswith('lens'):
        bpy_remove = ob
        a, b = s['c']; t0, t1 = s['t']
        import bpy
        bpy.data.objects.remove(ob)
        if LASER == 'le221' and n == 'lensB':
            continue   # v39 detail: tube B is the knurled end cap, no lens disc
        r = s['r']
        P_(cyl('lensdk', (t1 - 0.07, a, b), 'x', r, 0.02, 64), 'lens')
        continue
    if n == 'mnt' or n == 'mntlever':
        bevel(ob, 0.03, 3, 35); P_(ob, 'mount')

# Holosun emitter fronts: recess the lens behind the bezel lip (bezel ring is the last 0.25 in of the tube)
if LASER != 'dbal':
    for t in 'AB':
        cy, cz, r, xf = P[t.lower() + 'Cy'], P[t.lower() + 'Cz'], P[t.lower() + 'R'], P[t.lower() + 'Xf']
        if t == 'B' and P.get('knurlB'):
            LE221_CAP = (cy, cz, r, xf); continue
        # cut a recess into the bezel face; lenses sit deep inside (as lasers.py)
        boolean(body, cyl('rec', (xf - 0.02, cy, cz), 'x', r - 0.07, 0.5, 64))
        P_(cyl('lens', (xf - 0.31, cy, cz), 'x', r - 0.08, 0.03, 64), 'lens')
        if t == 'B':   # white-light tube: reflector cone behind the front glass
            rf = lathe_x('reflB', [(xf - 0.30, 0.01), (xf - 0.30, 0.12), (xf - 0.06, r - 0.08), (xf - 0.06, r - 0.11), (xf - 0.28, 0.08), (xf - 0.28, 0.01)], 48)
            for v in rf.data.vertices: v.co.z += cy; v.co.y -= cz
            P_(rf, 'reflector')
        P_(cyl('glass', (xf - 0.12, cy, cz), 'x', r - 0.075, 0.012, 64), 'glass')
else:
    # DBAL-I2 front (manual Fig 2-1): IR POINT exit port (portL), CR123A battery cap (portC, solid, not a lens), IR ILLUM exit port (portR)
    for nm in 'LR':
        cy, cz, r = P['p%sy' % nm], P['p%sz' % nm], P['p%sr' % nm]; xf = P['hx1'] + P['p%sp' % nm]
        boolean(body, cyl('rec', (xf - 0.02, cy, cz), 'x', r - 0.07, 0.1, 64))
        P_(cyl('lens', (xf - 0.055, cy, cz), 'x', r - 0.08, 0.015, 64), 'lens')
    cy, cz, r = P['pCy'], P['pCz'], P['pCr']; xf = P['hx1'] + P['pCp']
    # solid battery cap: shallow ring groove near the rim + coin slot across the face (major shapes only, no knurl)
    boolean(body, tube_groove(cy, cz, r, xf))
    boolean(body, box('slot', xf - 0.035, xf + 0.05, cy - 0.035, cy + 0.035, cz - r * 0.62, cz + r * 0.62))



# ---------------- v39 DETAIL PASS ----------------
import bpy
if LASER == 'dbal': COL['knurl'] = (0.05, 0.042, 0.03)
def mcyl(n, ax, a, b, r, t0, t1, bev=0.0, segs=48):
    """cylinder, lasers.py convention: ax 'x' c=(y,z); 'y' c=(x,z); 'z' c=(x,y)"""
    tm = (t0 + t1) / 2; c = {'x': (tm, a, b), 'y': (a, tm, b), 'z': (a, b, tm)}[ax]
    ob = cyl(n, c, ax, r, t1 - t0, segs); clean(ob)
    if bev: bevel(ob, bev, 2, 35)
    return ob
def mbox(n, x0, x1, y0, y1, z0, z1, bev=0.0):
    ob = box(n, x0, x1, y0, y1, z0, z1); clean(ob)
    if bev: bevel(ob, bev, 2, 35)
    return ob
def rings(n, ax, a, b, r, t0, t1, cnt, cr):
    cs = []
    for i in range(cnt):
        al = 2 * math.pi * i / cnt; ca, sa = r * math.cos(al), r * math.sin(al)
        if ax == 'x': cs.append(mcyl(n + str(i), 'x', a + sa, b + ca, cr, t0, t1, 0, 8))
        elif ax == 'y': cs.append(mcyl(n + str(i), 'y', a + ca, b + sa, cr, t0, t1, 0, 8))
        else: cs.append(mcyl(n + str(i), 'z', a + ca, b + sa, cr, t0, t1, 0, 8))
    return join(cs)
def slotcut(ob, ax, a, b, t1, w, ln, along='a'):
    """screwdriver slot across the +axis end face at t1"""
    if ax == 'y': s = mbox('sl', a - ln / 2, a + ln / 2, t1 - 0.04, t1 + 0.05, b - w / 2, b + w / 2)
    elif ax == 'z': s = mbox('sl', a - w / 2, a + w / 2, b - ln / 2, b + ln / 2, t1 - 0.04, t1 + 0.05) if along == 'a' else \
        mbox('sl', a - ln / 2, a + ln / 2, b - w / 2, b + w / 2, t1 - 0.04, t1 + 0.05)
    else: s = mbox('sl', t1 - 0.04, t1 + 0.05, a - w / 2, a + w / 2, b - ln / 2, b + ln / 2)
    boolean(ob, s); clean(ob)
def knurled(n, ax, a, b, r, t0, t1, cnt=20, mat='knurl', bev=0.02, slot=False):
    ob = mcyl(n, ax, a, b, r, t0, t1, bev)
    boolean(ob, rings(n + 'g', ax, a, b, r, t0 + 0.03, t1 - 0.03, cnt, 0.024)); clean(ob)
    if slot: slotcut(ob, ax, a, b, t1, 0.05, r * 1.3)
    return P_(ob, mat)
def slotted(n, ax, a, b, r, t0, t1, mat, w=0.06):
    ob = mcyl(n, ax, a, b, r, t0, t1, 0.012, 32); slotcut(ob, ax, a, b, t1, w, r * 2.2); return P_(ob, mat)
def torus(n, c, R, r, rot, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=8, location=V(*c), rotation=rot)
    t = bpy.context.active_object; t.name = n; return P_(t, mat)

# mount: rail slot under the base + pivot pins + lever grooves (the base / lever blocks are already in parts)
base = [o for o in parts if o.name.startswith('mnt')][0]
boolean(base, mbox('rail', P['mx0'] - 0.1, P['mx1'] + 0.1, P['my0'] - 0.05, P['my0'] + 0.14, -0.43, 0.43)); clean(base)
mz = P['mz']; my0 = P['my0']
P_(mcyl('pin2', 'z', P['mx0'] + 0.15, my0 + 0.22, 0.07, mz - 0.02, mz + 0.05, 0.015, 24), 'screw')
P_(mcyl('pin', 'z', P['lx1'] - 0.1, my0 + 0.2, 0.08, min(P['lz0'], P['lz1']) - 0.02, min(P['lz0'], P['lz1']) + 0.1, 0.02, 24), 'screw')

if LASER != 'dbal':
    p = P
    # top turrets: slotted brass coin recessed in the windage turret; elevation button with 7 dimples
    z0 = p['ctop'] - 0.05
    slotted('coinI', 'y', p['cx'], p['cz'], p['tr'] - 0.08, z0, p['ctop'] - 0.005, 'brass')
    pad = mcyl('pad', 'y', p['bx'], p['bz'], p['tr'] - 0.08, p['ctop'] - 0.09, p['ctop'] - 0.045, 0.01, 32)
    dm = [mcyl('dm%d' % i, 'y', p['bx'] + (0 if i == 0 else 0.13 * math.cos(math.pi / 3 * i)), p['bz'] + (0 if i == 0 else 0.13 * math.sin(math.pi / 3 * i)),
               0.035, p['ctop'] - 0.075, p['ctop'] - 0.03, 0, 10) for i in range(7)]
    boolean(pad, join(dm)); P_(pad, 'knurl')
    # side battery cap: recessed brass coin with slot
    slotted('capI', 'z', p['sx'], p['sy'], p['sr'] - 0.08, p['hz1'] + 0.065, p['hz1'] + 0.115, 'brass')
    # flip cover, open, resting on the +z flank of tube A, with hinge pin and thumb tab
    xfA = p['aXf']; cr = min(p['aR'] * 0.85, 0.46); cx0 = xfA - 0.2 - cr - 0.12; zf = p['aCz'] + p['aR']
    P_(mcyl('flip', 'z', cx0, p['aCy'] - 0.02, cr, zf - 0.05, zf + 0.06, 0.04, 40), 'body')
    P_(mcyl('flipb', 'z', cx0 - cr + 0.02, p['aCy'] + 0.02, 0.1, zf - 0.04, zf + 0.09, 0.03, 24), 'body')
    P_(mcyl('flipp', 'y', cx0 - cr - 0.02, zf + 0.02, 0.045, p['aCy'] - cr * 0.5, p['aCy'] + cr * 0.5, 0.01, 16), 'screw')
    # rear: grooved mode knob, selector dial with pointer fin, indicator window
    knurled('knob', 'x', p['ky'], p['kz'], p['kr'], p['kx0'], p['hx0'] + 0.1, 22)
    sy, sz = p['hy1'] * 0.55, p['bCz']
    P_(mcyl('sel', 'x', sy, sz, 0.26, p['hx0'] - 0.08, p['hx0'] + 0.1, 0.03), 'body')
    P_(mbox('fin', p['hx0'] - 0.13, p['hx0'] - 0.05, sy - 0.045, sy + 0.045, sz - 0.04, sz + 0.34, 0.025), 'body')
    P_(mcyl('win', 'x', p['hy1'] - 0.3, (p['aCz'] + p['bCz']) / 2, 0.09, p['hx0'] - 0.03, p['hx0'] + 0.1, 0.01, 24), 'amber' if LASER == 'le221' else 'glass')
    # bezel lips: thin ring groove on each emitter bezel (machined step)
    for t in 'AB':
        cy, cz, r, xf = p[t.lower() + 'Cy'], p[t.lower() + 'Cz'], p[t.lower() + 'R'], p[t.lower() + 'Xf']
        g = mcyl('bg', 'x', cy, cz, r + 0.071, xf - 0.2, xf - 0.17, 0, 64)
        boolean(g, mcyl('bgi', 'x', cy, cz, r + 0.045, xf - 0.22, xf - 0.15, 0, 64)); boolean(body, g)
    if LASER == 'le221':
        cy, cz, r, xf = LE221_CAP
        # LE221 second tube: knurled end cap (24 grooves) with a flat centre, not an emitter lens
        boolean(body, mcyl('capcut', 'x', cy, cz, r + 0.2, xf - 0.25, xf + 0.2, 0, 64))
        cap = join([mcyl('kt', 'x', cy, cz, r, p['hx1'] - 0.3, xf - 0.22, 0.03), mcyl('kb', 'x', cy, cz, r + 0.07, xf - 0.25, xf, 0.03)])
        boolean(cap, rings('kgr', 'x', cy, cz, r + 0.07, xf - 0.2, xf - 0.02, 24, 0.03)); boolean(cap, mcyl('kch', 'x', cy, cz, r - 0.1, xf - 0.12, xf + 0.05, 0, 48)); P_(cap, 'knurl')
        boolean(body, mcyl('khole', 'x', cy, cz, r - 0.1, xf - 0.6, xf + 0.2, 0, 48)); clean(body)
        P_(mcyl('kface', 'x', cy, cz, r - 0.1, xf - 0.45, xf - 0.43, 0.0, 48), 'screw')   # dark recessed bottom of the cap opening
else:
    p = P
    # front chamfers: 45-degree cuts on the two top front corners of the front block (Steiner d1 photo, size approx)
    hw, fh, hx1 = p['hw'], p['fh'], p['hx1']; ch_ = 0.26
    for s in (-1, 1):
        pr = prism('cham', [(hx1 - ch_, fh + 0.01), (hx1 + 0.01, fh - ch_), (hx1 + 0.01, fh + 0.3), (hx1 - ch_ - 0.3, fh + 0.3)], min(s * (hw - ch_), s * (hw + 0.3)), max(s * (hw - ch_), s * (hw + 0.3)))
        boolean(body, pr)
    # emitter tubes: black bezel rings with recessed lens + glass (IR POINT) / tan illuminator bezel ring
    for nm in 'LR':
        cy, cz, r = p['p%sy' % nm], p['p%sz' % nm], p['p%sr' % nm]; xf = hx1 + p['p%sp' % nm]
        bz = mcyl('pb' + nm, 'x', cy, cz, r + 0.035, xf - 0.1, xf + 0.005, 0.02)
        boolean(bz, mcyl('pbc' + nm, 'x', cy, cz, r - 0.06, xf - 0.2, xf + 0.2)); P_(bz, 'screw' if nm == 'L' else 'body')
        if nm == 'L':
            tube = mcyl('ptL', 'x', cy, cz, r + 0.005, hx1 - 0.05, xf - 0.08, 0.02)
            boolean(tube, mcyl('ptLc', 'x', cy, cz, r - 0.05, hx1 - 0.1, xf)); P_(tube, 'screw')
        P_(mcyl('pg' + nm, 'x', cy, cz, r - 0.08, xf - 0.035, xf - 0.025), 'glass')
    # battery cap: knurled rim (straight grooves), solid face with coin slot (kept from v3)
    cy, cz, r = p['pCy'], p['pCz'], p['pCr']; xf = hx1 + p['pCp']
    boolean(body, rings('capk', 'x', cy, cz, r, hx1 - 0.05, xf - 0.005, 30, 0.018))
    # side windage / elevation adjusters (knurled, black), both sides
    for s, nm in ((1, 'R'), (-1, 'L')):
        knurled('aA' + nm, 'z', p['aax'], p['aay'], p['aar'], *sorted((s * (hw - 0.1), s * (hw + 0.14))), 24, slot=True)
        knurled('aB' + nm, 'z', p['abx'], p['aby'], p['abr'], *sorted((s * (hw - 0.1), s * (hw + 0.12))), 16)
    # top: knurled black mode selector (turA), tan turret pad with coin (turB), slotted black adjuster (turC)
    knurled('turA', 'y', p['t1x'], p['t1z'], p['t1r'], fh - 0.1, fh + 0.12, 28, 'screw')
    P_(mcyl('turAtop', 'y', p['t1x'], p['t1z'], p['t1r'] - 0.03, fh + 0.12, fh + 0.15, 0.015, 48), 'screw')
    tc = mcyl('turC', 'y', p['t3x'], p['t3z'], p['t3r'], fh - 0.1, fh + 0.12, 0.03)
    boolean(tc, mcyl('turCr', 'y', p['t3x'], p['t3z'], p['t3r'] - 0.06, fh + 0.08, fh + 0.3)); P_(tc, 'screw')
    slotted('turCi', 'y', p['t3x'], p['t3z'], p['t3r'] - 0.08, fh + 0.04, fh + 0.115, 'knurl')
    slotted('turBi', 'y', p['t2x'], p['t2z'], p['t2r'] - 0.09, fh + 0.06, fh + 0.095, 'knurl')
    # rubber lens cap tether loop on the illuminator
    xR = hx1 + p['pRp']
    torus('tether', (xR - 0.1, p['pRy'] + p['pRr'] + 0.08, p['pRz']), 0.18, 0.028, (math.pi / 2, 0, 0), 'rubber')

# shift so y = 0 is the rail top: mount bottom -> -0.14
ymin = min(v.co.z for o in parts for v in o.data.vertices)
dy = -0.14 - ymin
import bpy
for o in parts:
    for v in o.data.vertices: v.co.z += dy
xs = [v.co.x for o in parts for v in o.data.vertices]; cx = (min(xs) + max(xs)) / 2
for o in parts:
    for v in o.data.vertices: v.co.x -= cx
zs = [v.co.z for o in parts for v in o.data.vertices]; ys = [-v.co.y for o in parts for v in o.data.vertices]
print('BMG', LASER, 'L %.3f  H(top..mount) %.3f  W %.3f' % (max(xs) - min(xs), max(zs) - min(zs), max(ys) - min(ys)), 'tris', sum(tris(o) for o in parts))
export_glb(out, parts); print('WROTE', out)
