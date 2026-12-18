"""Batch 5: EMBROIDERY-friendly designs (solid satin/fill areas, no hairlines, no hatching, few small parts).
Each design = list of (thread colour, geometry). Canvas 3200; the whole design is meant to be ~20 cm wide on the chest."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from designs4 import name_poly, label, spaced, curl_pts, end_dir, svg, LAT, FD, CX
from designs2 import bow
from designs import leaf
from make_design import bez, tapered, heart as mheart, sparkle as msparkle
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

LIL = "#DCC0E6"     # lilac thread (main)
WHT = "#F6F0FA"     # white thread (accents)
PNK = "#E9B3D3"     # soft pink thread (tiny accents)


def star4(x, y, r): return msparkle(x, y, r, 0.34).buffer(r * 0.04, join_style=1)
def heart(x, y, w): return mheart(x, y, w)


def smooth(pts): return Polygon(pts).buffer(6, join_style=1).buffer(-6, join_style=1)


def butterfly(cx, cy, span, rot=0):
    s = span / 440.0
    up = bez((8, -6), (60, -190), (215, -215), (205, -95), 30) + bez((205, -95), (200, -30), (90, -10), (8, 6), 30)[1:]
    lo = bez((8, 6), (110, 20), (175, 120), (120, 170), 30) + bez((120, 170), (70, 205), (20, 120), (8, 6), 30)[1:]
    R = unary_union([smooth(up), smooth(lo)])
    spots = unary_union([Point(130, -120).buffer(34), Point(95, 95).buffer(22)])
    wings_r = R.difference(Polygon([(0, -2), (260, -2), (260, 4), (0, 4)]).buffer(7))   # gap between upper & lower wing
    wings = unary_union([wings_r, affinity.scale(wings_r, -1, 1, origin=(0, 0))]).difference(Point(0, 0).buffer(1))
    sp = unary_union([spots, affinity.scale(spots, -1, 1, origin=(0, 0))])
    body = affinity.scale(Point(0, 0).buffer(1), 17, 120).union(Point(0, -118).buffer(22))
    ant = []
    for sg in (-1, 1):
        a = bez((0, -130), (sg * 20, -190), (sg * 60, -230), (sg * 85, -250), 20)
        ant.append(tapered(a, lambda t: 13)); ant.append(Point(sg * 85, -250).buffer(16))
    wings = wings.difference(body.buffer(14)).difference(sp.buffer(12))
    def T(g): return affinity.translate(affinity.rotate(affinity.scale(g, s, s, origin=(0, 0)), rot, origin=(0, 0)), cx, cy)
    return T(wings), T(unary_union([body] + ant)), T(sp)


def simple_tulip(cx, top, h):
    """solid 3-petal tulip, stem, two leaves. returns (petals, greens)"""
    s = h / 1000.0
    def P(x, y): return (cx + x * s, top + y * s)
    mid = smooth(bez(P(0, 330), P(-150, 300), P(-150, 60), P(0, 0), 30) + bez(P(0, 0), P(150, 60), P(150, 300), P(0, 330), 30)[1:])
    L = smooth(bez(P(-10, 340), P(-210, 330), P(-250, 120), P(-190, 30), 30) + bez(P(-190, 30), P(-110, 120), P(-60, 240), P(-10, 340), 30)[1:])
    Rr = affinity.scale(L, -1, 1, origin=(cx, 0))
    petals = unary_union([L.difference(mid.buffer(16)), Rr.difference(mid.buffer(16)), mid])
    stem = tapered(bez(P(0, 320), P(15, 520), P(-15, 760), P(0, 1000), 50), lambda t: 30 * s * 2.2)
    lf1 = leaf(P(0, 900)[0], P(0, 900)[1], 430 * s, -128, 150 * s)
    lf2 = leaf(P(0, 820)[0], P(0, 820)[1], 400 * s, -52, 140 * s)
    vein = unary_union([tapered(bez(P(0, 900), P(-90, 820), P(-170, 700), P(-250, 600), 20), lambda t: 12 * (1 - t) + 3),
                        tapered(bez(P(0, 820), P(90, 740), P(160, 640), P(235, 530), 20), lambda t: 12 * (1 - t) + 3)])
    greens = unary_union([stem, lf1, lf2]).difference(vein).difference(petals.buffer(14))
    return petals, greens


def daisy(x, y, r, n=8):
    petals = []
    for i in range(n):
        a = 360 * i / n
        p = affinity.scale(Point(0, 0).buffer(1), r * 0.5, r * 0.2)
        p = affinity.translate(p, r * 0.55, 0)
        petals.append(affinity.translate(affinity.rotate(p, a, origin=(0, 0)), x, y))
    centre = Point(x, y).buffer(r * 0.28)
    pet = unary_union([pp.difference(centre.buffer(10)) for pp in petals])
    # separate neighbouring petals a little
    return pet, centre


# ------------------------------------------------------------------ designs
def e_butterfly(name, font, loc=None):
    W, T = name_poly(font, name, 1550, 1720, loc)
    wings, body, spots = butterfly(W["x1"] - 40, W["top"] - 160, 520, 18)
    st = unary_union([star4(W["x0"] + 40, W["top"] - 40, 60), star4(W["x0"] + 190, W["top"] - 170, 38), star4(W["x1"] + 150, W["bot"] - 40, 46)])
    return [(LIL, unary_union([T.difference(wings.buffer(14)), wings])), (WHT, unary_union([body, spots, st]))]


def e_tulip(name, font, loc=None):
    petals, greens = simple_tulip(CX, 380, 1180)
    W, T = name_poly(font, name, 1400, 1960, loc)
    return [(LIL, unary_union([T, petals])), (WHT, greens.difference(T.buffer(26))), ]


def e_bow(name, font, loc=None):
    W, T = name_poly(font, name, 1550, 1760, loc)
    b = bow(W["x1"] - 60, W["top"] - 40, 1.25, 12)
    hs = unary_union([heart(W["x0"] + 30, W["top"] - 90, 90), heart(W["x0"] + 190, W["top"] - 210, 60), heart(CX, W["bot"] + 170, 70)])
    return [(LIL, T.difference(b.buffer(16))), (WHT, b), (PNK, hs)]


def e_outline(name, font, loc=None):
    W, T = name_poly(font, name, 1650, 1700, loc)
    ring = T.difference(T.buffer(-30))
    hs = unary_union([heart(W["x1"] + 70, W["top"] - 30, 110), heart(W["x0"] - 40, W["bot"] + 40, 80)])
    st = unary_union([star4(W["x1"] - 140, W["top"] - 190, 60), star4(W["x0"] + 160, W["top"] - 120, 44)])
    return [(LIL, ring), (PNK, hs), (WHT, st)]


def e_daisies(name, font, loc=None):
    W, T = name_poly(font, name, 1500, 1600, loc)
    pets, cents = [], []
    y = W["bot"] + 230
    for i, (dx, r) in enumerate([(-560, 120), (-280, 150), (0, 185), (280, 150), (560, 120)]):
        p, c = daisy(CX + dx, y + (0 if i % 2 == 0 else -20), r)
        pets.append(p); cents.append(c)
    lv = unary_union([leaf(CX - 140, y + 60, 150, 160, 60), leaf(CX + 140, y + 60, 150, 20, 60), leaf(CX - 420, y + 50, 120, 165, 50), leaf(CX + 420, y + 50, 120, 15, 50)])
    lv = lv.difference(unary_union(pets).buffer(12))
    return [(LIL, unary_union([T] + cents)), (WHT, unary_union(pets)), (LIL, lv)]


def e_heart(name, font, loc=None):
    W, T = name_poly(font, name, 1250, 1720, loc)
    H = mheart(CX, 1600, 2050)
    ring = H.difference(H.buffer(-36))
    st = unary_union([star4(CX - 620, 820, 56), star4(CX + 640, 860, 44)])
    return [(LIL, unary_union([T, ring])), (WHT, st)]


def e_graduate(name, font, loc=None):
    W, T = name_poly(font, name, 1550, 1580, loc)
    g = spaced(LAT, "THE GRADUATE", 92, CX, W["bot"] + 260, 26, {"wght": 800, "slnt": 0}, "center")
    st = unary_union([star4(g.bounds[0] - 90, W["bot"] + 228, 42), star4(g.bounds[2] + 90, W["bot"] + 228, 42)])
    return [(LIL, T), (WHT, unary_union([g, st]))]


def e_mini(name, font, loc=None):
    """left-chest: ~9 cm wide, so everything chunkier"""
    W, T = name_poly(font, name, 1500, 1700, loc)
    h = heart(W["x1"] + 60, W["top"] - 30, 200)
    return [(LIL, T), (PNK, h)]


R = {"gina": "جينا", "liqaa": "لقاء"}
DESIGNS5 = [
    ("E1", "Butterfly", lambda k: e_butterfly(R[k], FD + "ArefRuqaa-Bold.ttf"), 20),
    ("E2", "Tulip", lambda k: e_tulip(R[k], FD + "ArefRuqaa-Bold.ttf"), 20),
    ("E3", "Bow", lambda k: e_bow(R[k], FD + "Marhey[wght].ttf", {"wght": 700}), 20),
    ("E4", "Outline", lambda k: e_outline(R[k], FD + "Lalezar-Regular.ttf"), 22),
    ("E5", "Daisies", lambda k: e_daisies(R[k], FD + "Kufam[wght].ttf", {"wght": 700}), 20),
    ("E6", "Heart", lambda k: e_heart(R[k], FD + "Rakkas-Regular.ttf"), 20),
    ("E7", "Graduate", lambda k: e_graduate(R[k], FD + "Rakkas-Regular.ttf"), 22),
    ("E8", "Mini left chest", lambda k: e_mini(R[k], FD + "Kufam[wght].ttf", {"wght": 800}), 9),
]


def check(layers, width_cm):
    """thin-part check: open each layer by 0.6 mm and report lost area"""
    allg = unary_union([g for _, g in layers])
    mnx, mny, mxx, mxy = allg.bounds
    pxmm = (mxx - mnx) / (width_cm * 10)
    out = []
    for c, g in layers:
        r = 0.6 * pxmm
        opened = g.buffer(-r).buffer(r)
        loss = 1 - opened.area / max(g.area, 1)
        out.append(f"{c}:{loss*100:.1f}%")
    return pxmm, out


if __name__ == "__main__":
    import json
    out = HERE + "/embroid"; os.makedirs(out, exist_ok=True)
    meta = {}
    for key in R:
        for sid, lab, fn, wcm in DESIGNS5:
            layers = fn(key)
            open(f"{out}/{key}_{sid}.svg", "w").write(svg(layers))
            pxmm, rep = check(layers, wcm)
            print(key, sid, f"px/mm={pxmm:.1f}", rep, flush=True)
            import pickle
            pickle.dump((layers, wcm), open(f"{out}/{key}_{sid}.pkl", "wb"))
