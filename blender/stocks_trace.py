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
 'mod0': dict(f='mod0b/side.jpg', up=4, flip=False, roll=0, cut=None, thr=200, L=6.75, H=4.9, top=TOP, tf=True, note='BCM Mod 0, retailer (Gun Place) clean studio side photo, 400 px, butt at left; L 6.75 / H 4.9 retailer-copy estimate (approx), photo L/H ratio agrees'),
 'prs':  dict(f='prs/10.jpg', flip=False, roll=0,  cut=None,  thr=185, L=12.5, H=5.6, top=0.78, byH=True, tf=True, note='Magpul PRS Gen3, maker left-side photo (pad shown extended)'),
 'mod3': dict(f='mod3/_TCK5222-1__69104.1740670957__22900.1743683853.jpg', flip=False, roll=0, cut=None, thr=175, L=7.05, H=5.3, top=TOP, note='BCM Mod 3, retailer true side photo; L 7.05 from a retailer listing (approx), H measured'),
 'sls':  dict(f='sls/12.jpg', crop=(860,500,1200,740), flip=True, roll=0, cut=0.815, thr=170, L=7.4,  H=5.3, top=TOP, note='Magpul MOE SL-S, maker photo of the stock on a rifle (true side, ~56 ppi, butt at right, flipped)'),
 'a2':   dict(f='a2/1.jpg',   flip=False, roll=0,  cut=None,  thr=200, L=10.6, H=5.0, top=0.62, tf=True, note='Aero A2 fixed stock, maker side photo; L/H from retailer shipping dims (approx)'),
}
def load(c):
    im = cv2.imread(R + c['f'])
    if c.get('up'): im = cv2.resize(im, None, fx=c['up'], fy=c['up'], interpolation=cv2.INTER_CUBIC)
    if c.get('crop'): x1, y1, x2, y2 = c['crop']; im = im[y1:y2, x1:x2].copy()
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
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
    holes = [conv(cs[j], 1.5) for j in range(len(cs)) if hier[0][j][3] == oi and cv2.contourArea(cs[j]) > 0.02 * ppi * ppi]
    outer = conv(cs[oi], 2.0)
    ov = im.copy(); cv2.drawContours(ov, [cs[oi]], -1, (0, 200, 0), 2)
    for j in range(len(cs)):
        if hier[0][j][3] == oi and cv2.contourArea(cs[j]) > 300: cv2.drawContours(ov, [cs[j]], -1, (0, 0, 255), 2)
    cv2.imwrite(O + 'trace_%s.png' % k, cv2.resize(ov, None, fx=0.6, fy=0.6))
    # inch-grid crop (model frame: x from the stock front, y from the tube axis) for reading feature positions
    M_ = 60; imp = cv2.copyMakeBorder(im, M_, M_, M_, M_, cv2.BORDER_CONSTANT, value=(255, 255, 255)); X0, Y0, XF, YT = x0 + M_, y0 + M_, xf + M_, ytop + M_
    z = 1000.0 / (bw + 80); gi = cv2.resize(imp[Y0 - 40:Y0 + bh + 40, X0 - 40:X0 + bw + 40], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); oy = Y0 - 40
    for xi in np.arange(-np.ceil(c['L']) - 1, 1.01, 0.5):
        px = int(((XF + xi * ppi) - (X0 - 40)) * z)
        if 0 <= px < gi.shape[1]: cv2.line(gi, (px, 0), (px, gi.shape[0]), (0, 0, 255) if xi % 1 == 0 else (255, 120, 0), 1); cv2.putText(gi, '%g' % xi, (px + 2, 12), 0, 0.4, (0, 0, 255), 1)
    for yi in np.arange(-6, 2.01, 0.5):
        py = int(((YT + (c['top'] - yi) * ppi) - oy) * z)
        if 0 <= py < gi.shape[0]: cv2.line(gi, (0, py), (gi.shape[1], py), (0, 0, 255) if yi % 1 == 0 else (255, 120, 0), 1); cv2.putText(gi, '%g' % yi, (2, py - 2), 0, 0.4, (0, 0, 255), 1)
    cv2.imwrite(O + 'grid_%s.png' % k, gi)
    return dict(outer=outer, holes=holes, ppi=round(ppi, 2), L=c['L'], H=c['H'], hmeas=round(bh / ppi, 2), lmeas=round(bw / ppi, 2), top=c['top'], note=c['note'], file=c['f'])
if __name__ == '__main__':
    only = sys.argv[1:] or list(CFG)
    D = json.load(open(O + 'stocks_profile.json')) if os.path.exists(O + 'stocks_profile.json') else {}
    for k in only: D[k] = trace(k, CFG[k])
    json.dump(D, open(O + 'stocks_profile.json', 'w')); json.dump(D, open(os.path.dirname(os.path.abspath(__file__)) + '/stocks_profile.json', 'w'))
