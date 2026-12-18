"""Five style options per name, one name per design. One colour, all vector."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_design as md
from make_design import (bez, chain, tapered, heart, sparkle, dashes, flourish, geom_to_d, word_to_d, LILAC)
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
FD = HERE + "/fonts/"
CW = CH = 3200
CX = 1600


def shape2(fontfile, text, size, loc=None):
    blob = hb.Blob.from_file_path(fontfile)
    face = hb.Face(blob)
    font = hb.Font(face)
    if loc:
        font.set_variations(loc)
    upem = face.upem
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True, "calt": True})
    tt = TTFont(fontfile)
    gs = tt.getGlyphSet(location=loc) if loc else tt.getGlyphSet()
    order = tt.getGlyphOrder()
    s = size / upem
    x = 0; items = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        items.append((order[info.codepoint], x + pos.x_offset, pos.y_offset)); x += pos.x_advance
    bp = BoundsPen(gs)
    for n, gx, gy in items:
        gs[n].draw(TransformPen(bp, (1, 0, 0, 1, gx, gy)))
    xmin, ymin, xmax, ymax = bp.bounds
    return dict(items=items, gs=gs, s=s, bounds=(xmin * s, ymin * s, xmax * s, ymax * s))


def place(fontfile, text, target_w, cx, base, loc=None):
    w = shape2(fontfile, text, 1000, loc)
    b = w["bounds"]; k = target_w / (b[2] - b[0])
    w = shape2(fontfile, text, 1000 * k, loc); b = w["bounds"]
    tx = cx - (b[0] + b[2]) / 2
    d = word_to_d(w, tx, base)
    ww = b[2] - b[0]
    return dict(d=d, x0=cx - ww / 2, x1=cx + ww / 2, top=base - b[3], bot=base - b[1], w=ww, h=b[3] - b[1], cx=cx, base=base)


_BF = None
def put_bf(x, y, scale, rot):
    global _BF
    if _BF is None:
        _BF = md.butterfly()
    g = affinity.scale(_BF, scale, scale, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)


def almond(L, Wd, rib=True):
    up = [(L * u / 30, -Wd / 2 * math.sin(math.pi * u / 30) ** 0.85) for u in range(31)]
    lo = [(L * u / 30, Wd / 2 * math.sin(math.pi * u / 30) ** 0.85) for u in range(30, -1, -1)]
    leaf = Polygon(up + lo).buffer(0)
    if rib:
        leaf = leaf.difference(LineString([(L * 0.18, 0), (L * 0.82, 0)]).buffer(2.6, cap_style=1))
    return leaf


def laurel(cx, cy, rx, ry, leaf_len=118, n=13):
    parts = []
    for sgn in (-1, 1):
        pts = []
        for i in range(61):
            phi = math.radians(10 + (152 - 10) * i / 60)
            pts.append((cx + sgn * rx * math.sin(phi), cy + ry * math.cos(phi)))
        parts.append(tapered(pts, lambda t: 11 * (1 - 0.65 * t) + 3))
        for k in range(n):
            t = (k + 0.5) / n
            phi = math.radians(14 + (146 - 14) * t)
            px = cx + sgn * rx * math.sin(phi); py = cy + ry * math.cos(phi)
            tx = sgn * rx * math.cos(phi); ty = -ry * math.sin(phi)
            ang = math.degrees(math.atan2(ty, tx))
            sz = 1.0 - 0.38 * t
            for side in (-1, 1):
                lf = almond(leaf_len * sz, 46 * sz)
                lf = affinity.rotate(lf, ang + side * 40, origin=(0, 0))
                parts.append(affinity.translate(lf, px, py))
        # terminal leaf at the tip
        phi = math.radians(152)
        px = cx + sgn * rx * math.sin(phi); py = cy + ry * math.cos(phi)
        tx = sgn * rx * math.cos(phi); ty = -ry * math.sin(phi)
        ang = math.degrees(math.atan2(ty, tx))
        lf = almond(leaf_len * 0.62, 30)
        parts.append(affinity.translate(affinity.rotate(lf, ang, origin=(0, 0)), px, py))
    return unary_union(parts)


def spiral(center, R, turns=2.1, ccw=True, n=160):
    pts = []
    for i in range(n + 1):
        t = i / n
        th = 2 * math.pi * turns * t
        r = R * (1 - 0.86 * t)
        sgn = 1 if ccw else -1
        pts.append((center[0] + r * math.cos(th) * 1, center[1] - r * math.sin(th) * sgn * (1 if ccw else 1)))
    return pts


# ------------------------------------------------------------------ styles
def s1_butterflies(name, font, loc=None):
    w = place(font, name, 1450, CX, 1750, loc)
    ax, ay = w["x1"] - 40, w["top"] - 260
    lx, ly = w["x0"] + 130, w["top"] - 190
    parts = [put_bf(ax, ay, 1.55, 18), put_bf(lx, ly, 1.0, -22)]
    parts.append(dashes(bez((ax + 190, ay + 215), (ax + 430, ay + 280), (ax + 400, w["base"] - 380), (ax + 150, w["base"] - 10), 140)))
    parts.append(dashes(bez((lx - 130, ly + 130), (lx - 360, ly + 200), (lx - 340, w["base"] - 300), (lx - 120, w["base"] - 10), 120)))
    parts.append(flourish(CX, w["bot"] + 125, w["w"] * 0.78))
    for (x, y, r) in [(ax + 340, ay - 90, 36), (lx - 260, ly - 80, 30), (CX - 60, w["top"] - 90, 34)]:
        parts.append(sparkle(x, y, r))
    for (x, y, s_) in [(ax + 260, ay + 120, 36), (lx - 150, ly + 120, 28), (CX + 90, w["top"] - 40, 24)]:
        parts.append(heart(x, y, s_))
    return dict(text=[w["d"]], orn=unary_union(parts), echo=[])


def s2_laurel(name, font, loc=None):
    w = place(font, name, 960, CX, 1760, loc)
    cy = (w["top"] + w["bot"]) / 2
    rx = w["w"] / 2 + 250
    ry = w["h"] / 2 + 235
    wr = laurel(CX, cy, rx, ry)
    big = put_bf(CX + rx * 0.84, cy - ry * 0.80, 1.2, 24)
    small = put_bf(CX - rx * 1.30, cy - ry * 0.95, 0.7, -24)
    wr = wr.difference(big.buffer(22)).difference(small.buffer(22))
    parts = [wr, big, small, heart(CX, cy + ry + 30, 100), sparkle(CX, cy - ry - 70, 52),
             sparkle(CX - rx * 0.55, cy - ry - 20, 30), sparkle(CX + rx * 0.45, cy - ry - 10, 26)]
    parts.append(dashes(bez((CX - rx * 1.30 + 70, cy - ry * 0.95 + 90), (CX - rx * 1.45, cy - ry * 0.3), (CX - rx * 1.45, cy + ry * 0.2), (CX - rx * 1.20, cy + ry * 0.55), 80), width=10))
    return dict(text=[w["d"]], orn=unary_union(parts), echo=[])


def s3_minimal(name, font, loc=None):
    w = place(font, name, 1250, CX, 1720, loc)
    y = w["bot"] + 105
    parts = []
    gap = 90
    parts.append(LineString([(w["x0"] - 40, y), (CX - gap, y)]).buffer(5.5, cap_style=1))
    parts.append(LineString([(CX + gap, y), (w["x1"] + 40, y)]).buffer(5.5, cap_style=1))
    parts.append(heart(CX, y, 84))
    for xx in (w["x0"] - 70, w["x1"] + 70):
        parts.append(Point(xx, y).buffer(11))
    bx, by = w["x1"] - 10, w["top"] - 215
    parts.append(put_bf(bx, by, 1.05, 22))
    parts.append(dashes(bez((bx - 110, by + 95), (bx - 330, by + 150), (bx - 200, by + 250), (bx - 430, by + 290), 110), width=10))
    for (x, yy, r) in [(bx + 220, by - 60, 34), (bx - 230, by - 40, 22), (w["x0"] + 60, w["top"] - 60, 28)]:
        parts.append(sparkle(x, yy, r))
    return dict(text=[w["d"]], orn=unary_union(parts), echo=[])


def s4_swash(name, font, loc=None):
    w = place(font, name, 1250, CX, 1750, loc)
    base = w["base"]
    P0 = (w["x0"] - 230, base + 10)
    P3 = (w["x1"] + 190, w["bot"] - 10)
    main = bez(P0, (w["x0"] + 60, w["bot"] + 300), (w["x1"] - 140, w["bot"] + 300), P3, 90)
    # lift into a curl heading up
    lift = bez(P3, (P3[0] + 70, P3[1] - 130), (P3[0] + 60, P3[1] - 210), (P3[0] - 10, P3[1] - 235), 40)
    R = 62
    ctr = (lift[-1][0] - R, lift[-1][1] + 2)
    sp = []
    for i in range(181):
        t = i / 180
        th = 2 * math.pi * 1.95 * t + 0.0
        r = R * (1 - 0.84 * t)
        sp.append((ctr[0] + r * math.cos(th), ctr[1] - r * math.sin(th) - 0))
    curve = chain(main, lift)
    parts = [tapered(curve, lambda t: 26 * math.sin(math.pi * min(t * 1.0, 1)) ** 0.55 + 3),
             tapered(sp, lambda t: 9 * (1 - t) + 3)]
    mid = main[len(main) // 2]
    parts.append(heart(CX, mid[1] - 52, 84))
    # butterfly cluster rising from upper-left
    cl = [(w["x0"] + 30, w["top"] - 150, 1.4, -18), (w["x0"] + 410, w["top"] - 340, 0.9, 10), (w["x0"] + 700, w["top"] - 440, 0.55, 26)]
    for (x, y, s_, r_) in cl:
        parts.append(put_bf(x, y, s_, r_))
    parts.append(dashes(bez((w["x0"] + 120, w["top"] - 20), (w["x0"] + 200, w["top"] - 230), (w["x0"] + 300, w["top"] - 120), (w["x0"] + 330, w["top"] - 290), 80), width=10, dash=30, gap=22))
    parts.append(dashes(bez((w["x0"] + 470, w["top"] - 260), (w["x0"] + 560, w["top"] - 420), (w["x0"] + 620, w["top"] - 300), (w["x0"] + 660, w["top"] - 400), 60), width=9, dash=26, gap=20))
    for (x, y, r) in [(w["x1"] - 60, w["top"] - 120, 44), (w["x1"] - 330, w["top"] - 210, 28), (w["x0"] - 100, w["top"] + 40, 26)]:
        parts.append(sparkle(x, y, r))
    for (x, y, s_) in [(w["x1"] - 140, w["top"] - 40, 40), (w["x1"] - 260, w["top"] - 100, 24)]:
        parts.append(heart(x, y, s_))
    return dict(text=[w["d"]], orn=unary_union(parts), echo=[])


def s5_playful(name, font, loc=None):
    w = place(font, name, 1500, CX, 1750, loc)
    parts = [put_bf(w["x0"] + 70, w["top"] - 150, 1.35, -16), put_bf(w["x1"] - 40, w["bot"] + 150, 1.0, 20)]
    # wavy underline
    wy = w["bot"] + 120
    pts = [(w["x0"] + 80 + i * (w["w"] - 520) / 120, wy + 20 * math.sin(i / 120 * 2 * math.pi * 3)) for i in range(121)]
    parts.append(LineString(pts).buffer(8, cap_style=1))
    for (x, y, s_) in [(w["x1"] - 30, w["top"] - 120, 62), (w["x1"] - 210, w["top"] - 230, 38), (w["x0"] - 60, w["bot"] + 40, 44),
                       (w["x0"] + 300, w["top"] - 250, 26), (w["x1"] + 70, w["top"] + 130, 30)]:
        parts.append(heart(x, y, s_))
    for (x, y, r) in [(w["x0"] + 520, w["top"] - 150, 40), (w["x1"] - 480, w["bot"] + 210, 34), (w["x0"] - 40, w["top"] + 90, 30)]:
        parts.append(sparkle(x, y, r))
    return dict(text=[w["d"]], orn=unary_union(parts), echo=[])


STYLES = [
    ("1-butterflies", s1_butterflies, "Amiri-BoldItalic.ttf", None),
    ("2-laurel", s2_laurel, "ArefRuqaa-Bold.ttf", None),
    ("3-minimal", s3_minimal, "ReemKufi[wght].ttf", {"wght": 520}),
    ("4-swash", s4_swash, "Gulzar-Regular.ttf", None),
    ("5-playful", s5_playful, "Marhey[wght].ttf", {"wght": 700}),
]
NAMES = [("hina", "حينا"), ("liqaa", "لقاء")]


def svg_of(res):
    echo = "".join(f'<path d="{d}" fill="none" stroke="{LILAC}" stroke-width="9" stroke-linejoin="round" transform="translate(26,26)"/>' for d in res["echo"])
    txt = "".join(f'<path d="{d}" fill-rule="nonzero"/>' for d in res["text"])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}">'
            f'{echo}<g fill="{LILAC}">{txt}<path fill-rule="evenodd" d="{geom_to_d(res["orn"])}"/></g></svg>')


if __name__ == "__main__":
    os.makedirs(HERE + "/opts", exist_ok=True)
    for key, name in NAMES:
        for sid, fn, font, loc in STYLES:
            res = fn(name, FD + font, loc)
            open(f"{HERE}/opts/{key}_{sid}.svg", "w").write(svg_of(res))
            print(key, sid, "ok")
