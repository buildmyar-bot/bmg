"""Silhouette fit of lasers_def primitives to maker photos: python3 blender/lasers_fit.py <le221|le420|dbal> <photo_dir> [iters]
Writes blender/lasers/<laser>_fit.json {P, cams:{key:[az,el,s,tx,ty,w,h,file]}}. Convex hulls of each primitive projected with per-photo
orthographic cameras vs the photo mask; overall extents are pulled to the published L x H x W."""
import cv2, numpy as np, json, math, random, sys
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import lasers_def as D
def mask(path):
    i = Image.open(path)
    if i.mode == 'RGBA': m = np.array(i.getchannel('A')) > 128
    else: m = np.array(i.convert('L')) < 238
    m = cv2.morphologyEx((m * 255).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); sc = 450.0 / max(m.shape)
    return cv2.resize(m, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) > 127, sc, m.shape[::-1]
def pts_of(s):
    if s['kind'] == 'box':
        x0, x1, y0, y1, z0, z1 = s['b']; return np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    a, b = s['c']; r = s['r']; t0, t1 = s['t']; out = []
    for k in range(24):
        ca, sa = r * math.cos(2 * math.pi * k / 24), r * math.sin(2 * math.pi * k / 24)
        for t in (t0, t1): out.append({'x': (t, a + ca, b + sa), 'y': (a + ca, t, b + sa), 'z': (a + ca, b + sa, t)}[s['ax']])
    return np.array(out, float)
def basis(az, el):
    a, e = math.radians(az), math.radians(el); d = np.array([math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)])
    r = np.cross(-d, [0, 1, 0]); r /= np.linalg.norm(r); return r, np.cross(r, -d)
def sil(prs, cam, shape, sc):
    az, el, s, tx, ty = cam[:5]; r, u = basis(az, el); m = np.zeros(shape, np.uint8)
    for pts in prs:
        xy = np.stack([tx + s * (pts @ r), ty - s * (pts @ u)], 1) * sc
        cv2.fillConvexPoly(m, cv2.convexHull(xy.astype(np.float32)).astype(np.int32), 1)
    return m > 0
def iou(a, b): return (a & b).sum() / max(1, (a | b).sum())
def autocam(prs, m, sc, az, el):
    r, u = basis(az, el); pts = np.vstack(prs); X = pts @ r; Y = -(pts @ u); ys, xs = np.nonzero(m); xs = xs / sc; ys = ys / sc
    s = 0.5 * ((xs.max() - xs.min()) / (X.max() - X.min()) + (ys.max() - ys.min()) / (Y.max() - Y.min()))
    return [az, el, s, (xs.max() + xs.min()) / 2 - s * (X.max() + X.min()) / 2, (ys.max() + ys.min()) / 2 - s * (Y.max() + Y.min()) / 2]
class Fit:
    def __init__(s, laser, pdir):
        s.wkp = 0.0; s.laser = laser; s.fam = D.FAM[laser]; s.ph = D.PHOTOS[laser]; s.M = {}
        for k, f, a, e in s.ph: s.M[k] = mask(pdir + '/' + f)
    def specs(s, P):
        if s.laser != 'dbal': P['bx'] = P['cx']; P['cz'] = P['aCz']; P['bz'] = P['bCz']   # the two top turrets sit side by side, one over each tube axis (checked on the LE321 photos)
        pass
        return s.fam(P)
    def pen(s, P, specs):
        L, H, W = D.EXT[s.laser]; keep = [s_ for s_ in specs if s.laser == 'dbal' or not s_['name'].startswith('mnt')]
        pts = np.vstack([pts_of(q) for q in keep]); e = pts.max(0) - pts.min(0); v = abs(e[0] - L) + abs(e[1] - H) + abs(e[2] - W)
        if s.laser == 'dbal':
            v += 3 * max(0, P['xs'] + 0.3) + 3 * max(0, P['fh'] - (P['rh'] - 0.15)) + sum(3 * max(0, P['xs'] + 0.2 - P['t%dx' % i]) + 6 * max(0, P['t%dr' % i] - 0.36) for i in (1, 2, 3)) + sum(6 * max(0, P[k] - 0.45) for k in ('pLr', 'pCr', 'aar', 'abr')) + 6 * max(0, P['pRr'] - 0.5)
        for q in specs:
            if q['kind'] == 'box':
                b = q['b']; v += 3 * sum(max(0, 0.08 - (b[2 * i + 1] - b[2 * i])) for i in range(3))
            else:
                v += 3 * max(0, 0.1 - q['r']) + 3 * max(0, 0.04 - (q['t'][1] - q['t'][0]))
        return v
    def kp(s, sp, cams):
        by = {q['name']: q for q in sp}; v = 0
        for k, nm, px, py in D.KP[s.laser]:
            q = by[nm]; a, b = q['c']; X = np.array((a, q['t'][1], b)); az, el, sc, tx, ty = cams[k][:5]; r, u = basis(az, el)
            v += np.hypot(tx + sc * (X @ r) - px, ty - sc * (X @ u) - py) / max(s.M[k][2])
        return v
    def total(s, P, cams):
        sp = s.specs(P); prs = [pts_of(q) for q in sp]
        return sum(1 - iou(sil(prs, cams[k], s.M[k][0].shape, s.M[k][1]), s.M[k][0]) for k in s.M) + 0.5 * s.pen(P, sp) + s.wkp * s.kp(sp, cams)
