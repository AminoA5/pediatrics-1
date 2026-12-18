"""Batch 6: embroidery-friendly designs inspired by the user's 7 references (IMG_8645-8651)
 N1 lily wreath      (فاطمة with lilies & vines)
 N2 ribbon bows      (هيلينة with bows)
 N3 bilingual        (NOOR overlay)
 N4 ring + year      (وقار)
 N5 flower letters   (فاطمة made of blossoms)
 N6 shell & pearls   (لؤلؤة)
 N7 botanical sprigs (letters growing leaves)
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from designs4 import name_poly, label, spaced, local_poly, svg, FD, CX
from designs2 import bow
from designs import leaf
from designs5 import LIL, WHT, PNK, star4, heart, check
from make_design import bez, tapered
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

SAGE = "#B4C7A9"    # soft sage thread (leaves / stems)
DEEP = "#9A7BB8"    # deeper lilac thread (background word)
NAST = (FD + "NotoNastaliqUrdu[wght].ttf", {"wght": 700})
AMIRI = (FD + "Amiri-Bold.ttf", None)
GULZ = (FD + "Gulzar-Regular.ttf", None)
RUQ = (FD + "ArefRuqaa-Bold.ttf", None)
PLAY = (FD + "PlaypenSansArabic[wght].ttf", {"wght": 500})
PF = FD + "PlayfairDisplay[wght].ttf"
MONT = FD + "Montserrat[wght].ttf"


def polys(g):
    return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


def stem(pts, w0, w1=None):
    w1 = w0 * 0.55 if w1 is None else w1
    return tapered(pts, lambda t: w0 + (w1 - w0) * t)


def ell_pt(cx, cy, rx, ry, th):
    a = math.radians(th); return (cx + rx * math.cos(a), cy + ry * math.sin(a))


# ------------------------------------------------------------------ motifs
def lily(cx, cy, size, rot=0):
    back, front = [], []
    for i in range(6):
        a = math.radians(rot + 60 * i - 90)
        tip = (cx + size * math.cos(a), cy + size * math.sin(a))
        p, _ = local_poly((cx, cy), tip, size * (0.40 if i % 2 == 0 else 0.34), round_tip=False)
        (back if i % 2 == 0 else front).append(p)
    F = unary_union(front)
    B = unary_union(back).difference(F.buffer(16))
    centre = Point(cx, cy).buffer(size * 0.15)
    pet = unary_union([B, F]).difference(centre.buffer(16))
    anth = []
    for k in range(3):
        a = math.radians(rot + 120 * k - 60)
        anth.append(Point(cx + size * 0.42 * math.cos(a), cy + size * 0.42 * math.sin(a)).buffer(size * 0.07))
    pet = pet.difference(unary_union(anth).buffer(14))
    return pet, unary_union([centre] + anth)


def blossom(x, y, r, rot=0, n=5):
    """5 round petals with small navy gaps + centre"""
    pets = []
    for i in range(n):
        a = math.radians(rot + 360 * i / n)
        e = affinity.scale(Point(0, 0).buffer(1), r * 0.5, r * 0.36)
        e = affinity.translate(affinity.rotate(affinity.translate(e, r * 0.5, 0), math.degrees(a), origin=(0, 0)), x, y)
        pets.append(e)
    c = Point(x, y).buffer(r * 0.27)
    allp = [p.buffer(-7) for p in pets]
    return unary_union(allp).difference(c.buffer(12)), c


def berries(x, y, ang, L=170, r=28):
    """little sprig with 3 pearls"""
    a = math.radians(ang)
    ex, ey = x + L * math.cos(a), y + L * math.sin(a)
    st = [stem(bez((x, y), (x + L * 0.4 * math.cos(a), y + L * 0.4 * math.sin(a)), (ex, ey), (ex, ey), 12), 20, 16)]
    pr = [Point(ex, ey).buffer(r)]
    for s in (-1, 1):
        b = a + s * 0.7
        mx, my = x + L * 0.55 * math.cos(a), y + L * 0.55 * math.sin(a)
        qx, qy = mx + L * 0.45 * math.cos(b), my + L * 0.45 * math.sin(b)
        st.append(stem([(mx, my), (qx, qy)], 17, 15)); pr.append(Point(qx, qy).buffer(r * 0.85))
    P = unary_union(pr)
    return unary_union(st).difference(P.buffer(10)), P


def top_points(T, frac=0.3):
    """tops of tall strokes (alef / lam)"""
    mny, mxy = T.bounds[1], T.bounds[3]
    out = []
    for p in polys(T):
        xs, ys = p.exterior.coords.xy
        i = int(np.argmin(ys))
        if ys[i] < mny + frac * (mxy - mny):
            out.append((xs[i], ys[i]))
    return sorted(out)


# ------------------------------------------------------------------ N1 lily wreath
def n1(name):
    W, T = name_poly(*NAST[:1], name, 1180, 1600, NAST[1])
    cx, cy, rx, ry = CX, 1600, 1000, 700
    vines, leaves, pet, cen, pearls = [], [], [], [], []
    for a0, a1 in ((168, 300), (345, 470)):
        pts = [ell_pt(cx, cy, rx + 40 * math.sin(math.radians(3 * t)), ry, t) for t in np.linspace(a0, a1, 90)]
        vines.append(stem(pts, 28, 20))
        for j, t in enumerate(np.arange(a0 + 12, a1 - 6, 16)):
            x, y = ell_pt(cx, cy, rx, ry, t)
            tang = math.degrees(math.atan2(ry * math.cos(math.radians(t)), -rx * math.sin(math.radians(t))))
            side = 1 if j % 2 == 0 else -1
            leaves.append(leaf(x, y, 165, tang + 180 + side * 45, 70))
        for t, ang in ((a0, None), (a1, None)):
            x, y = ell_pt(cx, cy, rx, ry, t)
            tang = math.degrees(math.atan2(ry * math.cos(math.radians(t)), -rx * math.sin(math.radians(t))))
            s, p = berries(x, y, tang + (180 if t == a0 else 0) + (25 if t == a0 else -25))
            vines.append(s); pearls.append(p)
    for t, sz, rt in ((222, 250, 10), (52, 270, -15)):
        x, y = ell_pt(cx, cy, rx, ry, t)
        p, c = lily(x, y, sz, rt); pet.append(p); cen.append(c)
    PET = unary_union(pet); CEN = unary_union(cen); PRL = unary_union(pearls)
    flor = PET.union(CEN).union(PRL).buffer(14)
    green = unary_union(vines + leaves).difference(flor).difference(T.buffer(40))
    return [(LIL, T), (SAGE, green), (WHT, unary_union([PET.difference(T.buffer(30)), PRL])), (PNK, CEN)]


# ------------------------------------------------------------------ N2 ribbon bows
def n2(name):
    W, T = name_poly(*NAST[:1], name, 1600, 1680, NAST[1])
    tops = top_points(T, 0.25)
    x, y = min(tops, key=lambda p: p[1])
    b1 = bow(x + 6, y + 10, 1.35, -10)
    # second, smaller bow at the far end of the name
    if name == "لقاء":
        left = min((p for p in polys(T)), key=lambda p: p.bounds[0])
        b2 = bow(left.bounds[0] - 40, (left.bounds[1] + left.bounds[3]) / 2 + 20, 0.9, 14)
    else:
        rp = max(polys(T), key=lambda p: p.bounds[2]); xs, ys = rp.exterior.coords.xy; i = int(np.argmax(xs))
        b2 = bow(xs[i] + 10, ys[i] - 10, 0.85, 20)
    B = unary_union([b1, b2])
    return [(PNK, T.difference(B.buffer(16))), (WHT, B)]


# ------------------------------------------------------------------ N3 bilingual overlay
def longest_row(T, step=4):
    x0, y0, x1, y1 = T.bounds
    best = (0, None)
    for y in np.arange(y0, y1, step):
        seg = T.intersection(LineString([(x0 - 5, y), (x1 + 5, y)]))
        ls = [g.length for g in getattr(seg, "geoms", [seg]) if not g.is_empty]
        if ls and max(ls) > best[0]: best = (max(ls), y)
    return best[1]


def n3(name, latin):
    ar = {"جينا": "جيـــــنا", "لقاء": "لقــــــاء"}[name]
    W, T = name_poly(*AMIRI[:1], ar, 1900, 1600, AMIRI[1])
    ky = longest_row(T)
    # kashida thickness band -> centre
    L = spaced(MONT, latin, 470, CX, 0, 60, {"wght": 600}, "center")
    lx0, ly0, lx1, ly1 = L.bounds
    k = 1900 / (lx1 - lx0)
    L = affinity.scale(L, k, k, origin=(CX, 0))
    lx0, ly0, lx1, ly1 = L.bounds
    L = affinity.translate(L, 0, ky + 10 - (ly0 + ly1) / 2)
    return [(DEEP, L.difference(T.buffer(24))), (LIL, T)]


# ------------------------------------------------------------------ N4 ring + year
def n4(name):
    W, T = name_poly(*GULZ[:1], name, 1350 if name == "جينا" else 1450, 1600, GULZ[1])
    rcx, rcy, R = CX + 140, 1540, 640
    ring = Point(rcx, rcy).buffer(R).difference(Point(rcx, rcy).buffer(R - 22))
    ring = ring.difference(T.buffer(34))
    yr = label(PF, "2027", 250, 0, 0, {"wght": 700})[0]
    yx0, yy0, yx1, yy1 = yr.bounds
    yr = affinity.translate(yr, W["x0"] - 60 - yx1, 1300 - (yy0 + yy1) / 2)
    cl = label(PF, "Class of", 130, 0, 0, {"wght": 700})[0]
    cx0, cy0, cx1, cy1 = cl.bounds
    cl = affinity.translate(cl, (yr.bounds[0] + yr.bounds[2]) / 2 - (cx0 + cx1) / 2, yr.bounds[1] - 50 - cy1)
    txt = unary_union([yr, cl])
    if txt.intersects(T.buffer(40)):
        txt = affinity.translate(txt, -(txt.bounds[2] - T.buffer(60).bounds[0]) - 10, 0)
    return [(LIL, unary_union([T, ring.difference(txt.buffer(30))])), (PNK, txt)]


# ------------------------------------------------------------------ N5 flower letters
def skeleton_pts(T, step=8):
    from skimage.morphology import skeletonize
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = T.bounds
    W_, H_ = int((x1 - x0) / step) + 4, int((y1 - y0) / step) + 4
    im = Image.new("L", (W_, H_), 0); d = ImageDraw.Draw(im)
    for p in polys(T):
        d.polygon([((x - x0) / step + 2, (y - y0) / step + 2) for x, y in p.exterior.coords], fill=1)
        for r in p.interiors: d.polygon([((x - x0) / step + 2, (y - y0) / step + 2) for x, y in r.coords], fill=0)
    sk = skeletonize(np.asarray(im) > 0)
    ys, xs = np.nonzero(sk)
    return np.c_[(xs - 2) * step + x0, (ys - 2) * step + y0]


def n5(name):
    W, T = name_poly(*PLAY[:1], name, 1450, 1600, {"wght": 800})
    pts = skeleton_pts(T)
    rng = np.random.default_rng(7)
    order = rng.permutation(len(pts))
    chosen = []
    for i in order:
        p = pts[i]
        if all(np.hypot(*(p - q)) > 118 for q in chosen):
            chosen.append(p)
    # dots: components small -> exactly one flower at centroid
    small = [p for p in polys(T) if p.area < 0.02 * T.area]
    for s in small:
        c = np.array(s.centroid.coords[0])
        chosen = [q for q in chosen if np.hypot(*(q - c)) > 120] + [c]
    cols = [LIL, PNK, WHT]
    lay = {LIL: [], PNK: [], WHT: []}; cents = {LIL: [], PNK: [], WHT: []}
    occ = []
    for k, (x, y) in enumerate(chosen):
        r = 74 + 8 * rng.random()
        col = cols[k % 3]
        p, c = blossom(x, y, r, rng.random() * 72)
        p = p.difference(unary_union(occ).buffer(12)) if occ else p
        occ.append(Point(x, y).buffer(r))
        lay[col].append(p)
        cents[{LIL: WHT, PNK: WHT, WHT: PNK}[col]].append(c.difference(p.buffer(0)))
    # little leaves in some gaps
    lv = []
    for k in range(len(chosen)):
        for m in range(k + 1, len(chosen)):
            (x, y), (u, v) = chosen[k], chosen[m]
            d = math.hypot(u - x, v - y)
            if d < 200 and (k + m) % 2 == 0:
                mx, my = (x + u) / 2, (y + v) / 2
                ang = math.degrees(math.atan2(v - y, u - x)) + 90
                lv.append(leaf(mx - 50 * math.cos(math.radians(ang)), my - 50 * math.sin(math.radians(ang)), 100, ang, 46))
    FL = unary_union([unary_union(v) for v in lay.values()] + [unary_union(v) for v in cents.values()])
    leaves = unary_union(lv).difference(FL.buffer(12))
    big = unary_union([p for p in polys(T) if p.area >= 0.02 * T.area]).buffer(6)
    vine = unary_union([Point(x, y).buffer(12) for x, y in pts if big.contains(Point(x, y))]).buffer(2)
    out = [(SAGE, unary_union([leaves, vine]).difference(FL.buffer(12)))]
    for col in (LIL, PNK, WHT):
        out.append((col, unary_union(lay[col] + cents[col])))
    return out


# ------------------------------------------------------------------ N6 shell & pearls
def shell(cx, by, R):
    """scallop opening upwards; hinge at (cx, by)"""
    n = 9
    a0, a1 = 200, 340
    rim = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        rim.append(Point(cx + R * 0.93 * math.cos(a), by + R * 0.93 * math.sin(a)).buffer(R * 0.11))
    fan = Polygon([(cx, by)] + [(cx + R * 0.95 * math.cos(math.radians(a)), by + R * 0.95 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 60)])
    S = unary_union([fan] + rim)
    ribs = unary_union([LineString([(cx, by), (cx + R * 1.3 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), by + R * 1.3 * math.sin(math.radians(a0 + (a1 - a0) * i / n)))]).buffer(8)
                        for i in range(1, n)])
    S = S.difference(ribs).difference(Point(cx, by).buffer(R * 0.16))
    ears = Polygon([(cx - R * 0.32, by + R * 0.02), (cx + R * 0.32, by + R * 0.02), (cx + R * 0.14, by + R * 0.2), (cx - R * 0.14, by + R * 0.2)])
    lower = affinity.scale(Point(0, 0).buffer(1), R * 0.95, R * 0.20)
    lower = affinity.translate(lower, cx, by + R * 0.18).difference(affinity.translate(affinity.scale(Point(0, 0).buffer(1), R * 0.95, R * 0.18), cx, by + R * 0.06).buffer(0))
    return unary_union([S, lower.difference(S.buffer(14))])


def n6(name):
    S = shell(CX, 1900, 1000)
    W, T = name_poly(*NAST[:1], name, 1300, 1600, NAST[1])
    T2 = T.buffer(4)
    pr = unary_union([Point(W["x1"] + 150, W["top"] + 40).buffer(62), Point(W["x1"] + 250, W["top"] - 60).buffer(40), Point(W["x1"] + 290, W["top"] + 70).buffer(26),
                      Point(W["x0"] - 120, W["bot"] + 40).buffer(52), Point(W["x0"] - 210, W["bot"] + 110).buffer(32)])
    sh = S.difference(T2.buffer(28)).difference(pr.buffer(16))
    return [(LIL, sh), (WHT, unary_union([T2, pr]))]


# ------------------------------------------------------------------ N7 botanical sprigs
def sprig(x, y, ang, L, side=1, n=5, bud=True):
    a = math.radians(ang)
    ex, ey = x + L * math.cos(a), y + L * math.sin(a)
    pa = a + side * 0.5
    c1 = (x + L * 0.35 * math.cos(a - side * 0.25), y + L * 0.35 * math.sin(a - side * 0.25))
    c2 = (x + L * 0.75 * math.cos(pa), y + L * 0.75 * math.sin(pa))
    pts = bez((x, y), c1, c2, (ex, ey), 50)
    st = stem(pts, 24, 16)
    lv = []
    for i in range(n):
        t = 0.2 + 0.7 * i / max(1, n - 1)
        j = int(t * 50)
        (px, py), (qx, qy) = pts[j], pts[min(j + 1, 50)]
        d = math.degrees(math.atan2(qy - py, qx - px))
        s = 1 if i % 2 == 0 else -1
        lv.append(leaf(px, py, 150 * (1.1 - 0.4 * t), d + s * 50, 60 * (1.1 - 0.4 * t)))
    buds = []
    if bud:
        e = affinity.rotate(affinity.scale(Point(0, 0).buffer(1), 38, 26), math.degrees(a), origin=(0, 0))
        buds.append(affinity.translate(e, ex + 20 * math.cos(a), ey + 20 * math.sin(a)))
    return st, unary_union(lv), unary_union(buds)


def n7(name):
    W, T = name_poly(*AMIRI[:1], name, 1450, 1680, AMIRI[1])
    tops = top_points(T, 0.3)
    st, lv, bd = [], [], []
    for i, (x, y) in enumerate(tops):
        s, l, b = sprig(x, y + 30, -100 + (25 if i % 2 else -20), 430, side=1 if i % 2 else -1)
        st.append(s); lv.append(l); bd.append(b)
    # leafy swag under the name
    y0 = W["bot"] + 90
    pts = bez((W["x0"] - 60, y0 - 60), (W["x0"] + 300, y0 + 60), (W["x1"] - 300, y0 + 60), (W["x1"] + 60, y0 - 60), 80)
    st.append(stem(pts, 22, 22))
    for i in range(2, 78, 6):
        (px, py), (qx, qy) = pts[i], pts[i + 1]
        d = math.degrees(math.atan2(qy - py, qx - px))
        lv.append(leaf(px, py, 120, d + (45 if (i // 6) % 2 else -45) + 180 * ((i // 6) % 2 == 0) * 0, 50))
    for j in (14, 40, 66):
        bd.append(Point(*pts[j]).buffer(30))
    B = unary_union(bd)
    G = unary_union(st + lv).difference(B.buffer(12)).difference(T.buffer(30))
    return [(LIL, T), (SAGE, G), (PNK, B.difference(T.buffer(30)))]


# ------------------------------------------------------------------ N8 mini left chest
def n8(name):
    W, T = name_poly(*NAST[:1], name, 1500, 1700, NAST[1])
    tops = top_points(T, 0.25)
    x, y = min(tops, key=lambda p: p[1])
    b = bow(x + 6, y + 20, 1.55, -10)
    return [(LIL, T.difference(b.buffer(22))), (WHT, b)]


R = {"gina": "جينا", "liqaa": "لقاء"}
LATIN = {"gina": "GINA", "liqaa": "LIQAA"}
DESIGNS6 = [
    ("N1", "Lily wreath", lambda k: n1(R[k]), 22),
    ("N2", "Ribbon bows", lambda k: n2(R[k]), 20),
    ("N3", "Arabic + English", lambda k: n3(R[k], LATIN[k]), 24),
    ("N4", "Ring + year", lambda k: n4(R[k]), 22),
    ("N5", "Flower letters", lambda k: n5(R[k]), 24),
    ("N6", "Shell & pearls", lambda k: n6(R[k]), 22),
    ("N7", "Botanical", lambda k: n7(R[k]), 22),
    ("N8", "Mini left chest", lambda k: n8(R[k]), 9),
]


def flat(layers, out, S=900):
    from embroider import rast, hex2rgb
    from PIL import Image
    allg = unary_union([g for _, g in layers]); x0, y0, x1, y1 = allg.bounds
    span = max(x1 - x0, y1 - y0) * 1.1; sc = S / span
    ox, oy = (x0 + x1) / 2 - span / 2, (y0 + y1) / 2 - span / 2
    img = np.ones((S, S, 3), np.float32) * hex2rgb("#0C1A3D")
    for c, g in layers:
        m = rast(g, S, sc, ox, oy)[..., None]; img = img * (1 - m) + hex2rgb(c) * m
    Image.fromarray((img * 255).astype(np.uint8)).save(out)


if __name__ == "__main__":
    import pickle
    only = sys.argv[1:]
    out = HERE + "/n6"; os.makedirs(out, exist_ok=True)
    for key in R:
        for sid, lab, fn, wcm in DESIGNS6:
            if only and sid not in only: continue
            layers = [(c, g) for c, g in fn(key) if not g.is_empty]
            open(f"{out}/{key}_{sid}.svg", "w").write(svg(layers))
            pickle.dump((layers, wcm), open(f"{out}/{key}_{sid}.pkl", "wb"))
            flat(layers, f"{out}/flat_{key}_{sid}.png")
            print(key, sid, check(layers, wcm), flush=True)
