"""Graduation T-shirt design: two Arabic names + butterflies + flourishes.
Everything is emitted as plain filled vector paths in ONE colour (print friendly)."""
import math, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

LILAC = "#DCC0E6"
NAVY = "#0C1A3D"
W, H = 3600, 2700

# ---------------------------------------------------------------- text
def shape_word(fontfile, text, size):
    """returns (svg path d relative to origin (0,0)=baseline-right-ish, bounds)"""
    blob = hb.Blob.from_file_path(fontfile)
    face = hb.Face(blob)
    font = hb.Font(face)
    upem = face.upem
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True, "calt": True})
    tt = TTFont(fontfile)
    gs = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    s = size / upem
    x = 0
    items = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        items.append((name, x + pos.x_offset, pos.y_offset))
        x += pos.x_advance
    # bounds in font units
    bp = BoundsPen(gs)
    for name, gx, gy in items:
        gs[name].draw(TransformPen(bp, (1, 0, 0, 1, gx, gy)))
    xmin, ymin, xmax, ymax = bp.bounds
    return dict(items=items, gs=gs, s=s, bounds=(xmin * s, ymin * s, xmax * s, ymax * s))

def word_to_d(w, tx, ty):
    """tx,ty : where the font-unit origin (0,0) lands in the canvas"""
    pen = SVGPathPen(w["gs"], ntos=lambda v: f"{v:.1f}")
    s = w["s"]
    for name, gx, gy in w["items"]:
        w["gs"][name].draw(TransformPen(pen, (s, 0, 0, -s, tx + gx * s, ty - gy * s)))
    return pen.getCommands()

# ---------------------------------------------------------------- geometry helpers
def bez(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts

def chain(*segs):
    out = []
    for s in segs:
        out.extend(s if not out else s[1:])
    return out

def tapered(pts, wfun):
    """variable-width stroke along polyline pts; wfun(t)->full width"""
    n = len(pts)
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        w = wfun(i / (n - 1)) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    poly = Polygon(L + R[::-1])
    return poly.buffer(0)

def heart(cx, cy, size):
    """size = total width. classic parametric heart, centred."""
    pts = []
    for i in range(0, 181):
        t = math.radians(i * 2)
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x, y))
    p = Polygon(pts)
    sc = size / 32.0
    p = affinity.scale(p, sc, sc, origin=(0, 0))
    return affinity.translate(p, cx, cy + size * 0.04)

def sparkle(cx, cy, r, squash=0.22):
    pts = []
    for i in range(8):
        ang = math.radians(i * 45 - 90)
        rr = r if i % 2 == 0 else r * squash
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return Polygon(pts)

def dashes(pts, dash=36, gap=26, width=12):
    # arc-length param
    ls = LineString(pts)
    L = ls.length
    out = []
    d = 0
    while d < L:
        seg = [ls.interpolate(min(d + k * dash / 6, L)) for k in range(7)]
        out.append(LineString([(p.x, p.y) for p in seg]).buffer(width / 2, cap_style=1))
        d += dash + gap
    return unary_union(out)

# ---------------------------------------------------------------- butterfly (right half, then mirrored)
def butterfly():
    # --- upper wing
    A = (7, -10)
    T = (138, -182)
    C = (186, -92)
    B = (14, -2)
    up = chain(bez(A, (28, -110), (84, -196), T),
               bez(T, (200, -176), (222, -128), C),
               bez(C, (160, -38), (78, -22), B))
    upper = Polygon(up).buffer(0)
    # --- lower wing
    P0 = (12, 2)
    lo = chain(bez(P0, (62, -26), (128, -22), (150, 14)),
               bez((150, 14), (182, 72), (150, 132), (98, 126)),
               bez((98, 126), (52, 120), (24, 84), (10, 40)))
    lower = Polygon(lo).buffer(0)

    def style(wing, veins, ring=12, gapw=8, vein=9):
        outer = wing
        core = wing.buffer(-(ring + gapw))
        core = core.difference(unary_union([LineString(v).buffer(vein / 2, cap_style=2) for v in veins]))
        band = outer.difference(wing.buffer(-ring))
        return unary_union([band, core])

    up_veins = [bez((10, -12), (50, -60), (110, -120), (150, -168), 30),
                bez((10, -10), (70, -60), (140, -100), (192, -112), 30),
                bez((12, -6), (80, -35), (140, -50), (176, -52), 30)]
    lo_veins = [bez((14, 2), (70, 10), (120, 40), (150, 78), 30),
                bez((14, 4), (60, 40), (90, 80), (104, 118), 30)]
    wr = unary_union([style(upper, up_veins), style(lower, lo_veins, vein=9)])
    # spots on the lower wing (little teardrop dots)
    wl = affinity.scale(wr, -1, 1, origin=(0, 0))
    # body
    body = affinity.scale(Point(0, 22).buffer(1, resolution=32), 10.5, 62, origin=(0, 22))
    head = Point(0, -50).buffer(11, resolution=24)
    ant_r = bez((3, -56), (10, -100), (30, -128), (60, -136), 30)
    ant_l = [(-x, y) for x, y in ant_r]
    ant = unary_union([LineString(ant_r).buffer(3.4, cap_style=1), LineString(ant_l).buffer(3.4, cap_style=1),
                       Point(60, -136).buffer(6.5), Point(-60, -136).buffer(6.5)])
    return unary_union([wr, wl, body, head, ant])

