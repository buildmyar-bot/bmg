"""v25 laser mockup definitions: primitive specs per family, shared by the silhouette fitter (lasers_fit.py, numpy/cv2) and the Blender
builder (lasers_prim.py). Pure python. Frame: x +muzzle, y 0 = housing bottom (mount below, negative), +z right.
A spec is dict(kind='box'|'cyl', name, mat, bev, ...) ; box: b=[x0,x1,y0,y1,z0,z1] ; cyl: ax='x'|'y'|'z', c=(a,b), r, t=(t0,t1)
  (ax x: c=(y,z); ax y: c=(x,z); ax z: c=(x,y); t = extent along the axis)."""
def box(name, b, bev=0.04, mat='body'): return dict(kind='box', name=name, b=list(b), bev=bev, mat=mat)
def cyl(name, ax, c, r, t, bev=0.03, mat='body'): return dict(kind='cyl', name=name, ax=ax, c=tuple(c), r=r, t=tuple(t), bev=bev, mat=mat)

def holo(p):
    """Holosun family: squared rear housing, a front lobe on each side, two front tubes with bezel rings, two top turrets side by side,
    side cap boss, rear knob, QD mount block + lever block."""
    L = []
    L.append(box('house', [p['hx0'], p['hx1'], 0, p['hy1'], p['hz0'], p['hz1']], p['hb']))
    if p['lbx'] > p['hx1'] + 0.1: L.append(box('lobeB', [p['hx1'] - 0.1, p['lbx'], 0.1, p['lby'], p['hz0'], p['lbz']], 0.06))
    if p['lax'] > p['hx1'] + 0.1: L.append(box('lobeA', [p['hx1'] - 0.1, p['lax'], 0.1, p['lay'], p['laz'], p['hz1']], 0.06))
    L.append(box('bridge', [p['hx1'] - 0.3, p['hx1'] + p['brl'], 0.15, p['brh'], p['bCz'], p['aCz']], 0.03))
    for t in 'AB':
        cz, cy, r, xf = p[t.lower() + 'Cz'], p[t.lower() + 'Cy'], p[t.lower() + 'R'], p[t.lower() + 'Xf']; x0 = p['hx1'] - 0.3
        mat = 'knurl' if (t == 'B' and p.get('knurlB')) else 'body'
        L.append(cyl('tube' + t, 'x', (cy, cz), r, (x0, xf - 0.22), 0.03, mat))
        L.append(cyl('bez' + t, 'x', (cy, cz), r + 0.07, (xf - 0.25, xf), 0.025, mat))
        L.append(cyl('lens' + t, 'x', (cy, cz), r - 0.1, (xf, xf + 0.02), 0, 'dark'))
    L.append(cyl('coin', 'y', (p['cx'], p['cz']), p['tr'], (p['hy1'] - 0.1, p['ctop']), 0.04))
    L.append(cyl('btn', 'y', (p['bx'], p['bz']), p['tr'], (p['hy1'] - 0.1, p['ctop'] - 0.04), 0.04))
    L.append(cyl('cap', 'z', (p['sx'], p['sy']), p['sr'], (p['hz1'] - 0.1, p['hz1'] + 0.12), 0.03))
    L.append(cyl('knob', 'x', (p['ky'], p['kz']), p['kr'], (p['kx0'], p['hx0'] + 0.1), 0.03, 'knurl'))
    L.append(box('mnt', [p['mx0'], p['mx1'], p['my0'], 0.02, -p['mz'], p['mz']], 0.03))
    L.append(box('mntlever', [p['lx0'], p['lx1'], p['ly0'], p['ly1'], p['lz0'], p['lz1']], 0.03))
    return L

def dbal(p):
    """Steiner DBAL-I2: tall rear block, lower front block stepped off it, two front ports + side adjusters, three top turrets, mount."""
    L = []
    L.append(box('rear', [p['hx0'], p['xs'], 0, p['rh'], -p['hw'], p['hw']], p['hb']))
    L.append(box('front', [p['xs'], p['hx1'], 0, p['fh'], -p['hw'], p['hw']], p['hb']))
    for nm, mat in (('L', 'dark'), ('C', 'dark'), ('R', 'body')):
        L.append(cyl('port' + nm, 'x', (p['p%sy' % nm], p['p%sz' % nm]), p['p%sr' % nm], (p['hx1'] - 0.1, p['hx1'] + p['p%sp' % nm]), 0.025, mat))
    for s, nm in ((1, 'R'), (-1, 'L')):
        L.append(cyl('adjA' + nm, 'z', (p['aax'], p['aay']), p['aar'], sorted((s * (p['hw'] - 0.1), s * (p['hw'] + 0.14))), 0.02, 'knurl'))
        L.append(cyl('adjB' + nm, 'z', (p['abx'], p['aby']), p['abr'], sorted((s * (p['hw'] - 0.1), s * (p['hw'] + 0.12))), 0.02, 'knurl'))
    L.append(cyl('turA', 'y', (p['t1x'], p['t1z']), p['t1r'], (p['fh'] - 0.1, p['fh'] + 0.12), 0.03, 'dark'))
    L.append(cyl('turB', 'y', (p['t2x'], p['t2z']), p['t2r'], (p['fh'] - 0.1, p['fh'] + 0.1), 0.03, 'body'))
    L.append(cyl('turC', 'y', (p['t3x'], p['t3z']), p['t3r'], (p['fh'] - 0.1, p['fh'] + 0.12), 0.03, 'dark'))
    L.append(box('mnt', [p['mx0'], p['mx1'], p['my0'], 0.02, -p['mz'], p['mz']], 0.03))
    L.append(box('mntlever', [p['lx0'], p['lx1'], p['ly0'], p['ly1'], p['lz0'], p['lz1']], 0.03))
    return L

