"""Render designs5 layers as realistic embroidery (satin stitches following the strokes, tatami fill on
wide areas, raised bevel + shadow) and place them on the hoodie photo."""
import sys, os, pickle, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))


def hex2rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def rast(geom, S, scale, ox, oy, ss=2):
    img = Image.new("L", (S * ss, S * ss), 0)
    polys = [geom] if geom.geom_type == "Polygon" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "Polygon"]
    f = scale * ss
    for p in polys:
        if p.is_empty: continue
        one = Image.new("L", img.size, 0); d = ImageDraw.Draw(one)
        d.polygon([((x - ox) * f, (y - oy) * f) for x, y in p.exterior.coords], fill=255)
        for r in p.interiors:
            d.polygon([((x - ox) * f, (y - oy) * f) for x, y in r.coords], fill=0)
        img = Image.fromarray(np.maximum(np.asarray(img), np.asarray(one)))
    return np.asarray(img.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255


def stitch_layer(mask, rgb, pxmm, rng):
    S = mask.shape[0]
    m = mask > 0.5
    dist = distance_transform_edt(m)
    sm = gaussian_filter(dist, 1.6)
    gy, gx = np.gradient(sm)
    n = np.hypot(gx, gy) + 1e-6
    dx, dy = gx / n, gy / n                       # across the column = satin stitch direction
    wide = np.clip((dist - 4.0 * pxmm) / (1.5 * pxmm), 0, 1)   # wider than ~8 mm -> tatami fill at 40 deg
    a = math.radians(40)
    dx = dx * (1 - wide) + math.cos(a) * wide; dy = dy * (1 - wide) + math.sin(a) * wide
    nn = np.hypot(dx, dy) + 1e-6; dx /= nn; dy /= nn
    noise = gaussian_filter(rng.random((S, S)).astype(np.float32), 0.7)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    L = max(3, int(1.6 * pxmm))
    acc = np.zeros((S, S), np.float32)
    for k in range(-L, L + 1):
        acc += map_coordinates(noise, [yy + k * dy, xx + k * dx], order=1, mode="reflect")
    lic = acc / (2 * L + 1)
    lic = (lic - lic[m].mean()) / (lic[m].std() + 1e-6)
    # tatami rows: brick-like needle-penetration lines across the fill
    rows = 0.5 + 0.5 * np.cos(2 * np.pi * ((xx * -dy + yy * dx) / (0.9 * pxmm)))
    tex = 1 + 0.10 * lic - 0.07 * wide * (rows > 0.93)
    # raised bevel: darker near the edge + light from top-left
    e = np.clip(dist / (0.9 * pxmm), 0, 1)
    bevel = 0.68 + 0.32 * e ** 0.6
    lx, ly = -0.6, -0.8
    hl = np.clip(-(gx / n * lx + gy / n * ly), -1, 1) * (1 - e) * 0.18
    col = rgb[None, None, :] * (tex * bevel)[..., None] + hl[..., None]
    return np.clip(col, 0, 1)


def render(layers, S=1400, pad=0.06, seed=3):
    from shapely.ops import unary_union
    allg = unary_union([g for _, g in layers])
    mnx, mny, mxx, mxy = allg.bounds
    span = max(mxx - mnx, mxy - mny) * (1 + 2 * pad)
    scale = S / span
    ox = (mnx + mxx) / 2 - span / 2; oy = (mny + mxy) / 2 - span / 2
    return layers, S, scale, ox, oy


def embroider(pkl, out_png, S=1400, seed=3):
    layers, wcm = pickle.load(open(pkl, "rb"))
    from shapely.ops import unary_union
    allg = unary_union([g for _, g in layers])
    mnx, mny, mxx, mxy = allg.bounds
    span = max(mxx - mnx, mxy - mny) * 1.12
    scale = S / span
    ox = (mnx + mxx) / 2 - span / 2; oy = (mny + mxy) / 2 - span / 2
    pxmm = (mxx - mnx) * scale / (wcm * 10)
    rng = np.random.default_rng(seed)
    rgb = np.zeros((S, S, 3), np.float32); alpha = np.zeros((S, S), np.float32)
    for col, g in layers:
        mk = rast(g, S, scale, ox, oy)
        c = stitch_layer(mk, hex2rgb(col), pxmm, rng)
        rgb = rgb * (1 - mk[..., None]) + c * mk[..., None]
        alpha = np.maximum(alpha, mk)
    # soft contact shadow under the stitches
    sh = gaussian_filter(np.roll(np.roll(alpha, int(0.25 * pxmm) + 1, 0), int(0.15 * pxmm) + 1, 1), 0.5 * pxmm + 1)
    out = np.dstack([rgb, alpha])
    shadow = np.dstack([np.zeros((S, S, 3), np.float32), sh * 0.55])
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA").save(out_png)
    Image.fromarray((np.clip(shadow, 0, 1) * 255).astype(np.uint8), "RGBA").save(out_png.replace(".png", "_shadow.png"))
    return pxmm


def place(photo, emb_png, out, cx, cy, width_px, keep_strings=True, warp=None, max_h=None):
    """composite the embroidery onto a garment photo; width_px = width of the stitched area in the photo"""
    base = Image.open(photo).convert("RGB")
    h = np.asarray(base).astype(np.float32) / 255
    e = Image.open(emb_png).convert("RGBA"); s = Image.open(emb_png.replace(".png", "_shadow.png")).convert("RGBA")
    bb = e.getchannel("A").point(lambda a: 255 if a > 10 else 0).getbbox()
    k = width_px / (bb[2] - bb[0])
    if max_h: k = min(k, max_h / (bb[3] - bb[1]))
    size = (int(e.width * k), int(e.height * k))
    e = e.resize(size, Image.LANCZOS); s = s.resize(size, Image.LANCZOS)
    ccx = (bb[0] + bb[2]) / 2 * k; ccy = (bb[1] + bb[3]) / 2 * k
    x0, y0 = int(cx - ccx), int(cy - ccy)
    H, W = h.shape[:2]
    lay = Image.new("RGBA", (W, H)); lay.alpha_composite(e, (x0, y0)) if x0 >= 0 and y0 >= 0 else lay.paste(e, (x0, y0), e)
    shl = Image.new("RGBA", (W, H)); shl.paste(s, (x0, y0), s)
    L = np.asarray(lay).astype(np.float32) / 255; Sh = np.asarray(shl).astype(np.float32) / 255
    Lum = h.mean(axis=2)
    shade = np.clip(gaussian_filter(Lum, 3) / np.maximum(gaussian_filter(Lum, 50), 1e-3), 0.8, 1.15)
    out_img = h * (1 - Sh[..., 3:4])
    rgb = np.clip(L[..., :3] * (0.35 + 0.65 * shade[..., None]) * 1.0, 0, 1)
    a = L[..., 3:4]
    if keep_strings:
        strings = gaussian_filter((h.min(axis=2) > 0.62).astype(np.float32), 0.8)[..., None]
        a = a * (1 - strings)
    out_img = out_img * (1 - a) + rgb * a
    Image.fromarray((np.clip(out_img, 0, 1) * 255).astype(np.uint8)).save(out, quality=94)


if __name__ == "__main__":
    print(embroider(sys.argv[1], sys.argv[2]))
