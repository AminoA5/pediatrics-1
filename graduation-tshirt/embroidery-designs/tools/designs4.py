"""Batch 4: designs inspired by the user's 4 references
 1/2  embroidered tulip (satin-stitch hatch fill) with the name across the stem (+ ornate scroll frame)
 3/4  expressive calligraphy with hairline swashes (+ soft brush loop behind, 2-tone)
 5/6  chunky lettering with offset outline shadow + small header rule
 7/8  minimal editorial: calligraphic name with harakat + small latin labels
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import designs as D
from designs import contours, poly_area, sparkle, star5, flower, leaf, FD, CW, CH, CX
from make_design import bez, chain, tapered, geom_to_d, LILAC
from styles import shape2
from fontTools.pens.transformPen import TransformPen
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

LILAC2 = "#8E6BB0"   # deeper lilac for the 2-tone pieces
NAV = "#0C1A3D"


# ------------------------------------------------------------------ text helpers
def text_poly_from(cs):
    outs, holes = [], []
    sign = 1 if sum(poly_area(c) for c in cs) > 0 else -1
    for c in cs:
        p = Polygon(c).buffer(0)
        (outs if poly_area(c) * sign > 0 else holes).append(p)
    g = unary_union(outs)
    return g.difference(unary_union(holes)) if holes else g


def name_poly(font, text, width, cy, loc=None, cx=CX):
    W = contours(font, text, width, cx, 1760, loc)
    W = contours(font, text, width, cx, 1760 + cy - (W["top"] + W["bot"]) / 2, loc)
    return W, text_poly_from([c for c, _ in W["cs"]])


def label(font, text, size, x, y, loc=None, align="left"):
    """latin/arabic small text, baseline at y; returns (geom, width)"""
    w = shape2(font, text, size, loc)
    b = w["bounds"]; s = w["s"]; ww = b[2] - b[0]
    tx = {"left": x - b[0], "center": x - (b[0] + b[2]) / 2, "right": x - b[2]}[align]
    cs = []
    for name, gx, gy in w["items"]:
        pen = D.FlatPen(w["gs"], steps=8)
        w["gs"][name].draw(TransformPen(pen, (s, 0, 0, -s, tx + gx * s, y - gy * s)))
        cs.extend(pen.cs)
    if not cs:
        return Polygon(), ww
    return text_poly_from(cs), ww


def spaced(font, text, size, x, y, track, loc=None, align="left"):
    """letter-spaced caps label"""
    parts, cur = [], 0
    ws = []
    for ch in text:
        if ch == " ":
            ws.append((Polygon(), size * 0.3)); continue
        g, w = label(font, ch, size, 0, 0, loc)
        ws.append((g, w if ch != " " else size * 0.3))
    total = sum(w for _, w in ws) + track * (len(ws) - 1)
    x0 = {"left": x, "center": x - total / 2, "right": x - total}[align]
    for g, w in ws:
        if not g.is_empty:
            mnx = g.bounds[0]
            parts.append(affinity.translate(g, x0 - mnx, y))
        x0 += w + track
    return unary_union(parts)


LAT = FD + "CairoPlay[slnt,wght].ttf"


# ------------------------------------------------------------------ strokes
def curl_pts(P, theta, R, turns, sgn, n=60):
    cx = P[0] + R * math.cos(theta + sgn * math.pi / 2); cy = P[1] + R * math.sin(theta + sgn * math.pi / 2)
    phi0 = math.atan2(P[1] - cy, P[0] - cx)
    pts = []
    for i in range(1, n + 1):
        t = i / n
        phi = phi0 + sgn * t * turns * 2 * math.pi
        r = R * (1 - 0.78 * t)
        pts.append((cx + r * math.cos(phi), cy + r * math.sin(phi)))
    return pts


def end_dir(pts):
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    return math.atan2(y1 - y0, x1 - x0)


def hairline(p0, p1, p2, p3, wmax=10, curl=None, curl_start=None):
    pts = bez(p0, p1, p2, p3, 80)
    if curl:
        R, turns, sgn = curl
        pts = pts + curl_pts(pts[-1], end_dir(pts), R, turns, sgn)
    if curl_start:
        R, turns, sgn = curl_start
        rev = pts[::-1]
        pts = (rev + curl_pts(rev[-1], end_dir(rev), R, turns, sgn))[::-1]
    return tapered(pts, lambda t: 2.5 + wmax * math.sin(math.pi * t) ** 0.8)


def hatch(poly, angle, spacing=20, width=8):
    if poly.is_empty:
        return poly
    c = poly.centroid; R = max(poly.bounds[2] - poly.bounds[0], poly.bounds[3] - poly.bounds[1])
    lines = []
    k = -R
    while k <= R:
        lines.append(LineString([(c.x - R, c.y + k), (c.x + R, c.y + k)]))
        k += spacing
    g = unary_union(lines)
    g = affinity.rotate(g, angle, origin=(c.x, c.y))
    return g.intersection(poly.buffer(-3)).buffer(width / 2, cap_style=1).intersection(poly)


# ------------------------------------------------------------------ tulip
def local_poly(base, tip, w, bend=0.0, asym=1.0, n=40, round_tip=False):
    bx, by = base; tx, ty = tip
    L = math.hypot(tx - bx, ty - by); ux, uy = (tx - bx) / L, (ty - by) / L; px, py = -uy, ux

    def P(u, v): return (bx + ux * u * L + px * v, by + uy * u * L + py * v)
    k1, k2 = (0.62, 0.48) if not round_tip else (0.66, 0.5)
    u2 = 0.86 if not round_tip else 1.04
    left = bez(P(0, 0), P(0.28, -w * k1 + bend), P(u2, -w * k2 + bend), P(1, 0), n)
    right = bez(P(1, 0), P(u2, w * k2 * asym + bend), P(0.28, w * k1 * asym + bend), P(0, 0), n)
    return Polygon(left + right[1:]).buffer(0), math.degrees(math.atan2(uy, ux))


def tulip(cx=1600, base_y=1250, scale=1.0):
    def S(x, y): return (cx + (x - 1600) * scale, base_y + (y - 1250) * scale)
    petals = [  # (base, tip, width) painter's order: back -> front
        (S(1600, 1240), S(1600, 520), 300 * scale),
        (S(1565, 1250), S(1330, 620), 330 * scale),
        (S(1635, 1250), S(1870, 620), 330 * scale),
        (S(1585, 1255), S(1440, 690), 360 * scale),
        (S(1615, 1255), S(1760, 690), 360 * scale),
        (S(1600, 1262), S(1600, 700), 360 * scale),
    ]
    acc = Polygon()
    for b, t, w in petals:
        p, ang = local_poly(b, t, w, round_tip=True)
        fill = unary_union([hatch(p, ang, 15 * scale, 6 * scale), p.difference(p.buffer(-7 * scale))])
        acc = unary_union([acc.difference(p.buffer(12 * scale)), fill])
    stem = tapered(bez(S(1600, 1230), S(1640, 1700), S(1560, 2300), S(1610, 2860), 80), lambda t: (30 - 8 * t) * scale)
    leaves = []
    for b, t, w, bend in [(S(1590, 2700), S(960, 1500), 380 * scale, -110 * scale), (S(1612, 2560), S(2230, 1420), 350 * scale, 100 * scale)]:
        p, ang = local_poly(b, t, w, bend)
        vein = tapered(bez(b, ((b[0] * 2 + t[0]) / 3 + bend * 0.5, (b[1] * 2 + t[1]) / 3), ((b[0] + 2 * t[0]) / 3 + bend * 0.5, (b[1] + 2 * t[1]) / 3), t, 40), lambda u: 10 * scale * (1 - u) + 2)
        lf = unary_union([hatch(p, ang + 38, 16 * scale, 6 * scale), p.difference(p.buffer(-7 * scale))]).difference(vein)
        leaves.append(lf)
    lv = unary_union(leaves)
    return unary_union([acc.difference(stem.buffer(10)), stem.difference(acc.buffer(1)), lv.difference(stem.buffer(10)).difference(acc.buffer(12))])


# ------------------------------------------------------------------ scroll frame
def corner_scroll(s=1.0):
    """top-left corner ornament in local coords (corner at 0,0, growing +x +y)"""
    parts = []
    a = bez((70, 330), (60, 200), (120, 90), (260, 70), 50)
    parts.append(tapered(a + curl_pts(a[-1], end_dir(a), 34, 1.1, 1), lambda t: 4 + 14 * math.sin(math.pi * min(t * 1.3, 1)) ** 0.7))
    b = bez((330, 70), (200, 60), (90, 120), (70, 260), 50)
    parts.append(tapered(b + curl_pts(b[-1], end_dir(b), 34, 1.1, -1), lambda t: 4 + 14 * math.sin(math.pi * min(t * 1.3, 1)) ** 0.7))
    parts.append(leaf(150, 150, 120, -45, 54))
    parts.append(Point(72, 72).buffer(20))
    for x, y, ang in [(250, 125, 20), (125, 250, 70)]:
        parts.append(leaf(x, y, 70, ang, 30))
    g = unary_union(parts)
    return affinity.scale(g, s, s, origin=(0, 0))


def frame(x0, y0, x1, y1):
    outer = box(x0, y0, x1, y1).boundary.buffer(9)
    inner = box(x0 + 48, y0 + 48, x1 - 48, y1 - 48).boundary.buffer(4)
    parts = [outer, inner]
    c = corner_scroll(1.05)
    for sx, sy, ox, oy in [(1, 1, x0 + 48, y0 + 48), (-1, 1, x1 - 48, y0 + 48), (1, -1, x0 + 48, y1 - 48), (-1, -1, x1 - 48, y1 - 48)]:
        parts.append(affinity.translate(affinity.scale(c, sx, sy, origin=(0, 0)), ox, oy))
    # mid ornaments: small leaf pair + dot
    mids = [((x0 + x1) / 2, y0 + 48, 0), ((x0 + x1) / 2, y1 - 48, 180), (x0 + 48, (y0 + y1) / 2, -90), (x1 - 48, (y0 + y1) / 2, 90)]
    for mx, my, rot in mids:
        g = unary_union([leaf(0, 0, 110, -20, 44), leaf(0, 0, 110, 200, 44), Point(0, 0).buffer(24)])
        g = affinity.rotate(g, rot, origin=(0, 0))
        g = affinity.translate(g, mx, my)
        parts.append(g)
    base = unary_union(parts)
    # knock the lines out under the mid ornaments
    gaps = unary_union([Point(mx, my).buffer(70) for mx, my, _ in mids])
    lines = unary_union([outer, inner]).difference(gaps)
    orn = base.difference(unary_union([outer, inner]))
    return unary_union([lines, orn])


def cross_sparkle(x, y, r):
    return sparkle(x, y, r, 0.18)


# ------------------------------------------------------------------ output
def svg(layers):
    """layers: list of (colour, geom)"""
    body = "".join(f'<path fill="{c}" fill-rule="evenodd" d="{geom_to_d(g)}"/>' for c, g in layers if not g.is_empty)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}">{body}</svg>'


# ------------------------------------------------------------------ 1 / 2  tulip
def d_tulip(name, font, loc, framed=True):
    fl = tulip(1600, 1180, 1.12)
    W, T = name_poly(font, name, 1300, 2230, loc)
    parts = [fl.difference(T.buffer(30)), T]
    if framed:
        parts.append(frame(380, 120, 2820, 3080))
        for x, y in [(640, 380), (2560, 380), (640, 2820), (2560, 2820)]:
            parts.append(cross_sparkle(x, y, 40))
    else:
        for x, y, r in [(1150, 700, 46), (2080, 860, 36), (1000, 1150, 28), (2250, 1450, 30)]:
            parts.append(cross_sparkle(x, y, r))
    return svg([(LILAC, unary_union(parts))])


# ------------------------------------------------------------------ 3 / 4  hairline calligraphy
def brush_loop(cx, cy, rx, ry, rot, wmax=170):
    pts = []
    n = 220
    for i in range(n + 1):
        t = i / n
        a = math.radians(190 + 560 * t)
        k = 0.74 + 0.4 * t
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    g = tapered(pts, lambda t: 10 + wmax * (math.sin(math.pi * t) ** 0.6) * (0.82 + 0.18 * math.sin(9 * t)))
    return affinity.rotate(g, rot, origin=(cx, cy))


def d_hairline(name, font, loc, two_tone=True):
    W, T = name_poly(font, name, 1650, 1650, loc)
    x0, x1, top, bot = W["x0"], W["x1"], W["top"], W["bot"]
    hl = []
    hl.append(hairline((x1 - 80, top - 40), (x1 - 500, top - 330), (x0 + 400, top - 120), (x0 - 160, top - 300), 11, curl=(46, 1.2, -1)))
    hl.append(hairline((x0 + 120, bot + 40), (x0 + 500, bot + 300), (x1 - 450, bot + 110), (x1 + 170, bot + 270), 11, curl=(46, 1.2, -1)))
    hl.append(hairline((x1 + 40, top + 180), (x1 + 210, top + 120), (x1 + 240, top + 330), (x1 + 120, top + 420), 8, curl=(26, 1.1, 1)))
    hl.append(hairline((x0 - 40, bot - 160), (x0 - 220, bot - 100), (x0 - 240, bot - 330), (x0 - 120, bot - 420), 8, curl=(26, 1.1, 1)))
    small = []
    for x, y, R, sg in [(x0 + 220, top - 30, 22, 1), (x1 - 300, bot + 40, 22, -1), (CX + 60, top - 200, 18, 1)]:
        pts = bez((x, y), (x + 40, y - 30), (x + 90, y - 10), (x + 120, y - 40), 20)
        small.append(tapered(pts + curl_pts(pts[-1], end_dir(pts), R, 1.2, sg), lambda t: 3 + 7 * math.sin(math.pi * t)))
    fg = unary_union([T] + hl + small)
    layers = []
    if two_tone:
        loop = brush_loop(CX, 1650, 980, 330, -10, 190)
        layers.append((LILAC2, loop.difference(fg.buffer(0))))
    layers.append((LILAC, fg))
    if not two_tone:
        layers[-1] = (LILAC, unary_union([fg, cross_sparkle(x1 + 60, top - 200, 50), cross_sparkle(x0 - 40, bot + 180, 36)]))
    return svg(layers)


# ------------------------------------------------------------------ 5 / 6  offset shadow
def d_shadow(name, font, loc, latin):
    W, T = name_poly(font, name, 1700, 1640, loc)
    S = affinity.translate(T, -30, 30)
    ring = S.difference(S.buffer(-8)).difference(T.buffer(14))
    fill_sh = S.difference(T.buffer(14)).difference(S.buffer(-8)).buffer(0)
    y = 520
    lt = spaced(LAT, latin, 62, 420, y, 14, {"wght": 700, "slnt": 0})
    ar, aw = label(font, name, 90, 2780, y + 8, loc, "right")
    rule = LineString([(lt.bounds[2] + 60, y - 22), (2780 - aw - 60, y - 22)]).buffer(3)
    foot = spaced(LAT, "GRADUATION", 46, CX, 2760, 18, {"wght": 600, "slnt": 0}, "center")
    return svg([(LILAC, unary_union([T, ring, lt, ar, rule, foot]))])


# ------------------------------------------------------------------ 7 / 8  editorial
def d_editorial(name, font, loc, latin):
    W, T = name_poly(font, name, 1500, 1640, loc)
    L = {"wght": 600, "slnt": 0}; Lb = {"wght": 800, "slnt": 0}
    parts = [T]
    cap = spaced(FD + "Amiri-Bold.ttf", latin.upper(), 52, W["x0"] + 120, W["top"] - 70, 10)
    parts.append(cap)
    parts.append(label(LAT, "Graduation", 58, 420, 500, Lb)[0]); parts.append(label(LAT, "Arabic lettering", 50, 420, 575, L)[0])
    # arrow top-right
    ax, ay = 2760, 470
    parts.append(LineString([(ax, ay), (ax - 70, ay + 70)]).buffer(4)); parts.append(LineString([(ax - 70, ay + 70), (ax - 70, ay + 20)]).buffer(4)); parts.append(LineString([(ax - 70, ay + 70), (ax - 20, ay + 70)]).buffer(4))
    parts.append(label(LAT, "Class of", 58, 420, 2700, Lb)[0]); parts.append(label(LAT, "the year", 50, 420, 2775, L)[0])
    parts.append(label(LAT, "Made for", 58, 2780, 2700, Lb, "right")[0]); parts.append(label(LAT, latin, 50, 2780, 2775, L, "right")[0])
    return svg([(LILAC, unary_union(parts))])


R = {"gina": ("جينا", "جِينَا", "Gina"), "liqaa": ("لقاء", "لِقَاء", "Liqaa")}
DESIGNS4 = [
    ("1", lambda k: d_tulip(R[k][0], FD + "ArefRuqaa-Bold.ttf", None, True)),
    ("2", lambda k: d_tulip(R[k][0], FD + "Amiri-BoldItalic.ttf", None, False)),
    ("3", lambda k: d_hairline(R[k][0], FD + "ArefRuqaa-Bold.ttf", None, True)),
    ("4", lambda k: d_hairline(R[k][0], FD + "Amiri-Bold.ttf", None, False)),
    ("5", lambda k: d_shadow(R[k][0], FD + "Rakkas-Regular.ttf", None, R[k][2].upper())),
    ("6", lambda k: d_shadow(R[k][1], FD + "Lalezar-Regular.ttf", None, R[k][2].upper())),
    ("7", lambda k: d_editorial(R[k][1], FD + "Amiri-Bold.ttf", None, R[k][2])),
    ("8", lambda k: d_editorial(R[k][1], FD + "ArefRuqaa-Bold.ttf", None, R[k][2])),
]

if __name__ == "__main__":
    out = HERE + "/girly"
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for key in ("gina", "liqaa"):
        for sid, fn in DESIGNS4:
            if only and sid not in only: continue
            open(f"{out}/{key}_{sid}.svg", "w").write(fn(key)); print(key, sid, flush=True)