def run(laser, pdir, iters=7000, seed=1):
    random.seed(seed); F = Fit(laser, pdir); P = dict(D.INIT[laser]); cams = {}
    prs = [pts_of(q) for q in F.specs(P)]
    for k, f, a0, e0 in F.ph:
        m, sc, wh = F.M[k]; best = None
        for a in range(a0 - 40, a0 + 41, 5):
            for e in range(max(0, e0 - 15), e0 + 16, 5):
                c = autocam(prs, m, sc, a, e); v = 1 - iou(sil(prs, c, m.shape, sc), m)
                if best is None or v < best[0]: best = (v, c)
        cams[k] = best[1]; print(k, round(1 - best[0], 3), [round(float(x), 1) for x in best[1]])
    cur = F.total(P, cams); print('start', round(cur, 3))
    keys = [k for k, v in P.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and k not in ('hb', 'ctop', 'lay', 'lby', 'brl', 'lbx', 'lax', 'lbz', 'laz') ]
    for it in range(iters):
        sh = 0.5 if it > iters / 2 else 1.0
        if random.random() < 0.15:
            ck = random.choice(list(cams)); i = random.randrange(5); old = cams[ck][:]; cams[ck][i] += random.gauss(0, [2, 2, 2, 4, 4][i]) * sh
            v = F.total(P, cams)
            if v < cur: cur = v
            else: cams[ck] = old
        else:
            k = random.choice(keys); old = P[k]; P[k] += random.gauss(0, 0.06 * sh); v = F.total(P, cams)
            if v < cur: cur = v
            else: P[k] = old
        if it % 1500 == 0: print(it, round(cur, 4))
    # stage 2: cameras fixed, move only the top turrets onto the measured keypoints (silhouette barely depends on them)
    tk = ['cx'] if laser != 'dbal' else ['t1x', 't1z', 't2x', 't2z', 't3x', 't3z']; F.wkp = 1.0
    def kpl(): return F.kp(F.specs(P), cams) + 0.3 * (F.pen(P, F.specs(P)) if laser == 'dbal' else 0)
    cur = kpl()
    for it in range(4000):
        k = random.choice(tk); old = P[k]; P[k] += random.gauss(0, 0.1 if it < 2000 else 0.03); v = kpl()
        if v < cur: cur = v
        else: P[k] = old
    sp = F.specs(P); prs = [pts_of(q) for q in sp]
    print('kp err (norm px)', round(F.kp(sp, cams), 3))
    for k in F.M: print(k, 'IoU', round(iou(sil(prs, cams[k], F.M[k][0].shape, F.M[k][1]), F.M[k][0]), 3))
    out = {'P': P, 'cams': {k: [float(x) for x in cams[k]] + [F.M[k][2][0], F.M[k][2][1], dict((a, b) for a, b, c, d in F.ph)[k]] for k in cams}}
    json.dump(out, open(__file__.rsplit('/', 1)[0] + '/lasers/%s_fit.json' % laser, 'w'), indent=1)
if __name__ == '__main__': run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 7000)