# ---------------------------------------------------------------- flourish under a word
def flourish(cx, y, span, thick=15):
    parts = []
    for sgn in (-1, 1):
        # main swash
        p = bez((cx + sgn * 52, y + 4),
                (cx + sgn * span * 0.30, y + 74),
                (cx + sgn * span * 0.66, y + 40),
                (cx + sgn * span * 0.88, y - 150), 80)
        parts.append(tapered(p, lambda t: thick * (math.sin(math.pi * min(t * 1.15, 1)) ** 0.6) + 1.2 * (1 - t)))
        # thin inner swash
        q = bez((cx + sgn * 64, y + 22),
                (cx + sgn * span * 0.28, y + 92),
                (cx + sgn * span * 0.50, y + 98),
                (cx + sgn * span * 0.64, y + 40), 60)
        parts.append(tapered(q, lambda t: 9 * (math.sin(math.pi * t) ** 0.7) + 0.8))
    parts.append(heart(cx, y + 6, 92))
    return unary_union(parts)

# ---------------------------------------------------------------- SVG helpers
def geom_to_d(g):
    polys = [g] if isinstance(g, Polygon) else list(g.geoms)
    out = []
    for p in polys:
        if p.is_empty: continue
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            out.append("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in c[:-1]) + "Z")
    return " ".join(out)

def build(fontfile, out_svg, label, size=860):
    wa = shape_word(fontfile, "حينا", size)   # right word
    wb = shape_word(fontfile, "لقاء", size)   # left word
    ba, bb = wa["bounds"], wb["bounds"]
    base_y = 1560
    gap = 300
    wa_w = ba[2] - ba[0]; wb_w = bb[2] - bb[0]
    total = wa_w + gap + wb_w
    left = (W - total) / 2
    # left word (لقاء) occupies [left, left+wb_w], right word (حينا) after the gap
    txb = left - bb[0]
    txa = left + wb_w + gap - ba[0]
    cxb = left + wb_w / 2
    cxa = left + wb_w + gap + wa_w / 2
    desc = max(-ba[1], -bb[1])          # deepest descender (positive)
    desc_a = -ba[1]; desc_b = -bb[1]
    top_a = ba[3]; top_b = bb[3]

    fy = base_y + max(desc_a, desc_b) + 110
    shapes = []
    shapes.append(("text", word_to_d(wa, txa, base_y)))
    shapes.append(("text", word_to_d(wb, txb, base_y)))

    fl_a = flourish(cxa, fy, wa_w * 0.78)
    fl_b = flourish(cxb, fy, wb_w * 0.78)

    # butterflies
    bf = butterfly()
    sc = 1.6
    # right butterfly sits above the right end of "حينا" (up-left of its first letter)
    ax = cxa + wa_w / 2 - 40
    ay = base_y - top_a - 250
    bf_r = affinity.scale(bf, sc, sc, origin=(0, 0))
    bf_r = affinity.rotate(bf_r, 18, origin=(0, 0))
    bf_r = affinity.translate(bf_r, ax, ay)
    # left butterfly above the left end of "لقاء"
    lx = cxb - wb_w / 2 + 40
    ly = base_y - top_b - 250
    bf_l = affinity.scale(bf, sc, sc, origin=(0, 0))
    bf_l = affinity.rotate(bf_l, -18, origin=(0, 0))
    bf_l = affinity.translate(bf_l, lx, ly)

    # dashed flight trails (loop around the outside like the original)
    tr_r = bez((ax + 190, ay + 215), (ax + 400, ay + 280), (ax + 380, base_y - 380), (ax + 150, base_y - 10), 140)
    tr_l = bez((lx - 190, ly + 215), (lx - 400, ly + 280), (lx - 380, base_y - 380), (lx - 150, base_y - 10), 140)
    dash_r = dashes(tr_r)
    dash_l = dashes(tr_l)

    # tiny decorations
    deco = []
    for (x, y, r) in [(ax + 330, ay - 90, 34), (ax - 150, ay - 140, 24), (lx - 330, ly - 90, 34), (lx + 150, ly - 140, 24),
                      ((cxa + cxb) / 2, base_y - 560, 40)]:
        deco.append(sparkle(x, y, r))
    for (x, y, s_) in [(ax + 250, ay + 120, 34), (lx - 250, ly + 120, 34),
                       ((cxa + cxb) / 2 - 70, base_y - 440, 26), ((cxa + cxb) / 2 + 70, base_y - 470, 20)]:
        deco.append(heart(x, y, s_))
    deco = unary_union(deco)

    # mid flourish: a subtle swirl joining the two words at the bottom
    mid_x = (cxa + cxb) / 2
    mid = unary_union([
        tapered(bez((cxb + wb_w * 0.55, fy + 4), (mid_x - 80, fy + 70), (mid_x + 80, fy + 70), (cxa - wa_w * 0.55, fy + 4), 90),
                lambda t: 9 * math.sin(math.pi * t) ** 0.8 + 0.8),
    ])

    groups = unary_union([fl_a, fl_b, bf_r, bf_l, dash_r, dash_l, deco])
    d_all = geom_to_d(groups)

    # bounds of the artwork (for cropping / mock-up)
    allx = [wa_w]
    minx = left - 60; maxx = left + total + 60
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>{label}</title>
<g fill="{LILAC}">
<path id="text-hina" fill-rule="nonzero" d="{shapes[0][1]}"/>
<path id="text-liqaa" fill-rule="nonzero" d="{shapes[1][1]}"/>
<path id="ornaments" fill-rule="evenodd" d="{d_all}"/>
</g>
</svg>'''
    open(out_svg, "w").write(svg)
    return dict(minx=minx, maxx=maxx)

if __name__ == "__main__":
    fontfile, out, label = sys.argv[1:4]
    print(build(fontfile, out, label))
