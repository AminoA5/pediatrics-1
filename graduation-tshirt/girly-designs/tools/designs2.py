"""Second batch: structurally different girly styles (G-N). Everything is shapely geometry, one colour."""
import math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import designs as D
from designs import contours, split_dots, flower, star5, mini_bf, leaf, vine, poly_area, sparkle, heart, bez, tapered, dashes, geom_to_d, LILAC, FD, CW, CH, CX
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity


def text_poly(W, skip=None):
    """full lettering as one shapely geometry (outer contours minus holes, via orientation)"""
    outs, holes = [], []
    sign = 1 if sum(poly_area(c) for c, _ in W["cs"]) > 0 else -1
    for c, _ in W["cs"]:
        p = Polygon(c).buffer(0)
        (outs if poly_area(c) * sign > 0 else holes).append(p)
    return unary_union(outs).difference(unary_union(holes)) if holes else unary_union(outs)


def res(geom): return dict(text="", orn=geom)


def ell(cx, cy, rx, ry, rot=0):
    e = affinity.scale(Point(0, 0).buffer(1, resolution=48), rx, ry)
    return affinity.translate(affinity.rotate(e, rot, origin=(0, 0)), cx, cy)


def ring_pts(geom, step):
    pts = []
    lines = [geom.boundary] if geom.geom_type != "GeometryCollection" else []
    gl = list(geom.boundary.geoms) if hasattr(geom.boundary, "geoms") else [geom.boundary]
    for ls in gl:
        L = ls.length
        n = max(6, int(round(L / step)))
        for i in range(n):
            q = ls.interpolate(L * i / n)
            pts.append((q.x, q.y))
    return pts


def bow(cx, cy, s=1.0, tilt=0):
    loop = ell(-105, -6, 105, 66, -16).difference(ell(-108, -6, 58, 30, -16))
    loopR = affinity.scale(loop, -1, 1, origin=(0, 0))
    knot = ell(0, 0, 40, 46)
    t1 = Polygon([(-18, 30), (-118, 190), (-70, 176), (-48, 215), (-8, 52)]).buffer(2)
    t2 = affinity.scale(t1, -1, 1, origin=(0, 0))
    g = unary_union([loop, loopR, knot, t1, t2])
    g = affinity.scale(g, s, s, origin=(0, 0))
    g = affinity.rotate(g, tilt, origin=(0, 0))
    return affinity.translate(g, cx, cy)


def pearls(pts, r):
    return unary_union([Point(x, y).buffer(r, resolution=10) for x, y in pts])


# ----------------------------------------------------------------- G  coquette bow + pearl strand
def style_G(name, font, loc=None):
    W = contours(font, name, 1450, CX, 1780, loc)
    T = text_poly(W)
    acc = [T, bow(CX, W["top"] - 300, 1.5)]
    # pearl strand under the name (gentle sagging arc)
    pts = [(CX + (t - 0.5) * W["w"] * 1.05, W["bot"] + 130 + 80 * math.sin(math.pi * t)) for t in [i / 20 for i in range(21)]]
    for i, (x, y) in enumerate(pts):
        acc.append(Point(x, y).buffer(17 if i % 2 == 0 else 11))
    for i, (x, y) in enumerate(pts):
        if i % 4 == 2:
            acc.append(heart(x, y + 55, 34))
    acc.append(sparkle(W["x0"] - 10, W["top"] - 40, 30)); acc.append(sparkle(W["x1"] + 10, W["top"] - 60, 30))
    return res(unary_union(acc))


# ----------------------------------------------------------------- H  outline (hollow) letters + floating hearts
def style_H(name, font, loc=None):
    W = contours(font, name, 1600, CX, 1760, loc)
    T = text_poly(W)
    ring = T.difference(T.buffer(-24))
    acc = [ring]
    rnd = [(W["x0"] + 40, W["top"] - 120, 56), (W["x1"] - 60, W["top"] - 190, 38), (W["x1"] + 70, W["bot"] - 60, 34), (W["x0"] - 50, W["bot"] + 90, 42)]
    for x, y, s_ in rnd:
        h = heart(x, y, s_); acc.append(h.difference(h.buffer(-8)))
    for x, y, r in [(W["x0"] + 330, W["top"] - 200, 26), (W["x1"] - 330, W["bot"] + 140, 30)]:
        acc.append(sparkle(x, y, r))
    return res(unary_union(acc))


