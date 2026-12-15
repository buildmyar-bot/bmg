"""v31 stock side-view tracer (mockups only, NOT wired into the app). Traces a maker/retailer side photo into blender/stocks_profile.json:
outer outline + inner holes in the app's stock frame (+x forward, x=0 at the front-most point of the stock body, tube axis y=0).
Scale: pixels per inch from the published stock length (bbox width of the traced silhouette), height printed as a cross-check.
Usage: python3 blender/stocks_trace.py   (reads /workspace/bmg-scratch/v31/ref (maker/retailer photos, not in the repo), writes the JSON + overlay PNGs to /workspace/bmg-scratch/v31/out)"""
import cv2, json, numpy as np, os, sys
R = '/workspace/bmg-scratch/v31/ref/'; O = '/workspace/bmg-scratch/v31/out/'
TOP = 0.714   # stock top above the tube axis for closed-top carbine stocks (1.148 in tube r 0.574 + 0.14 wall, as in v12)
# file, flip, roll(deg, +ccw), cut_x(frac of width: drop everything right of it, after flip/roll), threshold, L_pub, H_pub, top_y, note
CFG = {
 'ctr':  dict(f='ctr/8.jpg',  flip=False, roll=0,  cut=0.772, thr=175, L=7.0,  H=5.2, top=TOP, note='Magpul CTR, maker side photo (tube shown at right)'),
 'str':  dict(f='str/10.jpg', flip=True,  roll=0,  cut=None,  thr=185, L=7.3,  H=5.2, top=TOP, note='Magpul STR, maker side photo (butt at right, flipped)'),
 'slk':  dict(f='slk/11.jpg', flip=True,  roll=0,  cut=None,  thr=185, L=6.6,  H=4.3, top=TOP, note='Magpul MOE SL-K, maker side photo (butt at right, flipped)'),
 'mod0': dict(f='wing/3.jpg', flip=False, roll=-18.5, cut=None, cutline=((562,610),(616,760)), thr=170, L=6.75, H=4.9, top=TOP, tf=True, note='BCM Mod 0, retailer photo on a rifle (near-side, ~12 deg roll, mild perspective); L/H from retailer copy'),
 'prs':  dict(f='prs/10.jpg', flip=False, roll=0,  cut=None,  thr=185, L=12.5, H=5.6, top=0.78, byH=True, tf=True, note='Magpul PRS Gen3, maker left-side photo (pad shown extended)'),
 'a2':   dict(f='a2/1.jpg',   flip=False, roll=0,  cut=None,  thr=200, L=10.6, H=5.0, top=0.62, tf=True, note='Aero A2 fixed stock, maker side photo; L/H from retailer shipping dims (approx)'),
}
def load(c):
    im = cv2.imread(R + c['f']); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    keep = np.full(g.shape, 255, np.uint8)
    if c.get('cutline'):      # drop everything on the +x side of a slanted line (original photo px): the tube / rifle in front of the stock
        (x1, y1), (x2, y2) = c['cutline']; yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
        keep[(xx - x1) * (y2 - y1) - (yy - y1) * (x2 - x1) > 0] = 0     # right of the line (y down)
    if c['flip']: g = g[:, ::-1].copy(); im = im[:, ::-1].copy(); keep = keep[:, ::-1].copy()
    if c['roll']:
        h, w = g.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), c['roll'], 1.0)
        g = cv2.warpAffine(g, M, (w, h), borderValue=255); im = cv2.warpAffine(im, M, (w, h), borderValue=(255, 255, 255))
        keep = cv2.warpAffine(keep, M, (w, h), flags=cv2.INTER_NEAREST, borderValue=255)
    c['_keep'] = keep
    return im, g
def trace(k, c):
    im, g = load(c); h, w = g.shape
    mask = (g < c['thr']).astype(np.uint8) * 255
    if c['cut']: mask[:, int(c['cut'] * w):] = 0
    if c.get('cutline'): mask[c['_keep'] == 0] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); mask = ((lab == i) * 255).astype(np.uint8)
    cs, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    oi = max(range(len(cs)), key=lambda j: cv2.contourArea(cs[j]) if hier[0][j][3] < 0 else 0)
    x0, y0, bw, bh = cv2.boundingRect(cs[oi]); ppi = (bh / c['H']) if c.get('byH') else bw / c['L']
    ytop = y0
    if c.get('tf'): ytop = int(np.where(mask[:, x0 + bw - 30] > 0)[0].min())   # top of the stock at its front edge
    print(k, 'bbox', bw, bh, 'ppi %.1f' % ppi, 'height %.2f in (published %.1f)' % (bh / ppi, c['H']), 'length %.2f' % (bw / ppi))
    # frame: x=0 at the front-most (right-most) pixel, y=0 at tube axis = top - top_y inches
    xf = x0 + bw
    def conv(cn, eps):
        p = cv2.approxPolyDP(cn, eps, True)[:, 0, :]
        return [[round((q[0] - xf) / ppi, 3), round(c['top'] - (q[1] - ytop) / ppi, 3)] for q in p]
    holes = [conv(cs[j], 1.5) for j in range(len(cs)) if hier[0][j][3] == oi and cv2.contourArea(cs[j]) > 0.012 * ppi * ppi * 25]
    outer = conv(cs[oi], 2.0)
    ov = im.copy(); cv2.drawContours(ov, [cs[oi]], -1, (0, 200, 0), 2)
    for j in range(len(cs)):
        if hier[0][j][3] == oi and cv2.contourArea(cs[j]) > 300: cv2.drawContours(ov, [cs[j]], -1, (0, 0, 255), 2)
    cv2.imwrite(O + 'trace_%s.png' % k, cv2.resize(ov, None, fx=0.6, fy=0.6))
    return dict(outer=outer, holes=holes, ppi=round(ppi, 2), L=c['L'], H=c['H'], hmeas=round(bh / ppi, 2), lmeas=round(bw / ppi, 2), top=c['top'], note=c['note'], file=c['f'])
if __name__ == '__main__':
    only = sys.argv[1:] or list(CFG)
    D = json.load(open(O + 'stocks_profile.json')) if os.path.exists(O + 'stocks_profile.json') else {}
    for k in only: D[k] = trace(k, CFG[k])
    json.dump(D, open(O + 'stocks_profile.json', 'w'))