HOLO0 = dict(hx0=-1.4, hx1=0.3, hz0=-0.8, hz1=0.8, hy1=1.0, hb=0.07, lbx=1.0, lbz=0.0, lby=0.85, lax=0.0, lay=0.85, laz=0.0, brl=0.7, brh=0.8,
    aCz=0.45, aCy=0.55, aR=0.42, aXf=1.7, bCz=-0.45, bCy=0.55, bR=0.4, bXf=1.7, knurlB=False,
    cx=-0.3, cz=0.35, bx=-0.3, bz=-0.35, tr=0.28, ctop=1.34, sx=-0.2, sy=0.55, sr=0.25, kz=0.4, ky=0.55, kr=0.3, kx0=-1.7,
    mx0=-0.5, mx1=0.8, mz=0.55, my0=-0.4, lx0=-1.3, lx1=0.3, lz0=-1.0, lz1=-0.8, ly0=-0.25, ly1=0.15)
PHOTOS = {  # key, file, initial az, el
 'le221': [('main', 'le221_main.webp', 40, 22), ('p1', 'le221_1.webp', -45, 25), ('p3', 'le221_3.webp', -135, 28), ('p4', 'le221_4.webp', -135, 25), ('p5', 'le221_5.webp', -90, 12), ('p6', 'le221_6.webp', 90, 12)],
 'le420': [('main', 'le420_main.webp', 40, 22), ('p1', 'le420_1.webp', -45, 25), ('p3', 'le420_3.webp', -90, 30), ('p4', 'le420_4.webp', 90, 30)],
 'dbal': [('d1', 'd1.png', 45, 30), ('d2', 'd2.png', -140, 30)]}
EXT = {'le221': (3.43, 1.34, 1.77), 'le420': (3.66, 1.46, 3.07), 'dbal': (3.5, 1.59, 2.75)}   # L, H, W
INIT = {}
INIT['le221'] = dict(HOLO0, hx0=-1.5, hx1=1.2, hz0=-0.88, hz1=0.88, hy1=0.95, lbx=0.0, lax=0.0, brl=0.0, brh=0.8,
    aCz=0.44, aCy=0.5, aR=0.4, aXf=1.715, bCz=-0.44, bCy=0.5, bR=0.4, bXf=1.715, knurlB=True, cx=-0.1, cz=0.4, bx=-0.1, bz=-0.4, ctop=1.34, kx0=-1.715, kz=0.4, ky=0.5, kr=0.25,
    mx0=-0.3, mx1=0.7, mz=0.5, lx0=-1.2, lx1=0.2, lz0=-1.0, lz1=-0.85)
INIT['le420'] = dict(HOLO0, hx0=-1.65, hx1=1.4, hz0=-1.52, hz1=1.52, hy1=1.15, lbx=0.0, lax=0.0, brl=0.0, aCz=0.8, aCy=0.62, aR=0.6, aXf=1.83, bCz=-0.8, bCy=0.62, bR=0.58, bXf=1.83,
    cx=0.1, cz=0.8, bx=0.1, bz=-0.8, tr=0.3, ctop=1.46, kz=0.8, kr=0.35, kx0=-1.83, mx0=-0.4, mx1=1.0, mz=0.6, lz0=-1.4, lz1=-1.2, ly0=-0.25, ly1=0.15)
INIT['dbal'] = dict(hx0=-1.75, hx1=1.0, xs=-0.5, hw=1.3, rh=1.05, fh=0.85, hb=0.05, pLy=0.5, pLz=0.95, pLr=0.3, pLp=0.12, pCy=0.4, pCz=0.05, pCr=0.27, pCp=0.3, pRy=0.55, pRz=-0.85, pRr=0.42, pRp=0.72,
    aax=0.6, aay=0.45, aar=0.3, abx=0.2, aby=0.4, abr=0.18, t1x=0.2, t1z=-0.7, t1r=0.26, t2x=-0.1, t2z=0.7, t2r=0.3, t3x=0.6, t3z=-0.2, t3r=0.22,
    mx0=-0.5, mx1=0.7, mz=0.5, my0=-0.35, lx0=-1.0, lx1=0.0, lz0=-0.9, lz1=-0.7, ly0=-0.3, ly1=0.1)
FAM = {'le221': holo, 'le420': holo, 'dbal': dbal}
# keypoints: (photo key, primitive name, pixel x, pixel y in the original photo) = centre of that cylinder's top face, measured by eye
KP = {'le221': [('main', 'coin', 396, 334), ('main', 'btn', 636, 289), ('p4', 'coin', 663, 327), ('p4', 'btn', 517, 370), ('p5', 'coin', 650, 305), ('p5', 'btn', 640, 365)],
      'le420': [('p3', 'coin', 574, 288), ('p3', 'btn', 603, 376), ('p4', 'coin', 409, 391), ('p4', 'btn', 418, 294), ('main', 'coin', 393, 460), ('main', 'btn', 705, 385)],
      'dbal': [('d1', 'turB', 1057, 665), ('d1', 'turA', 1272, 752), ('d1', 'turC', 875, 950), ('d2', 'turB', 887, 880), ('d2', 'turA', 645, 694), ('d2', 'turC', 1040, 573)]}

def params(laser):
    """Full parameter dict for a laser (LE321's v24b fit lacks the keys added later: fill them with the v24 values)."""
    import json
    P = json.load(open(__file__.rsplit('/', 1)[0] + '/lasers/%s_fit.json' % laser))['P']
    if laser == 'le321': P = dict(HOLO0, **dict(P, hb=0.07, lax=0.0, brl=0.9, brh=0.95, tr=0.3, ctop=1.46, sr=0.28, knurlB=False))
    return P
FAM['le321'] = holo