# ----------------------------------------------------------------- I  pearl-beaded outline
def style_I(name, font, loc=None):
    W = contours(font, name, 1400, CX, 1740, loc)
    T = text_poly(W)
    acc = [pearls(ring_pts(T, 27), 9.5)]
    # tiny bead flowers
    for x, y, r in [(W["x1"] - 40, W["top"] - 150, 46), (W["x0"] + 60, W["bot"] + 110, 40)]:
        acc.append(flower(x, y, r))
    for x, y, r in [(W["x1"] + 60, W["bot"] + 60, 26), (W["x0"] - 20, W["top"] - 100, 28)]:
        acc.append(sparkle(x, y, r))
    return res(unary_union(acc))


# ----------------------------------------------------------------- J  sticker halo (solid letters + cut-line)
def style_J(name, font, loc=None):
    W = contours(font, name, 1400, CX, 1740, loc)
    T = text_poly(W)
    halo = T.buffer(46).difference(T.buffer(30))
    acc = [T, halo]
    for x, y, r in [(W["x1"] - 20, W["top"] - 150, 62), (W["x0"] + 70, W["bot"] + 150, 44)]:
        s5 = star5(x, y, r); acc.append(s5); acc.append(s5.buffer(20).difference(s5.buffer(10)))
    acc.append(sparkle(W["x0"] - 20, W["top"] - 50, 34)); acc.append(sparkle(W["x1"] + 70, W["bot"] + 40, 30))
    return res(unary_union(acc))


# ----------------------------------------------------------------- K  floral wreath around the name
def style_K(name, font, loc=None):
    R = 800
    cy = 1600
    W = contours(font, name, 1150, CX, cy + 150, loc)
    # centre vertically
    shift = cy - (W["top"] + W["bot"]) / 2
    W = contours(font, name, 1150, CX, cy + 150 + shift, loc)
    T = text_poly(W)
    acc = [T]
    n = 26
    random.seed(4)
    ringline = Point(CX, cy).buffer(R, resolution=96).boundary
    acc.append(ringline.buffer(5))
    for i in range(n):
        a = 2 * math.pi * i / n + 0.12
        x, y = CX + R * math.cos(a), cy + R * math.sin(a)
        ang = math.degrees(a)
        side = 1 if i % 2 == 0 else -1
        acc.append(leaf(x, y, 92, ang + 90 + side * 38 - 0, 36))
        acc.append(leaf(x, y, 70, ang - 90 + side * 38, 28))
    for i in range(8):
        a = 2 * math.pi * i / 8 - math.pi / 2
        x, y = CX + R * math.cos(a), cy + R * math.sin(a)
        acc.append(flower(x, y, 70 if i % 2 == 0 else 48))
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8 - math.pi / 2
        x, y = CX + R * math.cos(a), cy + R * math.sin(a)
        acc.append(Point(x, y).buffer(15))
    return res(unary_union(acc))


# ----------------------------------------------------------------- L  soft rainbow + clouds
def style_L(name, font, loc=None):
    W = contours(font, name, 1200, CX, 2050, loc)
    T = text_poly(W)
    acc = [T]
    cy = 1290
    for i, r in enumerate([640, 560, 480, 400, 320]):
        arc = Point(CX, cy).buffer(r, resolution=96).boundary
        half = arc.intersection(Polygon([(0, 0), (3200, 0), (3200, cy), (0, cy)]))
        acc.append(half.buffer(15 if i % 2 == 0 else 9, cap_style=1))

    def cloud(x, y, s):
        c = unary_union([ell(x, y, 95 * s, 48 * s), Point(x - 60 * s, y - 28 * s).buffer(50 * s), Point(x + 25 * s, y - 46 * s).buffer(66 * s), Point(x + 85 * s, y - 14 * s).buffer(44 * s)])
        return c.difference(c.buffer(-10)) if False else c
    acc.append(cloud(CX - 640, cy + 20, 1.0)); acc.append(cloud(CX + 650, cy + 20, 1.0))
    acc.append(heart(CX, cy - 120, 50))
    for x, y, r in [(CX - 420, cy - 700, 36), (CX + 430, cy - 720, 30), (CX + 770, cy - 480, 24), (CX - 760, cy - 440, 26)]:
        acc.append(sparkle(x, y, r))
    return res(unary_union(acc))


