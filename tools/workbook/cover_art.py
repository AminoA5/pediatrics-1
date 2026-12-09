"""Cover illustrations for each lecture PDF: detailed, shaded vector art (no external images)."""
import math

INK = "#1c1b3a"
FONT = 'font-family="Plus Jakarta Sans,Arial,sans-serif"'
SERIF = 'font-family="Fraunces,Georgia,serif"'

DEFS = """
<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#0b0a24" flood-opacity=".45"/></filter>
<filter id="shs" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#0b0a24" flood-opacity=".35"/></filter>
<filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>
<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#8fa6ff" stop-opacity=".45"/><stop offset="1" stop-color="#8fa6ff" stop-opacity="0"/></radialGradient>
<radialGradient id="colon" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#ffc2a8"/><stop offset=".55" stop-color="#ef8a6a"/><stop offset="1" stop-color="#b9503f"/></radialGradient>
<linearGradient id="foil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff4cf"/><stop offset=".35" stop-color="#ffd25a"/><stop offset=".7" stop-color="#f0b429"/><stop offset="1" stop-color="#c98a12"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".18" stop-color="#fff" stop-opacity=".12"/><stop offset=".8" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#fff" stop-opacity=".45"/></linearGradient>
<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9d8ff" stop-opacity=".95"/><stop offset="1" stop-color="#3f86e8" stop-opacity=".95"/></linearGradient>
<linearGradient id="paper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eef0f8"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#d9dde8"/><stop offset=".45" stop-color="#ffffff"/><stop offset="1" stop-color="#b8bdcc"/></linearGradient>
<linearGradient id="skin" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd9c0"/><stop offset="1" stop-color="#e9a982"/></linearGradient>
<linearGradient id="shirt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff9a6b"/><stop offset="1" stop-color="#e0602e"/></linearGradient>
<linearGradient id="jeans" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5d7be8"/><stop offset="1" stop-color="#2d4fb0"/></linearGradient>
<linearGradient id="hair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3a26"/><stop offset="1" stop-color="#2e1d14"/></linearGradient>
<radialGradient id="thy" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#e98a7a"/><stop offset=".6" stop-color="#c2493f"/><stop offset="1" stop-color="#7e2420"/></radialGradient>
<linearGradient id="trach" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfd6ee"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="#b7c0de"/></linearGradient>
<radialGradient id="lens" cx="45%" cy="40%" r="60%"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e8ecff"/></radialGradient>
"""


def _svg(body):
    return f'<svg class="art" viewBox="0 0 600 480" xmlns="http://www.w3.org/2000/svg"><defs>{DEFS}</defs>{body}</svg>'


def _drop(x, y, s=1.0, op=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})" opacity="{op}" filter="url(#shs)">'
            '<path d="M0 -28 C11 -11 19 0 19 11 A19 19 0 0 1 -19 11 C-19 0 -11 -11 0 -28Z" fill="url(#water)"/>'
            '<path d="M-9 2 C-9 -6 -5 -12 -2 -16" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none" opacity=".8"/>'
            '<circle cx="-8" cy="12" r="3" fill="#fff" opacity=".7"/></g>')


