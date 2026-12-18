"""Girly, simple, one-colour name designs where the LETTERING ITSELF is decorated:
the dots of the letters are swapped for hearts / flowers / stars / tiny butterflies, plus a few light accents."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_design as md
from make_design import bez, chain, tapered, heart, sparkle, dashes, geom_to_d, LILAC
from styles import shape2, put_bf, FD, CW, CH, CX
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity
_sparkle = sparkle; _heart = heart
sparkle = lambda x, y, r, *a: _sparkle(x, y, r * 1.55, *a)
heart = lambda x, y, s: _heart(x, y, s * 1.25)


class FlatPen(BasePen):
    """collects flattened contours (list of point lists)"""
    def __init__(self, gs, steps=14):
        super().__init__(gs); self.cs = []; self.cur = None; self.steps = steps
    def _moveTo(self, p): self.cur = [p]
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps; a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
            self.cur.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            self.cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    def _closePath(self):
        if self.cur and len(self.cur) > 2: self.cs.append(self.cur)
        self.cur = None
    _endPath = _closePath


def contours(fontfile, text, target_w, cx, base, loc=None):
    """returns contours in canvas coords + bounds info"""
    w = shape2(fontfile, text, 1000, loc)
    b = w["bounds"]; k = target_w / (b[2] - b[0])
    w = shape2(fontfile, text, 1000 * k, loc); b = w["bounds"]
    tx = cx - (b[0] + b[2]) / 2; s = w["s"]
    cs = []
    for gi, (name, gx, gy) in enumerate(w["items"]):
        pen = FlatPen(w["gs"])
        w["gs"][name].draw(TransformPen(pen, (s, 0, 0, -s, tx + gx * s, base - gy * s)))
        cs.extend((c, (gi, name)) for c in pen.cs)
    ww = b[2] - b[0]
    em = 1000 * k
    return dict(cs=cs, em=em, x0=cx - ww / 2, x1=cx + ww / 2, top=base - b[3], bot=base - b[1], w=ww, h=b[3] - b[1], cx=cx, base=base)


def poly_area(c):
    return 0.5 * sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c)))


EXPECT = {"جينا": 4, "لقاء": 2}


def split_dots(W, text=None):
    items = W["cs"]
    polys = [Polygon(c).buffer(0) for c, _ in items]
    skip_gi = 0 if (text or "").endswith("ء") else None      # hamza = visually first glyph; keep it as lettering
    cand = []
    for i, ((c, (gi, nm)), p) in enumerate(zip(items, polys)):
        if gi == skip_gi:
            continue
        if not any(j != i and p.buffer(4).intersects(polys[j]) for j in range(len(items))):
            cand.append(i)
    exp = EXPECT.get(text, 4)
    blobs = []      # (cx, cy, area, bw)
    for i in cand:
        mnx, mny, mxx, mxy = polys[i].bounds
        blobs.append(dict(i=i, cx=(mnx + mxx) / 2, cy=(mny + mxy) / 2, a=polys[i].area, bw=mxx - mnx, bh=mxy - mny))
    # drop blobs that are clearly letter bodies (much bigger than the smallest)
    if blobs:
        amin = min(b["a"] for b in blobs)
        blobs = [b for b in blobs if b["a"] <= 9 * amin]
    dots = []
    for b in blobs:
        dots.append(dict(i=b["i"], cx=b["cx"], cy=b["cy"], a=b["a"], bw=b["bw"], bh=b["bh"], parent=True))
    # split fused double-dots until we have the expected count
    while len(dots) < exp and dots:
        fusable = [d for d in dots if max(d["bw"] / max(d["bh"], 1), d["bh"] / max(d["bw"], 1)) > 1.0 and not d.get("done")]
        if not fusable:
            break
        big = max(fusable, key=lambda d: d["a"])
        dots.remove(big)
        d_a = big["a"] / 2
        horiz = big["bw"] >= big["bh"]
        off = (big["bw"] if horiz else big["bh"]) * 0.25
        for sgn in (-1, 1):
            dots.append(dict(i=big["i"], cx=big["cx"] + (sgn * off if horiz else 0), cy=big["cy"] + (0 if horiz else sgn * off), a=d_a, bw=big["bw"] / 2, bh=big["bh"] / 2, done=True))
    used = {d["i"] for d in dots}
    keep = [c for i, (c, _) in enumerate(items) if i not in used]
    out = []
    for d in dots:
        dd = min(math.sqrt(d["a"]), 0.046 * W["w"])
        out.append(dict(cx=d["cx"], cy=d["cy"], d=dd))
    return out, keep


def text_d(keep):
    return " ".join("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in c) + "Z" for c in keep)


# ----------------------------------------------------------- little shapes
def flower(cx, cy, r, petals=5, rot=-90):
    ps = []
    for i in range(petals):
        a = math.radians(rot + 360 * i / petals)
        ps.append(Point(cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)).buffer(r * 0.44, resolution=16))
    f = unary_union(ps)
    return f.difference(Point(cx, cy).buffer(r * 0.17, resolution=16))


def star5(cx, cy, r, rot=-90):
    pts = []
    for i in range(10):
        a = math.radians(rot + 36 * i)
        rr = r if i % 2 == 0 else r * 0.46
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Polygon(pts).buffer(r * 0.07, join_style=1).buffer(-r * 0.04, join_style=1)


def mini_bf(cx, cy, width, rot=0):
    g = put_bf(0, 0, width / 440.0, rot)
    mnx, mny, mxx, mxy = g.bounds
    return affinity.translate(g, cx - (mnx + mxx) / 2, cy - (mny + mxy) / 2)


def leaf(x, y, L, ang, wd=None):
    wd = wd or L * 0.42
    up = [(L * u / 24, -wd / 2 * math.sin(math.pi * u / 24) ** 0.9) for u in range(25)]
    lo = [(L * u / 24, wd / 2 * math.sin(math.pi * u / 24) ** 0.9) for u in range(24, -1, -1)]
    g = Polygon(up + lo).buffer(0)
    return affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), x, y)


def swash(W, y_off=110, span=None, curl=True, thick=18):
    """soft underline swash with curled ends, runs under the name"""
    span = span or W["w"] * 0.92
    y = W["bot"] + y_off; cx = W["cx"]
    parts = []
    for sgn in (-1, 1):
        p = bez((cx + sgn * 40, y + 2), (cx + sgn * span * 0.25, y + 54), (cx + sgn * span * 0.5, y + 10), (cx + sgn * span * 0.5 + sgn * 40, y - 70), 60)
        parts.append(tapered(p, lambda t: thick * (math.sin(math.pi * min(t * 1.1, 1)) ** 0.5) + 2 * (1 - t)))
        if curl:
            end = p[-1]
            R = 30
            ctr = (end[0] - sgn * R * 0.1, end[1] - R * 0.9)
            sp = []
            for i in range(90):
                t = i / 89; th = math.radians(90 + sgn * (-1) * 0) + sgn * 2 * math.pi * 1.5 * t
                r = R * (1 - 0.8 * t)
                sp.append((ctr[0] + r * math.cos(th + (math.pi / 2 if sgn < 0 else math.pi / 2)), ctr[1] + r * math.sin(th + (math.pi / 2 if sgn < 0 else math.pi / 2))))
            parts.append(tapered(sp, lambda t: 9 * (1 - t) + 2.5))
    return unary_union(parts)


def vine(x0, y0, x1, y1, bend, leaves=7, seed=1, amp=0.07):
    """thin curved stem with small leaves on alternating sides"""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    c1 = (x0 + dx * 0.3 + nx * bend, y0 + dy * 0.3 + ny * bend)
    c2 = (x0 + dx * 0.7 + nx * bend, y0 + dy * 0.7 + ny * bend)
    pts = bez((x0, y0), c1, c2, (x1, y1), 80)
    parts = [tapered(pts, lambda t: 8 * (1 - 0.5 * t) + 3)]
    ls = LineString(pts)
    for i in range(leaves):
        t = (i + 0.7) / (leaves + 0.2)
        p = ls.interpolate(t, normalized=True); q = ls.interpolate(min(t + 0.02, 1), normalized=True)
        ang = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        side = 1 if i % 2 == 0 else -1
        sz = L * 0.075 * (1.15 - 0.5 * t)
        parts.append(leaf(p.x, p.y, sz, ang + side * 52))
    return unary_union(parts)


# ----------------------------------------------------------- the designs
def assemble(W, dots, keep, dot_fn, accents):
    deco = [dot_fn(d) for d in dots]
    return dict(text=text_d(keep), orn=unary_union(deco + accents))


def d_hearts(d): return heart(d["cx"], d["cy"], d["d"] * 1.55)
def d_flowers(d): return flower(d["cx"], d["cy"], d["d"] * 1.25)
def d_stars(d): return star5(d["cx"], d["cy"], d["d"] * 1.05)
def d_bflies(d): return mini_bf(d["cx"], d["cy"], d["d"] * 2.9, rot=(-1) ** int(d["cx"]) * 12)


def style_hearts(name, font, loc=None):
    W = contours(font, name, 1500, CX, 1760, loc)
    dots, keep = split_dots(W, name)
    acc = [swash(W, 120), heart(CX, W["bot"] + 125, 80)]
    for (x, y, r) in [(W["x1"] + 30, W["top"] - 60, 46), (W["x0"] - 20, W["top"] + 40, 30), (W["x1"] - 230, W["top"] - 190, 26)]:
        acc.append(sparkle(x, y, r))
    acc.append(heart(W["x0"] + 120, W["top"] - 120, 50))
    return assemble(W, dots, keep, d_hearts, acc)


def style_butterfly(name, font, loc=None):
    W = contours(font, name, 1450, CX, 1780, loc)
    dots, keep = split_dots(W, name)
    bx, by = W["x1"] - 80, W["top"] - 250
    acc = [put_bf(bx, by, 1.25, 20), put_bf(W["x0"] + 160, W["top"] - 140, 0.62, -22)]
    acc.append(dashes(bez((bx - 80, by + 150), (bx - 260, by + 250), (bx - 120, by + 360), (bx - 330, by + 450), 90), width=9, dash=26, gap=22))
    acc.append(dashes(bez((W["x0"] + 100, W["top"] - 85), (W["x0"] - 40, W["top"] - 10), (W["x0"] + 20, W["top"] + 90), (W["x0"] - 80, W["top"] + 170), 60), width=8, dash=22, gap=20))
    for (x, y, r) in [(bx + 220, by - 80, 40), (W["x0"] + 420, W["top"] - 230, 28), (bx - 230, by - 40, 22)]:
        acc.append(sparkle(x, y, r))
    return assemble(W, dots, keep, d_bflies, acc)


def style_flowers(name, font, loc=None):
    W = contours(font, name, 1480, CX, 1760, loc)
    dots, keep = split_dots(W, name)
    y = W["bot"] + 150
    acc = [vine(W["x0"] - 20, y, W["cx"] - 70, y + 6, 40, leaves=5), vine(W["x1"] + 20, y, W["cx"] + 70, y + 6, -40, leaves=5)]
    acc.append(flower(CX, y + 4, 62))
    for (x, yy, r) in [(W["x0"] - 55, y - 8, 24), (W["x1"] + 55, y - 8, 24)]:
        acc.append(flower(x, yy, r, rot=-70))
    acc.append(flower(W["x1"] - 40, W["top"] - 140, 54)); acc.append(flower(W["x1"] - 200, W["top"] - 215, 30)); acc.append(flower(W["x0"] + 80, W["top"] - 95, 36))
    acc.append(leaf(W["x1"] - 100, W["top"] - 120, 90, -150)); acc.append(leaf(W["x0"] + 20, W["top"] - 70, 70, -30))
    return assemble(W, dots, keep, d_flowers, acc)


def style_stars(name, font, loc=None):
    W = contours(font, name, 1480, CX, 1760, loc)
    dots, keep = split_dots(W, name)
    acc = []
    # arc of sparkles over the name
    for i, (t, r, kind) in enumerate([(0.08, 30, 's'), (0.22, 44, 'st'), (0.38, 26, 's'), (0.5, 60, 'st'), (0.64, 28, 's'), (0.8, 42, 'st'), (0.93, 26, 's')]):
        x = W["x0"] + W["w"] * t
        y = W["top"] - 120 - 120 * math.sin(math.pi * t)
        acc.append(star5(x, y, r) if kind == 'st' else sparkle(x, y, r * 0.95))
    y = W["bot"] + 115
    acc.append(LineString([(W["x0"] + 20, y), (CX - 85, y)]).buffer(5, cap_style=1))
    acc.append(LineString([(CX + 85, y), (W["x1"] - 20, y)]).buffer(5, cap_style=1))
    acc.append(star5(CX, y, 52))
    for xx in (W["x0"] - 10, W["x1"] + 10): acc.append(Point(xx, y).buffer(10))
    return assemble(W, dots, keep, d_stars, acc)


def style_ribbon(name, font, loc=None):
    W = contours(font, name, 1500, CX, 1760, loc)
    dots, keep = split_dots(W, name)
    acc = [swash(W, 130, span=W["w"] * 1.05, thick=16)]
    acc.append(mini_bf(W["x1"] + 10, W["top"] - 130, 210, 18))
    acc.append(dashes(bez((W["x1"] - 70, W["top"] - 70), (W["x1"] - 200, W["top"] - 10), (W["x1"] - 140, W["top"] + 90), (W["x1"] - 260, W["top"] + 150), 60), width=8, dash=22, gap=20))
    for (x, y, r) in [(W["x0"] + 40, W["top"] - 90, 34), (W["x1"] + 150, W["top"] - 250, 26), (W["x0"] + 330, W["top"] - 190, 22)]:
        acc.append(sparkle(x, y, r))
    for (x, y, s_) in [(W["x1"] + 110, W["bot"] + 40, 56), (W["x0"] - 60, W["bot"] + 90, 36)]:
        acc.append(heart(x, y, s_))
    return assemble(W, dots, keep, d_hearts, acc)


def style_minimal(name, font, loc=None):
    W = contours(font, name, 1400, CX, 1760, loc)
    dots, keep = split_dots(W, name)
    acc = [mini_bf(W["x1"] - 40, W["top"] - 150, 250, 16)]
    acc.append(sparkle(W["x1"] + 150, W["top"] - 260, 40)); acc.append(sparkle(W["x1"] - 210, W["top"] - 290, 22)); acc.append(sparkle(W["x0"] + 60, W["top"] - 60, 26))
    y = W["bot"] + 110
    acc.append(LineString([(W["x0"], y), (CX - 80, y)]).buffer(5, cap_style=1)); acc.append(LineString([(CX + 80, y), (W["x1"], y)]).buffer(5, cap_style=1))
    acc.append(heart(CX, y, 70))
    return assemble(W, dots, keep, d_hearts, acc)


# (id, label, fn, fontfile, loc)
DESIGNS = [
    ("A", "Aref Ruqaa + hearts", style_hearts, "ArefRuqaa-Bold.ttf", None),
    ("B", "Amiri Italic + butterflies", style_butterfly, "Amiri-BoldItalic.ttf", None),
    ("C", "Kufam + flowers", style_flowers, "Kufam[wght].ttf", {"wght": 700}),
    ("D", "Katibeh + stars", style_stars, "Katibeh-Regular.ttf", None),
    ("E", "Gulzar + swash", style_ribbon, "Gulzar-Regular.ttf", None),
    ("F", "Reem Kufi + minimal", style_minimal, "ReemKufi[wght].ttf", {"wght": 560}),
]
NAMES = [("gina", "جينا"), ("liqaa", "لقاء")]


def svg_of(res):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}">'
            f'<g fill="{LILAC}"><path fill-rule="nonzero" d="{res["text"]}"/><path fill-rule="evenodd" d="{geom_to_d(res["orn"])}"/></g></svg>')


if __name__ == "__main__":
    out = HERE + "/girly"; os.makedirs(out, exist_ok=True)
    for key, name in NAMES:
        for sid, label, fn, font, loc in DESIGNS:
            res = fn(name, FD + font, loc)
            open(f"{out}/{key}_{sid}.svg", "w").write(svg_of(res)); print(key, sid, "ok")
