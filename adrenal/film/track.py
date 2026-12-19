"""Track the adrenal clip: points on the capsule, on the medulla's edge and on landmarks, frame by frame (Lucas-Kanade), forward-backward checked.

    python track.py CLIP [--sheet]   ->  track.npz (pts per frame, thickness per pair, fb error), track_sheet.jpg
"""
import json
import os
import sys

import cv2
import numpy as np

CLIP = sys.argv[1]
OUT = os.environ.get("ADRENAL_OUT", ".")
# pairs across the cortex, frame 0 (clip px, 480 x 640): (outer = capsule, inner = edge of the medulla / the gland's lumen)
PAIRS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pairs.json")))
LAND = PAIRS.pop("landmarks")
names = list(PAIRS)
P0 = np.array([PAIRS[k][i] for k in names for i in (0, 1)] + [LAND[k] for k in LAND], np.float32)

cap = cv2.VideoCapture(CLIP)
fr = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
n = len(fr)
lk = dict(winSize=(21, 21), maxLevel=4, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 0.01))
pts = np.zeros((n, len(P0), 2), np.float32)
pts[0] = P0
fb = np.zeros((n, len(P0)), np.float32)
for i in range(n - 1):
    p1, st, _ = cv2.calcOpticalFlowPyrLK(fr[i], fr[i + 1], pts[i].reshape(-1, 1, 2), None, **lk)
    pb, st2, _ = cv2.calcOpticalFlowPyrLK(fr[i + 1], fr[i], p1, None, **lk)
    pts[i + 1] = p1.reshape(-1, 2)
    fb[i + 1] = np.linalg.norm(pb.reshape(-1, 2) - pts[i].reshape(-1, 2), axis=1)
# whole-clip check: track the last frame back to the first and compare with the forward track's start
pb = pts[-1].reshape(-1, 1, 2).copy()
for i in range(n - 1, 0, -1):
    pb, _, _ = cv2.calcOpticalFlowPyrLK(fr[i], fr[i - 1], pb, None, **lk)
round_trip = np.linalg.norm(pb.reshape(-1, 2) - P0, axis=1)
npairs = len(names)
thick = np.stack([np.linalg.norm(pts[:, 2 * j + 1] - pts[:, 2 * j], axis=1) for j in range(npairs)], 1)
np.savez(os.path.join(OUT, "track.npz"), pts=pts, thick=thick, fb=fb, names=np.array(names), land=np.array(list(LAND)), round_trip=round_trip)
print("pairs:", names)
print("thickness frame0  :", np.round(thick[0], 1))
print("thickness frame end:", np.round(thick[-1], 1))
print("ratio end/start   :", np.round(thick[-1] / thick[0], 2), " median %.2f" % np.median(thick[-1] / thick[0]))
print("max fb error per step %.2f px; round-trip error (end->start) per point:" % fb.max(), np.round(round_trip, 1))
if "--sheet" in sys.argv:
    tiles = []
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    allf = []
    cap = cv2.VideoCapture(CLIP)
    while True:
        ok, f = cap.read()
        if not ok:
            break
        allf.append(f)
    for i in (0, n // 2, n - 1):
        v = allf[i].copy()
        for j in range(npairs):
            a, b = pts[i, 2 * j], pts[i, 2 * j + 1]
            cv2.line(v, tuple(int(x) for x in a), tuple(int(x) for x in b), (255, 255, 255), 1)
            cv2.circle(v, tuple(int(x) for x in a), 3, (0, 0, 255), -1)
            cv2.circle(v, tuple(int(x) for x in b), 3, (255, 160, 0), -1)
        for k in range(2 * npairs, len(P0)):
            cv2.circle(v, tuple(int(x) for x in pts[i, k]), 4, (0, 255, 0), -1)
        tiles.append(cv2.resize(v[170:440, 0:480], None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC))
    cv2.imwrite(os.path.join(OUT, "track_sheet.jpg"), np.vstack(tiles))
