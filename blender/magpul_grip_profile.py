"""Build the smoothed side profiles of the Magpul MOE and MOE SL grips from the traced silhouettes (no Blender needed).
Inputs (blender/trace_profile.py output, grip mount frame: inches, origin = grip screw boss, +x forward, y 0 = tang pad level, top-front corner x 0.40):
  magpul_moe_profile.json     <- previews/ref-magpul-moe-grip-side-lineart-fde.jpg (maker's side drawing, tan fill masked)
  magpul_sl_grip_profile.json <- previews/ref-magpul-sl-grip-02.jpg (side photo on a rifle; top cut along the lower's contour)
Output magpul_moe_side.json / magpul_sl_side.json: {"poly": [[x,y],...]} closed, counter-clockwise.
MOE: traced as is (pad flattened at y 0, front face clamped to x <= 0.40, horn and palm shelf from the drawing).
SL: below y -0.35 from the photo trace; above it the MOE horn/pad (the SL photo hides the horn behind the lower), shifted to meet the SL rear edge.
Usage: python3 blender/magpul_grip_profile.py"""
import json, numpy as np, cv2, math
D = __file__.rsplit('/', 1)[0]
PPI = 200
def load(f): return np.array(json.load(open(D + '/' + f))['outer'])
def raster(P, w=1400, h=1100, ox=3.0, oy=1.2):
    m = np.zeros((h, w), np.uint8); pts = np.array([[int(round((p[0] + ox) * PPI)), int(round((oy - p[1]) * PPI))] for p in P], np.int32); cv2.fillPoly(m, [pts], 255); return m
def unraster(m, ox=3.0, oy=1.2):
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    return np.array([[x / PPI - ox, oy - y / PPI] for x, y in c])
def smooth(P, sigma=0.05, step=0.01):
    P = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = d[-1]; n = int(L / step)
    s = np.linspace(0, L, n, endpoint=False); X = np.interp(s, d, P[:, 0]); Y = np.interp(s, d, P[:, 1])
    k = int(sigma / step * 3); w = np.exp(-0.5 * (np.arange(-k, k + 1) * step / sigma) ** 2); w /= w.sum()
    pad = lambda v: np.r_[v[-k:], v, v[:k]]
    return np.c_[np.convolve(pad(X), w, 'valid'), np.convolve(pad(Y), w, 'valid')]
def xs_at(P, y):
    xs = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if (a[1] - y) * (b[1] - y) < 0: xs.append(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
    return sorted(xs)
def finish(P, eps=0.006):
    P = cv2.approxPolyDP(P.astype(np.float32).reshape(-1, 1, 2), eps, True)[:, 0, :]
    a = 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return (P if a > 0 else P[::-1])

moe = load('magpul_moe_profile.json'); sl = load('magpul_sl_grip_profile.json')
# --- MOE: raster, flatten the pad (top edge of the body part below x -1.0 stays y 0), clamp the front to x <= 0.40
m = raster(moe)
m[:int((1.2 - 0.0) * PPI), :int((3.0 + 0.40) * PPI)] = m[:int((1.2 - 0.0) * PPI), :int((3.0 + 0.40) * PPI)]  # pad already ~y 0 in the trace
m[:, int((3.0 + 0.40) * PPI) + 1:] = 0
def front_face(m):                       # front shelf: flat face at x 0.40 from the pad down to y -1.2 (fills the trace's small jog, keeps the trigger-guard seat rule)
    m[int((1.2 + 1.2) * PPI):int((1.2 + 0.0) * PPI) + 0, :] = m[int((1.2 + 1.2) * PPI):int((1.2 + 0.0) * PPI) + 0, :]
    r0, r1 = int((1.2 - 0.0) * PPI), int((1.2 + 1.2) * PPI); c0, c1 = int((3.0 + 0.2) * PPI), int((3.0 + 0.40) * PPI)
    m[r0:r1, c0:c1] = 255; m[:, c1 + 1:] = 0
    # the horn's front wall stays behind the lower's tang rear face (x -1.06): no material above the pad in front of it
    m[:r0 - 2, int((3.0 - 1.06) * PPI):] = 0
    return m
m = front_face(m)
moeP = smooth(unraster(m), 0.045)
# --- SL
YJ = -0.35
xm = xs_at(moeP, YJ); xl = xs_at(smooth(sl, 0.045), YJ)
dx = xl[0] - xm[0]; print('rear edge at y', YJ, 'MOE', round(xm[0], 3), 'SL', round(xl[0], 3), 'shift', round(dx, 3))
mu = raster(moeP + [dx * 0.0, 0]); ms = raster(smooth(sl, 0.045))
top = mu.copy(); top[int((1.2 - YJ) * PPI):, :] = 0
low = ms.copy(); low[:int((1.2 - YJ) * PPI), :] = 0
# shift the MOE upper part's rear half by dx (only below the horn base) -- apply a gentle horizontal shear on rows above YJ that fades to 0 at y 0.3
slm = np.zeros_like(top)
for r in range(top.shape[0]):
    y = 1.2 - r / PPI; sh = int(round(dx * PPI * max(0.0, min(1.0, (0.3 - y) / 0.65))))
    row = top[r]; 
    if sh: row = np.roll(row, sh); 
    slm[r] = row
comb = front_face(cv2.bitwise_or(slm, low)); comb = cv2.morphologyEx(comb, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
slP = smooth(unraster(comb), 0.05)
for nm, P in (('moe', moeP), ('sl', slP)):
    Q = finish(P); json.dump({'poly': [[round(float(x), 4), round(float(y), 4)] for x, y in Q]}, open('%s/magpul_%s_side.json' % (D, nm), 'w'))
    print(nm, len(Q), 'x', Q[:, 0].min().round(2), Q[:, 0].max().round(2), 'y', Q[:, 1].min().round(2), Q[:, 1].max().round(2))