def _along(pts, step):
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(L // step))
        for i in range(n):
            t = i / n
            out.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    out.append(pts[-1])
    return out


def gastro():
    s = '<ellipse cx="230" cy="250" rx="230" ry="210" fill="url(#glow)"/>'
    route = [(110, 395), (104, 300), (106, 200), (122, 128), (175, 100), (260, 96), (330, 104), (370, 140),
             (372, 230), (366, 320), (340, 380), (290, 400), (250, 402)]
    pts = _along(route, 19)
    s += '<g filter="url(#sh)">'
    s += f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)}" fill="none" stroke="#a9443a" stroke-width="64" stroke-linejoin="round" stroke-linecap="round"/>'
    for i, (x, y) in enumerate(pts):
        r = 30 + (4 if i % 2 else 0)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="url(#colon)" stroke="#9c3d33" stroke-width="1.2" stroke-opacity=".55"/>'
    s += '</g>'
    s += f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)}" fill="none" stroke="#ffd7c6" stroke-width="5" stroke-opacity=".55" stroke-linecap="round" stroke-linejoin="round"/>'
    s += '<path d="M100 400 C92 430 112 440 122 424" fill="none" stroke="#c4594a" stroke-width="12" stroke-linecap="round"/>'
    coil = ("M170 165 C215 135 255 190 295 162 C330 140 335 205 292 214 C248 224 212 192 178 218 "
            "C146 242 162 282 205 268 C246 255 270 292 308 276 C338 263 340 318 300 326 C262 334 232 316 202 336 "
            "C180 350 196 372 230 366")
    s += f'<path d="{coil}" fill="none" stroke="#8e3a33" stroke-width="34" stroke-linecap="round" stroke-linejoin="round" filter="url(#shs)"/>'
    s += f'<path d="{coil}" fill="none" stroke="#e98673" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<path d="{coil}" fill="none" stroke="#f7b2a0" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" transform="translate(-2 -3)"/>'
    s += f'<path d="{coil}" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" transform="translate(-4 -7)"/>'
    # ORS sachet
    s += '<g transform="rotate(-9 480 170)" filter="url(#sh)">'
    zig = "".join(f"L{405 + i*10} {62 + (6 if i % 2 else 0)} " for i in range(16))
    s += f'<path d="M400 70 {zig} L560 70 L556 270 Q556 284 542 284 L414 284 Q400 284 400 270 Z" fill="url(#foil)"/>'
    s += '<rect x="414" y="104" width="132" height="150" rx="10" fill="#fff" opacity=".94"/>'
    s += '<rect x="414" y="104" width="132" height="34" rx="10" fill="#2d4fe0"/><rect x="414" y="122" width="132" height="16" fill="#2d4fe0"/>'
    s += f'<text x="480" y="127" text-anchor="middle" {FONT} font-weight="700" font-size="12" fill="#fff" letter-spacing="1.5">WHO · UNICEF</text>'
    s += f'<text x="480" y="182" text-anchor="middle" {SERIF} font-weight="700" font-size="44" fill="{INK}">ORS</text>'
    s += f'<text x="480" y="204" text-anchor="middle" {FONT} font-weight="600" font-size="10.5" fill="{INK}">Oral Rehydration Salts</text>'
    s += f'<text x="480" y="222" text-anchor="middle" {FONT} font-weight="700" font-size="9" fill="#e0602e" letter-spacing="1">LOW OSMOLARITY · 245</text>'
    s += f'<text x="480" y="242" text-anchor="middle" {FONT} font-size="8.5" fill="#5d5a78">Dissolve in 1 litre of clean water</text>'
    s += '<path d="M404 80 L436 80 L404 260 Z" fill="#fff" opacity=".18"/>'
    s += '</g>'
    # glass of water
    gx, gy, gw, gh = 418, 292, 124, 156
    s += f'<ellipse cx="{gx+gw/2}" cy="{gy+gh+4}" rx="62" ry="9" fill="#0b0a24" opacity=".45" filter="url(#soft)"/>'
    body = f"M{gx} {gy} L{gx+gw} {gy} L{gx+gw-14} {gy+gh} Q{gx+gw/2} {gy+gh+8} {gx+14} {gy+gh} Z"
    s += f'<path d="{body}" fill="#dfeaff" fill-opacity=".18" stroke="#fff" stroke-opacity=".7" stroke-width="2.5"/>'
    wy = gy + 48
    s += f'<path d="M{gx+5} {wy} L{gx+gw-5} {wy} L{gx+gw-15} {gy+gh-3} Q{gx+gw/2} {gy+gh+4} {gx+15} {gy+gh-3} Z" fill="url(#water)"/>'
    s += f'<ellipse cx="{gx+gw/2}" cy="{wy}" rx="{gw/2-5}" ry="7" fill="#d8eeff" opacity=".9"/>'
    s += f'<path d="{body}" fill="url(#glass)"/>'
    s += f'<path d="M{gx+12} {gy+14} L{gx+22} {gy+gh-16}" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".55"/>'
    s += f'<ellipse cx="{gx+gw/2}" cy="{gy}" rx="{gw/2}" ry="8" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="2.5"/>'
    for (bx, by, br) in ((gx+40, gy+120, 3), (gx+70, gy+96, 2.4), (gx+88, gy+130, 2), (gx+55, gy+80, 1.8)):
        s += f'<circle cx="{bx}" cy="{by}" r="{br}" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.4"/>'
    s += f'<path d="M{gx+92} {gy-46} L{gx+74} {gy+gh-20}" stroke="#c94a24" stroke-width="10" stroke-linecap="round"/>'
    s += f'<path d="M{gx+92} {gy-46} L{gx+74} {gy+gh-20}" stroke="#ff8a5b" stroke-width="6" stroke-linecap="round"/>'
    s += f'<path d="M{gx+90} {gy-40} L{gx+86} {gy}" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".7"/>'
    s += _drop(62, 436, 1.05) + _drop(400, 440, 0.7, .9) + _drop(580, 300, 0.8, .9) + _drop(40, 300, 0.6, .8)
    return _svg(s)


