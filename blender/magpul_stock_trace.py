"""Trace the Magpul MOE SL stock side photo (previews/ref-magpul-sl-stock-03.jpg, magpul.com) into blender/magpul_sl_profile.json.
Scale: 122 px/in from the published 7.3 x 5.3 in. Model frame (stock group): +x forward, front of the stock at x -2.55, tube axis y 0,
stock top y +0.714 (0.14 in of wall over a 1.148 in mil-spec tube). Photo has the muzzle on the left."""
import cv2, json, numpy as np
PPI, PX0, PY0, X0, Y0 = 122.0, 147, 308, -2.55, 0.714
im = cv2.imread('previews/ref-magpul-sl-stock-03.jpg', 0)
mask = (im < 200).astype(np.uint8) * 255
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
cs, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
oi = max(range(len(cs)), key=lambda i: cv2.contourArea(cs[i]) if hier[0][i][3] < 0 else 0)
def conv(c, eps=1.6):
    c = cv2.approxPolyDP(c, eps, True)[:, 0, :]
    return [[round(X0 - (p[0] - PX0) / PPI, 3), round(Y0 - (p[1] - PY0) / PPI, 3)] for p in c]
holes = [conv(cs[i], 1.2) for i in range(len(cs)) if hier[0][i][3] == oi and cv2.contourArea(cs[i]) > 300]
sil = np.zeros_like(mask); cv2.drawContours(sil, [cs[oi]], -1, 255, -1)
H, W = sil.shape
# rear edge per row (the butt pad follows it)
xr = np.array([np.where(sil[y] > 0)[0].max() if sil[y].any() else -1 for y in range(H)])
# pocket: silhouette eroded by the rim, below the shroud ledge (y px 520 in the 1200 px photo), ahead of the pad
rim = int(0.22 * PPI); er = cv2.erode(sil, np.ones((2 * rim + 1, 2 * rim + 1), np.uint8))
ledge = int(PY0 + 1.30 * PPI)
pk = er.copy(); pk[:ledge, :] = 0
padx = int(0.46 * PPI)
for y in range(H):
    if xr[y] > 0: pk[y, max(xr[y] - padx - rim, 0):] = 0
pcs, _ = cv2.findContours(pk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
pocket = [conv(c, 2.5) for c in pcs if cv2.contourArea(c) > 2000]
# butt pad = the rear 0.46 in band along the rear edge (smoothed), with horizontal ribs on its back face; body = the rest
xs_ = np.array(xr, dtype=float); ok = xs_ > 0; k = 21
xr_s = xs_.copy(); xr_s[ok] = np.convolve(np.pad(xs_[ok], k // 2, mode='edge'), np.ones(k) / k, mode='valid')
cols = np.arange(W)[None, :]
inner = (xr_s - padx)[:, None]
body_m = (sil > 0) & (cols < inner)
pad_m = (sil > 0) & (cols >= inner)
rib = np.zeros(H); y0r, y1r = int(PY0 + 0.45 * PPI), int(PY0 + 4.6 * PPI)
for y in range(y0r, y1r):
    t = ((y - y0r) / (0.205 * PPI)) % 1.0; rib[y] = 0.07 * PPI * (1 - abs(2 * t - 1))           # triangle wave, 0.07 in deep, 0.205 in pitch
pad_m &= cols <= (xr_s - rib)[:, None]
def big(m, eps):
    c, _ = cv2.findContours(m.astype(np.uint8) * 255, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); return conv(c, eps)
body_poly, pad_poly = big(body_m, 1.8), big(pad_m, 0.9)
json.dump({'body': body_poly, 'pad': pad_poly, 'outer': conv(cs[oi]), 'holes': holes, 'pocket': pocket, 'ledge_y': round(Y0 - (ledge - PY0) / PPI, 3),
           'rear': [[round(X0 - (xr[y] - PX0) / PPI, 3), round(Y0 - (y - PY0) / PPI, 3)] for y in range(PY0, H, 6) if xr[y] > 0]}, open('blender/magpul_sl_profile.json', 'w'))
print('body', len(body_poly), 'pad', len(pad_poly), 'outer', len(conv(cs[oi])), 'holes', [len(h) for h in holes], 'pocket', [len(p) for p in pocket], 'ledge', Y0 - (ledge - PY0) / PPI)
ov = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR); cv2.drawContours(ov, [cs[oi]], -1, (0, 0, 255), 2)
for p in pcs: cv2.drawContours(ov, [p], -1, (0, 160, 0), 2)
cv2.imwrite('/tmp/mp/overlay.png', ov)