# ----------------------------------------------------------------- M  scalloped lace frame
def style_M(name, font, loc=None):
    a, b = 1030, 700
    cy = 1600
    W = contours(font, name, 1100, CX, cy + 150, loc)
    shift = cy - (W["top"] + W["bot"]) / 2
    W = contours(font, name, 1100, CX, cy + 150 + shift, loc)
    T = text_poly(W)
    acc = [T]
    n = 46
    circles = []
    cs = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = CX + a * math.cos(t), cy + b * math.sin(t)
        cs.append((x, y)); circles.append(Point(x, y).buffer(52, resolution=24))
    S = unary_union(circles)
    acc.append(S.boundary.buffer(7))
    for (x, y) in cs:
        acc.append(Point(x, y).buffer(11))
    inner = ell(CX, cy, a - 110, b - 110).boundary.buffer(5)
    acc.append(inner)
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        acc.append(Point(CX + (a - 110) * math.cos(t), cy + (b - 110) * math.sin(t)).buffer(8))
    # top & bottom small flowers breaking the inner line
    for x, y in [(CX, cy - (b - 110)), (CX, cy + (b - 110))]:
        acc.append(Point(x, y).buffer(52)); 
    top = unary_union(acc)
    for x, y in [(CX, cy - (b - 110)), (CX, cy + (b - 110))]:
        top = top.difference(Point(x, y).buffer(52)).union(flower(x, y, 50))
    return res(top)


# ----------------------------------------------------------------- N  polka-dot halftone fill
def style_N(name, font, loc=None):
    W = contours(font, name, 1450, CX, 1760, loc)
    T = text_poly(W)
    inner = T.buffer(-24)
    acc = [T.boundary.buffer(7)]
    step = 36
    dots = []
    y = W["top"] - 10
    row = 0
    while y < W["bot"] + 10:
        x = W["x0"] - 10 + (step / 2 if row % 2 else 0)
        while x < W["x1"] + 10:
            if inner.contains(Point(x, y)):
                t = (y - W["top"]) / max(W["h"], 1)
                r = 5 + 9.5 * t
                dots.append(Point(x, y).buffer(r, resolution=8))
            x += step
        y += step * 0.866; row += 1
    acc += dots
    for x, y, r in [(W["x1"] - 20, W["top"] - 150, 52), (W["x0"] + 60, W["bot"] + 120, 40)]:
        acc.append(star5(x, y, r))
    acc.append(sparkle(W["x0"] - 20, W["top"] - 60, 30)); acc.append(sparkle(W["x1"] + 50, W["bot"] + 70, 30))
    return res(unary_union(acc))


DESIGNS2 = [
    ("G", "Coquette bow + pearls", style_G, "ArefRuqaa-Regular.ttf", None),
    ("H", "Outline letters", style_H, "Lalezar-Regular.ttf", None),
    ("I", "Pearl-beaded outline", style_I, "Kufam[wght].ttf", {"wght": 800}),
    ("J", "Sticker halo", style_J, "Marhey[wght].ttf", {"wght": 700}),
    ("K", "Floral wreath", style_K, "ReemKufi[wght].ttf", {"wght": 560}),
    ("L", "Rainbow + clouds", style_L, "ElMessiri[wght].ttf", {"wght": 700}),
    ("M", "Lace frame", style_M, "Amiri-Bold.ttf", None),
    ("N", "Polka-dot fill", style_N, "Lalezar-Regular.ttf", None),
]

if __name__ == "__main__":
    out = HERE + "/girly"; os.makedirs(out, exist_ok=True)
    for key, name in D.NAMES:
        for sid, label, fn, font, loc in DESIGNS2:
            r = fn(name, FD + font, loc)
            open(f"{out}/{key}_{sid}.svg", "w").write(D.svg_of(r)); print(key, sid, "ok")