def _child(cx, feet, H):
    k = H / 300.0
    def T(x, y): return f"{cx + x*k:.1f} {feet - (300 - y)*k:.1f}"
    def Y(y): return feet - (300 - y) * k
    s = '<g filter="url(#shs)">'
    s += f'<ellipse cx="{cx-16*k:.1f}" cy="{feet-6*k:.1f}" rx="{20*k:.1f}" ry="{8*k:.1f}" fill="#2a2a3a"/><ellipse cx="{cx+16*k:.1f}" cy="{feet-6*k:.1f}" rx="{20*k:.1f}" ry="{8*k:.1f}" fill="#2a2a3a"/>'
    s += f'<path d="M{T(-34,168)} L{T(-30,292)} L{T(-4,292)} L{T(-2,190)} L{T(2,190)} L{T(4,292)} L{T(30,292)} L{T(34,168)} Z" fill="url(#jeans)"/>'
    s += f'<path d="M{T(0,192)} L{T(0,290)}" stroke="#23409a" stroke-width="{2*k:.1f}"/>'
    s += f'<path d="M{T(-38,92)} Q{T(-56,140)} {T(-50,196)}" stroke="#eab08c" stroke-width="{15*k:.1f}" stroke-linecap="round" fill="none"/>'
    s += f'<path d="M{T(38,92)} Q{T(56,140)} {T(50,196)}" stroke="#e3a37d" stroke-width="{15*k:.1f}" stroke-linecap="round" fill="none"/>'
    s += f'<path d="M{T(-24,80)} Q{T(-44,84)} {T(-52,118)} L{T(-40,124)} L{T(-36,110)} L{T(-36,176)} L{T(36,176)} L{T(36,110)} L{T(40,124)} L{T(52,118)} Q{T(44,84)} {T(24,80)} Q{T(0,92)} {T(-24,80)} Z" fill="url(#shirt)"/>'
    s += f'<path d="M{T(-14,82)} Q{T(0,94)} {T(14,82)}" stroke="#c44d1f" stroke-width="{3*k:.1f}" fill="none"/>'
    s += f'<rect x="{cx-8*k:.1f}" y="{Y(70):.1f}" width="{16*k:.1f}" height="{14*k:.1f}" fill="#e9a982"/>'
    s += f'<ellipse cx="{cx-27*k:.1f}" cy="{Y(46):.1f}" rx="{5*k:.1f}" ry="{8*k:.1f}" fill="#e9a982"/><ellipse cx="{cx+27*k:.1f}" cy="{Y(46):.1f}" rx="{5*k:.1f}" ry="{8*k:.1f}" fill="#e9a982"/>'
    s += f'<ellipse cx="{cx:.1f}" cy="{Y(42):.1f}" rx="{27*k:.1f}" ry="{32*k:.1f}" fill="url(#skin)"/>'
    s += f'<path d="M{T(-29,40)} Q{T(-30,6)} {T(0,8)} Q{T(30,6)} {T(29,40)} Q{T(22,22)} {T(4,24)} Q{T(-14,18)} {T(-29,40)} Z" fill="url(#hair)"/>'
    s += f'<circle cx="{cx-10*k:.1f}" cy="{Y(44):.1f}" r="{3*k:.1f}" fill="#2e1d14"/><circle cx="{cx+10*k:.1f}" cy="{Y(44):.1f}" r="{3*k:.1f}" fill="#2e1d14"/>'
    s += f'<path d="M{T(-8,60)} Q{T(0,66)} {T(8,60)}" stroke="#a8553a" stroke-width="{2.4*k:.1f}" fill="none" stroke-linecap="round"/>'
    s += f'<ellipse cx="{cx-15*k:.1f}" cy="{Y(55):.1f}" rx="{5*k:.1f}" ry="{3*k:.1f}" fill="#ff9a8a" opacity=".45"/><ellipse cx="{cx+15*k:.1f}" cy="{Y(55):.1f}" rx="{5*k:.1f}" ry="{3*k:.1f}" fill="#ff9a8a" opacity=".45"/>'
    s += '</g>'
    return s


