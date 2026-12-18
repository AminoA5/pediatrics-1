"""Third batch (O-V): lettering + real vector ornaments from open icon sets (mostly game-icons.net, CC-BY 3.0)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import designs as D
from designs import contours, text_d, LILAC, FD, CW, CH, CX
CAT = {(s, n): svg for s, _, n, svg in json.load(open(HERE + "/catalog.json"))}
import re

def body(setname, name):
    svg = CAT[(setname, name)]
    vb = re.search(r'viewBox="([^"]+)"', svg).group(1).split()
    inner = svg[svg.index(">") + 1: svg.rindex("</svg>")]
    return inner, float(vb[2]), float(vb[3])

def ic(name, cx, cy, size, rot=0, flip=False, setname="game-icons"):
    inner, w, h = body(setname, name)
    s = size / max(w, h)
    return f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot}) scale({-s if flip else s:.4f},{s:.4f}) translate({-w/2},{-h/2})">{inner}</g>'

def word(name, font, loc, width, cy):
    W = contours(font, name, width, CX, 1760, loc)
    shift = cy - (W["top"] + W["bot"]) / 2
    W = contours(font, name, width, CX, 1760 + shift, loc)
    d = text_d([c for c, _ in W["cs"]])
    return W, f'<path fill-rule="nonzero" d="{d}"/>'

def wrap(parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}">'
            f'<g fill="{LILAC}" color="{LILAC}">' + "".join(parts) + '</g></svg>')

def sparkle_cluster(x, y, s, rot=0): return ic("sparkles", x, y, s, rot)

def s_wings(name, font, loc):
    W, t = word(name, font, loc, 1000, 1700)
    P = [t]
    P.append(ic("fluffy-wing", W["x0"] - 330, W["cy"] if "cy" in W else 1650, 700, 8))
    P.append(ic("fluffy-wing", W["x1"] + 330, 1650, 700, -8, flip=True))
    P.append(ic("heart-wings", CX, W["top"] - 260, 520))
    P.append(ic("sparkles", W["x0"] - 80, W["top"] - 280, 300)); P.append(ic("sparkles", W["x1"] + 80, W["bot"] + 260, 300, 20))
    for x, y, r in [(CX - 400, W["bot"] + 280, 90), (CX, W["bot"] + 330, 120), (CX + 400, W["bot"] + 280, 90)]:
        P.append(ic("round-star", x, y, r))
    return wrap(P)

def s_laurel(name, font, loc):
    W, t = word(name, font, loc, 950, 1720)
    P = [t]
    cx, cy, rx, ry = CX, 1700, 800, 780
    n = 22
    for k in range(n):
        a = math.radians(-90 + 360 * (k + 0.5) / n)
        if abs(math.degrees(a) + 90) < 14 or abs(math.degrees(a) - 270) < 14: continue
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        ang = math.degrees(a)
        P.append(ic("falling-leaf", x, y, 250, ang + 20, False))
        x2, y2 = cx + (rx - 150) * math.cos(a + 0.09), cy + (ry - 150) * math.sin(a + 0.09)
        P.append(ic("falling-leaf", x2, y2, 160, ang - 130, True))
    for a_deg, nm, sz in [(-62, "daisy", 230), (-118, "flower-emblem", 200), (118, "daisy", 220), (62, "flower-emblem", 200), (0, "flower-star", 200), (180, "flower-star", 200)]:
        a = math.radians(a_deg); P.append(ic(nm, cx + rx * math.cos(a), cy + ry * math.sin(a), sz, a_deg))
    P.append(ic("graduate-cap", CX, cy - ry - 90, 560, -4))
    for x, y, r in [(CX - 300, cy + ry + 150, 80), (CX, cy + ry + 190, 120), (CX + 300, cy + ry + 150, 80)]:
        P.append(ic("round-star", x, y, r))
    return wrap(P)

def s_butterflies(name, font, loc):
    W, t = word(name, font, loc, 1250, 1780)
    P = [t]
    for x, y, sz, r, fl in [(2480, 900, 640, 22, False), (880, 960, 400, -28, True), (2260, 2500, 480, -18, False), (760, 2420, 320, 20, True), (1480, 760, 260, 6, False), (2760, 1560, 240, 40, False), (500, 1700, 200, -35, True)]:
        P.append(ic("butterfly-fill", x, y, sz, r, fl, setname="phosphor-fill"))
    P.append(ic("dragonfly", 1500, 2540, 260, 55)); P.append(ic("sparkles", 1800, 760, 360)); P.append(ic("sparkles", 460, 2160, 300, 18))
    return wrap(P)

def s_bouquet(name, font, loc):
    W, t = word(name, font, loc, 1300, 1700)
    P = [t]
    top = W["top"] - 250
    for x, y, nm, sz, r, fl in [(CX - 650, top + 40, "daisy", 300, -12, False), (CX - 360, top - 40, "flower-emblem", 250, 10, False), (CX, top - 90, "rose", 470, 8, False), (CX + 380, top - 30, "lotus", 330, -8, False), (CX + 680, top + 50, "daisy", 280, 15, False)]:
        P.append(ic(nm, x, y, sz, r, fl))
    for x, y, r, fl in [(CX - 180, top + 120, 215, False), (CX + 190, top + 100, 150, True), (CX - 520, top + 130, 90, False), (CX + 540, top + 130, 90, True)]:
        P.append(ic("falling-leaf", x, y, 190, r, fl))
    bot = W["bot"] + 260
    for x, y, nm, sz, r in [(CX - 420, bot, "flower-star", 240, 10), (CX, bot + 20, "flowers", 330, 0), (CX + 420, bot, "flower-star", 240, -10)]:
        P.append(ic(nm, x, y, sz, r))
    P.append(ic("sparkles", W["x1"] + 60, W["top"] - 20, 280)); P.append(ic("sparkles", W["x0"] - 60, W["bot"] + 40, 260, 25))
    return wrap(P)

def s_vanity(name, font, loc):
    W, t = word(name, font, loc, 1250, 1620)
    P = [t, ic("pearl-necklace", CX, W["bot"] + 340, 640), ic("lips", W["x0"] - 80, W["bot"] + 140, 300, -10), ic("lipstick", W["x1"] + 80, W["bot"] + 150, 300, 10)]
    P += [ic("heart-earrings", W["x0"] + 40, W["top"] - 190, 340, -6), ic("heart-earrings", W["x1"] - 40, W["top"] - 190, 340, 6)]
    P += [ic("sparkles", CX, W["top"] - 220, 330)]
    return wrap(P)

def s_magic(name, font, loc):
    W, t = word(name, font, loc, 1250, 1800)
    P = [t, ic("fairy-wand", W["x1"] + 340, W["top"] - 360, 760, -8), ic("rainbow-star", W["x0"] + 40, W["top"] - 260, 520, -10, True)]
    P += [ic("sparkles", 2000, W["top"] - 340, 420), ic("sparkles", 600, W["bot"] + 260, 460, 10), ic("sparkles", 2400, W["bot"] + 300, 380, 25)]
    for x, y, r in [(1300, W["bot"] + 290, 100), (1600, W["bot"] + 330, 150), (1900, W["bot"] + 290, 100)]:
        P.append(ic("round-star", x, y, r))
    return wrap(P)

def s_sweets(name, font, loc):
    W, t = word(name, font, loc, 1200, 1800)
    P = [t, ic("bow-tie-ribbon", W["x1"] - 60, W["top"] - 290, 560, 12)]
    P += [ic("cupcake", W["x1"] + 170, W["bot"] + 200, 380, -8), ic("spiral-lollipop", W["x0"] - 170, W["top"] + 40, 440, -22), ic("cherry", W["x0"] + 250, W["bot"] + 250, 330, 8)]
    for x, y, r, rot in [(CX - 120, W["top"] - 300, 130, -10), (CX + 300, W["top"] - 360, 90, 8), (W["x1"] + 100, W["top"] + 200, 100, 12), (CX + 50, W["bot"] + 300, 110, 0)]:
        P.append(ic("hearts", x, y, r, rot))
    P.append(ic("sparkles", CX - 500, W["top"] - 260, 300))
    return wrap(P)

def s_crown(name, font, loc):
    W, t = word(name, font, loc, 1200, 1800)
    P = [t, ic("queen-crown", CX, W["top"] - 260, 560, -4)]
    P += [ic("cut-diamond", W["x0"] - 40, W["top"] - 120, 280, -12), ic("cut-diamond", W["x1"] + 40, W["top"] - 120, 280, 12)]
    for i, (x, r) in enumerate([(CX - 420, 90), (CX - 210, 120), (CX, 160), (CX + 210, 120), (CX + 420, 90)]):
        P.append(ic("hearts", x, W["bot"] + 260 + (0 if i % 2 == 0 else 0), r))
    P.append(ic("sparkles", W["x0"] - 120, W["bot"] + 80, 300)); P.append(ic("sparkles", W["x1"] + 120, W["bot"] + 70, 300, 20))
    return wrap(P)

DESIGNS3 = [
    ("O", s_wings, "Mirza-Bold.ttf", None), ("P", s_laurel, "ReemKufi[wght].ttf", {"wght": 560}),
    ("Q", s_butterflies, "ArefRuqaa-Bold.ttf", None), ("R", s_bouquet, "Amiri-BoldItalic.ttf", None),
    ("S", s_vanity, "ReemKufi[wght].ttf", {"wght": 560}), ("T", s_magic, "Katibeh-Regular.ttf", None),
    ("U", s_sweets, "Marhey[wght].ttf", {"wght": 700}), ("V", s_crown, "Kufam[wght].ttf", {"wght": 700}),
]
if __name__ == "__main__":
    out = HERE + "/girly"
    for key, name in D.NAMES:
        for sid, fn, font, loc in DESIGNS3:
            open(f"{out}/{key}_{sid}.svg", "w").write(fn(name, FD + font, loc)); print(key, sid)
