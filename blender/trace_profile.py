"""Trace the side silhouette of a part from a white-background product photo into model coordinates.
Usage: python3 blender/trace_profile.py <photo> <out.json> --ppi 121.3 --origin PX PY X Y [--flip]
  origin: pixel (PX,PY) maps to model (X,Y). Model frame: inches, +x muzzle, +y up. --flip if the muzzle points left in the photo.
Writes {"outer": [[x,y],...], "holes": [[[x,y],...],...]} (simplified polygons)."""
import cv2, json, sys, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('photo'); ap.add_argument('out')
ap.add_argument('--ppi', type=float, required=True); ap.add_argument('--origin', type=float, nargs=4, required=True)
ap.add_argument('--flip', action='store_true'); ap.add_argument('--eps', type=float, default=1.2); ap.add_argument('--thr', type=int, default=232)
ap.add_argument('--open', type=int, default=5)
a = ap.parse_args()
im = cv2.imread(a.photo, cv2.IMREAD_GRAYSCALE)
mask = (im < a.thr).astype(np.uint8) * 255
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
if a.open: mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((a.open, a.open), np.uint8))   # drops thin pins/screws sticking out
cs, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
px0, py0, X0, Y0 = a.origin
def conv(c):
    c = cv2.approxPolyDP(c, a.eps, True)[:, 0, :]
    return [[round(X0 + (-(p[0]-px0) if a.flip else (p[0]-px0))/a.ppi, 4), round(Y0 - (p[1]-py0)/a.ppi, 4)] for p in c]
outer_i = max(range(len(cs)), key=lambda i: cv2.contourArea(cs[i]) if hier[0][i][3] < 0 else 0)
holes = [conv(cs[i]) for i in range(len(cs)) if hier[0][i][3] == outer_i and cv2.contourArea(cs[i]) > 400]
json.dump({'outer': conv(cs[outer_i]), 'holes': holes}, open(a.out, 'w'))
print('outer pts', len(conv(cs[outer_i])), 'holes', [len(h) for h in holes])