def stature():
    s = '<ellipse cx="300" cy="250" rx="300" ry="220" fill="url(#glow)"/>'
    # growth chart sheet
    s += '<g transform="rotate(-4 175 165)" filter="url(#sh)">'
    x0, y0, w, h = 22, 34, 318, 250
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="url(#paper)"/>'
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="30" rx="6" fill="#2d4fe0"/><rect x="{x0}" y="{y0+20}" width="{w}" height="10" fill="#2d4fe0"/>'
    s += f'<text x="{x0+14}" y="{y0+20}" {FONT} font-weight="700" font-size="11.5" fill="#fff" letter-spacing="1.2">STATURE-FOR-AGE · PERCENTILES</text>'
    gx0, gx1, gy0, gy1 = x0 + 34, x0 + w - 40, y0 + 44, y0 + h - 30
    for i in range(0, 11):
        yy = gy0 + (gy1 - gy0) * i / 10
        s += f'<line x1="{gx0}" y1="{yy:.1f}" x2="{gx1}" y2="{yy:.1f}" stroke="#c9d2ee" stroke-width="{1.2 if i % 5 == 0 else .6}"/>'
    for i in range(0, 15):
        xx = gx0 + (gx1 - gx0) * i / 14
        s += f'<line x1="{xx:.1f}" y1="{gy0}" x2="{xx:.1f}" y2="{gy1}" stroke="#c9d2ee" stroke-width="{1.2 if i % 2 == 0 else .6}"/>'
    for i, v in enumerate(range(80, 181, 20)):
        yy = gy1 - (gy1 - gy0) * i / 5
        s += f'<text x="{gx0-6}" y="{yy+3:.1f}" text-anchor="end" {FONT} font-size="8" fill="#5d5a78">{v}</text>'
    for i, a in enumerate(range(2, 21, 2)):
        xx = gx0 + (gx1 - gx0) * i / 9
        s += f'<text x="{xx:.1f}" y="{gy1+12}" text-anchor="middle" {FONT} font-size="8" fill="#5d5a78">{a}</text>'
    curves = [("97", 0.94, "#7d93e8"), ("90", 0.86, "#9aaaf0"), ("75", 0.78, "#9aaaf0"), ("50", 0.70, "#2d4fe0"),
              ("25", 0.62, "#9aaaf0"), ("10", 0.55, "#9aaaf0"), ("3", 0.48, "#7d93e8")]
    for lab, top, col in curves:
        yE = gy1 - (gy1 - gy0) * top
        yS = gy1 - (gy1 - gy0) * (0.04 + top * 0.12)
        d = f"M{gx0} {yS:.1f} C{gx0+90} {yS-(yS-yE)*0.55:.1f} {gx0+170} {yE+8:.1f} {gx1} {yE:.1f}"
        s += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{2.6 if lab == "50" else 1.6}"/>'
        s += f'<text x="{gx1+4}" y="{yE+3:.1f}" {FONT} font-weight="700" font-size="8" fill="{col}">{lab}</text>'
    pts = [(0.10, 0.10), (0.25, 0.20), (0.42, 0.27), (0.58, 0.32), (0.74, 0.36)]
    pl = " ".join(f"{gx0+(gx1-gx0)*a:.1f},{gy1-(gy1-gy0)*b:.1f}" for a, b in pts)
    s += f'<polyline points="{pl}" fill="none" stroke="#e0602e" stroke-width="2.2" stroke-dasharray="4 3"/>'
    for a, b in pts:
        s += f'<circle cx="{gx0+(gx1-gx0)*a:.1f}" cy="{gy1-(gy1-gy0)*b:.1f}" r="4.6" fill="#ff7a3d" stroke="#fff" stroke-width="1.6"/>'
    s += '</g>'
    # stadiometer
    bx, top, floor = 398, 30, 452
    s += f'<rect x="{bx}" y="{top}" width="40" height="{floor-top}" rx="4" fill="url(#wood)" filter="url(#sh)"/>'
    for i in range(0, 41):
        yy = floor - 10 - i * 10
        if yy < top + 8:
            break
        ln = 16 if i % 5 == 0 else 8
        s += f'<line x1="{bx+40-ln}" y1="{yy}" x2="{bx+40}" y2="{yy}" stroke="#3a3a55" stroke-width="{1.6 if i % 5 == 0 else 1}"/>'
        if i % 10 == 0 and i:
            s += f'<text x="{bx+4}" y="{yy+3}" {FONT} font-weight="700" font-size="8.5" fill="#3a3a55">{60 + i}</text>'
    s += f'<rect x="{bx-30}" y="{floor}" width="210" height="12" rx="4" fill="#c5cada" filter="url(#shs)"/>'
    H = 290
    s += _child(500, floor, H)
    hy = floor - H + 6
    s += f'<rect x="{bx+36}" y="{hy-7}" width="104" height="9" rx="3" fill="#e6e9f2" stroke="#9aa1b8" stroke-width="1" filter="url(#shs)"/>'
    s += f'<rect x="{bx+28}" y="{hy-14}" width="18" height="22" rx="3" fill="#dfe3ee" stroke="#9aa1b8" stroke-width="1"/>'
    # thyroid under a magnifier
    cx, cy, R = 186, 380, 82
    s += f'<line x1="{cx+R*0.72:.0f}" y1="{cy+R*0.72:.0f}" x2="{cx+R*1.12:.0f}" y2="{cy+R*1.12:.0f}" stroke="#2a2a3a" stroke-width="16" stroke-linecap="round"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#lens)" stroke="#d8dbe8" stroke-width="9" filter="url(#sh)"/>'
    s += f'<clipPath id="lc"><circle cx="{cx}" cy="{cy}" r="{R-5}"/></clipPath><g clip-path="url(#lc)">'
    s += f'<rect x="{cx-17}" y="{cy-R}" width="34" height="{2*R}" fill="url(#trach)"/>'
    for i in range(10):
        yy = cy - R + 22 + i * 15
        s += f'<path d="M{cx-17} {yy} Q{cx} {yy+5} {cx+17} {yy}" stroke="#aab4d6" stroke-width="5" fill="none"/>'
    s += f'<path d="M{cx-30} {cy-R+2} L{cx+30} {cy-R+2} L{cx+20} {cy-38} Q{cx} {cy-26} {cx-20} {cy-38} Z" fill="#e2e6f4" stroke="#aab4d6" stroke-width="2"/>'
    s += f'<path d="M{cx-60} {cy-70} C{cx-58} {cy-40} {cx-52} {cy-20} {cx-44} {cy-6}" stroke="#d2402f" stroke-width="4" fill="none"/>'
    s += f'<path d="M{cx+60} {cy-70} C{cx+58} {cy-40} {cx+52} {cy-20} {cx+44} {cy-6}" stroke="#d2402f" stroke-width="4" fill="none"/>'
    lobe = "M0 -6 C-6 -40 -40 -62 -60 -40 C-78 -18 -72 34 -46 52 C-28 64 -8 48 -4 26 Z"
    for sx in (1, -1):
        s += f'<path transform="translate({cx-6*sx} {cy+8}) scale({sx} 1)" d="{lobe}" fill="url(#thy)" stroke="#7e2420" stroke-width="1.5"/>'
        s += f'<path transform="translate({cx-6*sx} {cy+8}) scale({sx} 1)" d="M-24 -36 C-40 -30 -50 -8 -46 14" stroke="#fff" stroke-opacity=".35" stroke-width="5" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M{cx-22} {cy+18} Q{cx} {cy+10} {cx+22} {cy+18} L{cx+22} {cy+36} Q{cx} {cy+30} {cx-22} {cy+36} Z" fill="#c2493f" stroke="#7e2420" stroke-width="1.5"/>'
    s += '</g>'
    s += f'<path d="M{cx-R*0.62:.0f} {cy-R*0.55:.0f} A{R} {R} 0 0 1 {cx-R*0.05:.0f} {cy-R*0.84:.0f}" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>'
    return _svg(s)


ART = {"gastroenteritis": gastro, "short-stature-hypothyroidism": stature}


def cover_art(lecture_id):
    f = ART.get(lecture_id)
    return f() if f else ""
